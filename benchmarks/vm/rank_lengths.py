"""Estimate exact frequency ranking when a page can protect common lengths.

This is an offline upper bound on record savings. It charges a full
retry on failure and assumes free length collection, probing and ranking.
"""
from argparse import ArgumentParser
import csv
from pathlib import Path
import sys

import numpy as np

from hash_widths import bucket
from rank_proof import LIMITS, MINIMA, SAMPLES, SHAPES, ordered, oracle
from topk_bounds import ORDERS, ROOT, digest, read
from paired_lists import TRACES

MODES = ('omit', 'page', 'low8')
FIELDS = ('sample field column order minimum k mode rows keys groups arena occupied '
          'omitted singles skipped_bytes touched cutoff uncertain outcome saved second_pass digest').split()


def protection(events, mode, width):
    """Return a safe keep decision per event. No key equality is inferred."""
    assert mode in MODES and width > 0
    protected = np.zeros(len(events.key_ids), dtype=np.bool_)
    if mode == 'omit':
        return protected
    rows = events.plain_rows
    lengths = events.length[events.key_ids[rows]]
    eligible = lengths >= width
    rows = rows[eligible]
    lengths = lengths[eligible]
    assert np.all((0 < lengths) & (lengths <= 2**20))
    codes = (events.key_pages[rows].astype(np.int64) << 21) | (
        lengths if mode == 'page' else lengths & 255)
    distinct, counts = np.unique(codes, return_counts=True)
    protected[rows] = counts[np.searchsorted(distinct, codes)] > 1
    return protected


def certify(cutoff, max_suspect, changed):
    if not changed:
        return 'ordinary'
    if cutoff < 2:
        return 'low'
    if max_suspect >= cutoff:
        return 'winner'
    if max_suspect + 1 >= cutoff:
        return 'boundary'
    return 'proven'


def evaluate(events, hashes, protected, direction, minimum, limits=LIMITS):
    """Counts for every group are exact except for at most one missing row."""
    assert len(protected) == len(events.key_ids) and protected.dtype == np.bool_
    assert len(hashes) == len(events.keys)
    assert np.all((0 <= hashes) & (hashes < 1 << 22))
    first = events.first[direction]
    first = first[events.length[events.key_ids[first]] >= minimum]
    ids, offsets = np.unique(hashes[events.key_ids[first]], return_index=True)
    candidates = first[offsets]
    skipped = ~protected[candidates]
    omitted = candidates[skipped]
    missing = events.key_ids[omitted]
    assert len(missing) == len(np.unique(missing))
    singles = missing[events.freq[missing] == 1]
    avoided = int(events.size[singles].sum())
    touched = len(np.unique(ids // 4096)) * 4096
    lookup = np.zeros(1 << 22, dtype=np.bool_)
    lookup[ids[skipped]] = True
    suspect = ((events.length >= minimum) & lookup[hashes])[events.group_keys]
    admitted = np.ones(len(events.groups), dtype=np.bool_)
    admitted[omitted] = False
    counts = np.bincount(events.groups[admitted], minlength=len(events.totals))
    # Only actually materialized groups have positive counts.
    worst = int(counts[suspect].max(initial=0))
    rank = ordered(counts)
    # Use the unabridged data only as an independent check of the decision.
    assert np.all((events.totals - counts <= suspect) & (counts <= events.totals))
    assert int((events.totals - counts).sum()) == len(omitted)
    arena = int(events.size.sum())
    for k in limits:
        cutoff = int(counts[rank[k-1]]) if len(rank) >= k else 0
        result = certify(cutoff, worst, len(omitted) > 0)
        retry = result not in ('ordinary', 'proven')
        if not retry:
            check = max(cutoff, 1)
            truth = np.flatnonzero(events.totals >= check)
            assert np.array_equal(truth, np.flatnonzero(counts >= check))
            assert np.array_equal(events.totals[truth], counts[truth])
        yield dict(order=direction, minimum=minimum, k=k, rows=events.rows,
                   keys=len(events.keys), groups=len(counts), arena=arena,
                   occupied=len(ids), omitted=len(omitted), singles=len(singles),
                   skipped_bytes=avoided, touched=touched, cutoff=cutoff, uncertain=worst,
                   outcome=result, saved=avoided-touched-retry*arena,
                   second_pass=sum(p[2] for p in events.directory) if retry else 0)


def run():
    writer = csv.DictWriter(sys.stdout, fieldnames=FIELDS, lineterminator='\n')
    writer.writeheader()
    for sample, shard_ids in SAMPLES.items():
        paths = [ROOT/f'{i}.parquet' for i in shard_ids]
        for field, column in SHAPES:
            answer = oracle(paths, field, column)
            stream = read(paths, field, column).prepare()
            assert stream.rank(stream.totals, 64) == answer
            hashes = np.fromiter((bucket(key, 'v47') if len(key) >= min(MINIMA) else 0
                                  for key in stream.keys), dtype=np.int32, count=len(stream.keys))
            for mode in MODES:
                protected = protection(stream, mode, min(MINIMA))
                for direction in ORDERS:
                    for minimum in MINIMA:
                        for row in evaluate(stream, hashes, protected, direction, minimum):
                            writer.writerow(dict(sample=sample, field=field, column=column,
                                                 mode=mode, digest=digest(answer[:row['k']], True), **row))
            sys.stdout.flush()
            print(sample, field, column, len(stream.keys), digest(answer, True),
                  file=sys.stderr, flush=True)
            del stream, hashes, protected


def checked(path):
    def load(filename, mode):
        result = {}
        with filename.open() as stream:
            rows = csv.DictReader(stream)
            if mode:
                assert rows.fieldnames == FIELDS
            for r in rows:
                identity = (r['sample'], r['field'], r['column'], r['order'], int(r['minimum']), int(r['k']))
                if mode:
                    identity += (r['mode'],)
                assert identity not in result
                result[identity] = {k: int(v) if k in FIELDS[7:-1] and k != 'outcome' else v
                                    for k, v in r.items()}
        return result
    base = load(TRACES/'proof48.csv', False)
    data = load(path, True)
    assert len(data) == len(base)*len(MODES) == (
        len(SAMPLES)*len(SHAPES)*len(ORDERS)*len(MINIMA)*len(LIMITS)*len(MODES))
    for key, ref in base.items():
        prev = None
        for mode in MODES:
            row = data[key + (mode,)]
            for k in ('rows', 'keys', 'groups', 'arena', 'digest'):
                assert row[k] == ref[k]
            assert 0 <= row['singles'] <= row['omitted'] <= row['occupied'] == ref['omitted']
            assert row['touched'] % 4096 == 0 and 0 <= row['touched'] <= 2**22
            assert row['outcome'] == certify(row['cutoff'], row['uncertain'], row['omitted'] > 0)
            retry = row['outcome'] not in ('ordinary', 'proven')
            assert (row['second_pass'] > 0) == retry
            assert row['saved'] == row['skipped_bytes'] - row['touched'] - retry*row['arena']
            if prev is None:
                for k in ('omitted', 'skipped_bytes', 'singles'):
                    assert row[k] == ref[k]
                if ref['outcome'] in ('proven', 'ordinary'):
                    assert not retry
            else:
                for k in ('omitted', 'skipped_bytes', 'singles'):
                    assert row[k] <= prev[k]
                assert row['cutoff'] >= prev['cutoff']
                # More admissions can increase the largest visible count by one.
            prev = row
    return data


def report(path):
    data = checked(path)
    mib = 2**20
    print('# Protecting frequent keys before an exact top K\n')
    print('Each of the 18 original rankings of 64 groups agrees with DuckDB 2.0.1. '
          'These are offline space estimates. No speedup is inferred. '
          '[Raw results]('+path.name+') · [Model](../../vm/rank_lengths.py) · '
          '[Tests](../../../tests/check_rank_lengths.py)\n')
    print('As in the [previous model](proof48.md), at most the first eligible '
          'PLAIN row in each 22-bit bucket can be omitted. Omit always drops '
          'that row. Page keeps it if another key at least 64 bytes long on '
          'the same page has the same length. Low8 uses only the bottom byte '
          'of the length. A collision keeps more keys. All future rows in the '
          'bucket are always kept. Equality uses every byte and the full measure.\n')
    print('All three variants check a stronger certificate than the original. '
          'A potentially affected group has a key long enough to be dropped and '
          'a bucket marked as having omitted a row. Keep the exact result only '
          'if there were no omissions or if the observed Kth count exceeds one '
          'and every affected count plus one is strictly below it. This proves '
          'all counts and all ties at the cutoff. Otherwise start over.\n')
    print('Each minimum and policy covers the same three samples, six columns, '
          'two scan directions and four limits. Changed counts attempts that '
          'dropped at least one row. Net savings deduct touched 4 KiB pages in '
          'a one-byte-per-bucket table and all rebuilt records on a retry. '
          'Retry volume counts compressed page data. Length collection, '
          'synchronization and inspecting the affected groups are free here.\n')
    print('| Minimum bytes | Policy | Changed | Retries | Net MiB | Retry MiB |')
    print('|---:|---|---:|---:|---:|---:|')
    for minimum in MINIMA:
        for mode in MODES:
            rows = [v for k, v in data.items() if k[4] == minimum and k[6] == mode]
            changed = sum(v['omitted'] > 0 for v in rows)
            retry = sum(v['second_pass'] > 0 for v in rows)
            saved = sum(v['saved'] for v in rows)/mib
            again = sum(v['second_pass'] for v in rows)/mib
            print(f'| {minimum} | {mode} | {changed} | {retry} | {saved:+,.1f} | {again:,.1f} |')
    for sample, ids in SAMPLES.items():
        print(f'\n## {sample} · shards '+', '.join(map(str, ids))+'\n')
        print('Net MiB for K = 10, forward / reverse. An asterisk denotes a retry.\n')
        print('| Columns | Minimum | Omit | Page | Low8 |')
        print('|---|---:|---:|---:|---:|')
        for field, column in SHAPES:
            for minimum in MINIMA:
                def cell(mode, order):
                    row = data[sample, field, column, order, minimum, 10, mode]
                    return f"{row['saved']/mib:+.2f}" + ('\\*' if row['second_pass'] else '')
                values = [' / '.join(cell(m, order) for order in ORDERS) for m in MODES]
                print(f'| {field} and {column} | {minimum} | ' + ' | '.join(values) + ' |')


if __name__ == '__main__':
    assert __debug__
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--report', type=Path)
    args = parser.parse_args()
    if args.report:
        report(args.report)
    else:
        run()
