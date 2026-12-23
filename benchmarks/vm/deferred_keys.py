"""Model exact first-page references on original Parquet shards, outside the timed reader."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from adjacent_keys import ROOT
from key_fragments import stride
from page_rows import pages
from paired_lists import alternate_oracle, TRACES

SETS = {'Mixed': (0, 50, 92, 99), 'Last eight': tuple(range(92, 100))}
FIELDS = ('SearchPhrase', 'OriginalURL', 'Title', 'URL', 'Referer')
THRESHOLDS = (13, 32, 64, 128, 256, 512, 1024)
NAMES = ('sample field order threshold rows distinct arena pages raw compressed eligible '
         'single_page repeats saved replay_pages replay_raw replay_compressed').split()


def indexed(parts):
    """A location is an ordinal page. Only the first and last distinct owners matter."""
    found = {}
    info = []
    rows = 0
    for plain, raw, compressed, n, keys in parts:
        ordinal = len(info)
        rows += n
        info.append((plain, raw, compressed))
        if keys is None:
            assert not plain and n == 0
            continue
        for key in keys:
            if not key:
                continue
            assert isinstance(key, bytes)
            value = found.get(key)
            if value is None:
                found[key] = [ordinal, ordinal]
            else:
                value[1] = ordinal
    # Length and page locations suffice from here on. Identical-length keys
    # can share a summary row only after exact byte comparisons.
    counts = defaultdict(int)
    for key, (first, last) in found.items():
        counts[len(key), first, last] += 1
    assert sum(counts.values()) == len(found)
    return rows, info, counts


def measure(parts):
    rows, info, counts = indexed(parts)
    _, sizes, stored = zip(*info, strict=True)
    arena = sum(stride(size)*n for (size, first, last), n in counts.items())
    fixed = dict(rows=rows, distinct=sum(counts.values()), arena=arena, pages=len(info),
                 raw=sum(sizes), compressed=sum(stored))
    for side, name in enumerate(('Forward', 'Reverse')):
        # A page is revisited once if its longest ambiguous key reaches the cutoff.
        revisit = defaultdict(int)
        single, multiple = defaultdict(int), defaultdict(int)
        for (size, first, last), count in counts.items():
            owner = (first, last)[side]
            if not info[owner][0]:
                continue
            if first == last:
                single[size] += count
            else:
                multiple[size] += count
                revisit[owner] = max(size, revisit[owner])
        for limit in THRESHOLDS:
            selected = [p for p, size in revisit.items() if size >= limit]
            once = sum(n for size,n in single.items() if size >= limit)
            again = sum(n for size,n in multiple.items() if size >= limit)
            saved = sum(n*(stride(size)-32) for size,n in single.items() if size >= limit)
            yield dict(order=name, threshold=limit, **fixed, eligible=once+again, single_page=once,
                       repeats=again, saved=saved, replay_pages=len(selected),
                       replay_raw=sum(sizes[p] for p in selected),
                       replay_compressed=sum(stored[p] for p in selected))


def physical(field, numbers):
    for i in numbers:
        path = ROOT/f'{i}.parquet'
        reader = pq.ParquetFile(path)
        for g in range(reader.num_row_groups):
            column = reader.metadata.row_group(g).column(reader.schema.names.index(field))
            assert column.compression == 'SNAPPY'
            values = reader.read_row_group(g, columns=[field], use_threads=False)[field].combine_chunks()
            values = pc.cast(values, pa.binary())
            pos = 0
            for kind,size,stored,n,enc,_ in pages(path,column):
                if kind == 2:
                    yield False, size, stored, 0, None
                    continue
                assert kind == 0 and enc in (0,2,8) and pos+n <= len(values)
                keys = pc.unique(values.slice(pos, n)).to_pylist()
                pos += n
                yield enc == 0, size, stored, n, keys
            assert pos == len(values)


def collect():
    oracle = alternate_oracle(TRACES/'alternate47.log')
    checks = {'OriginalURL': 'check-original', 'Title': 'check-titles'}
    writer = csv.DictWriter(sys.stdout, NAMES, lineterminator='\n')
    writer.writeheader()
    for sample, numbers in SETS.items():
        for field in FIELDS:
            result = list(measure(physical(field, numbers)))
            distinct = result[0]['distinct']
            if sample == 'Last eight':
                assert result[0]['rows'] == 7_997_497
                if field in checks:
                    assert sha256(f'{distinct}\n'.encode()).hexdigest() == oracle[checks[field]]
            for row in result:
                writer.writerow(dict(sample=sample, field=field, **row))
            sys.stdout.flush()
            print(sample, field, distinct, file=sys.stderr, flush=True)


def report(path):
    groups = {}
    with path.open() as handle:
        table = csv.DictReader(handle)
        assert table.fieldnames == NAMES
        for row in table:
            sample,field,order = (row[k] for k in NAMES[:3])
            v = {k:int(row[k]) for k in NAMES[3:]}
            key = sample,field,v['threshold']
            assert order not in groups.setdefault(key,{})
            assert 0 <= v['saved'] <= v['arena'] and 0 <= v['replay_raw'] <= v['raw']
            assert 0 <= v['single_page'] <= v['eligible'] <= v['distinct'] <= v['rows']
            assert v['repeats'] == v['eligible'] - v['single_page']
            assert 0 <= v['replay_pages'] <= v['pages']
            groups[key][order] = v
    assert len(groups) == len(SETS)*len(FIELDS)*len(THRESHOLDS)
    print('# How much memory can an exact reference to the first page save?\n')
    print('Two overlapping samples of the original shards. Mixed uses 0, 50, 92 and 99. '
          'Last eight uses 92–99, with original URL and title counts verified against the '
          '[DuckDB results](alternate47.log). Empty and null keys are excluded. '
          'The traversal runs in increasing and decreasing physical page order. '
          f'[Raw page totals]({path.name})\n')
    print('A long key appearing only on one PLAIN page could keep a 32-byte record '
          'instead of its payload and header. All same-page duplicates still compare '
          'exactly. A possible match on another page requires the original bytes. '
          'This optimistic model assumes zero false matches, no extra storage for '
          'replay metadata, a single read per revisited page and a full record for '
          'keys found on multiple pages. A dictionary-encoded first occurrence keeps '
          'its full record. Every decision uses exact byte equality. The model counts '
          'bytes, without estimating latency.\n')
    print('The arena column counts padded records for distinct keys. The saved percentage '
          'uses that arena alone. Replay is the sum of the uncompressed sizes of required '
          'PLAIN pages divided by the entire decoded column, including dictionary pages. '
          'The final column compares additional decode bytes to avoided record bytes.\n')
    for sample in SETS:
        print('## '+sample+'\n')
        print('| Field | Minimum bytes | Distinct | Arena MiB | One page | Saved MiB | Saved | Replay forward | Reverse | Replay / saved |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for field in FIELDS:
            old = {}
            for threshold in THRESHOLDS:
                stats = groups[sample,field,threshold]
                a,b = stats['Forward'], stats['Reverse']
                assert all(a[k] == b[k] for k in ('arena','rows','distinct','raw','saved','single_page'))
                for direction, values in stats.items():
                    if direction in old:
                        assert all(values[k] <= old[direction][k] for k in
                                   ('eligible','saved','replay_pages','replay_raw','replay_compressed'))
                    old[direction] = values
                ratio = '—' if not a['saved'] else f"{(a['replay_raw']+b['replay_raw'])/(2*a['saved']):.2f}×"
                print(f"| {field} | {threshold} | {a['distinct']:,} | {a['arena']/2**20:.2f} | "
                      f"{a['single_page']:,} | {a['saved']/2**20:.2f} | {a['saved']/a['arena']:.1%} | "
                      f"{a['replay_raw']/a['raw']:.1%} | {b['replay_raw']/b['raw']:.1%} | {ratio} |")
        print()


if __name__ == '__main__':
    assert __debug__
    p = ArgumentParser()
    p.add_argument('--report', type=Path)
    args = p.parse_args()
    if args.report:
        report(args.report)
    else:
        collect()
