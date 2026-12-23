"""Match page-level V1 events to an independently read Parquet inventory."""
from collections import Counter, defaultdict
import csv
from pathlib import Path
from statistics import median
import sys


def read(path):
    with path.open() as f:
        for row in csv.DictReader(f):
            yield {k: int(v) if k not in ('case', 'kind') else v for k,v in row.items()}


def cpu(a, b):
    return (b['user'] + b['sys'] - a['user'] - a['sys']) / 1000


def wall(a, b):
    assert a['hz'] == b['hz']
    return 1000 * (b['clock'] - a['clock']) / a['hz']


def match(pages, workers):
    # For these four row groups the row counts are unique. The compressed
    # span also includes all remaining headers, so it identifies a page.
    index = {(p['group_rows'], p['span']): p for p in pages}
    assert len(index) == len(pages)
    seen = set()
    for pid, events in workers.items():
        assert [events[0]['pc'], events[-1]['pc']] == [8794,8798]
        assert len(events) % 4 == 2
        current = None
        for i in range(1, len(events)-1, 4):
            a,b,c,d = events[i:i+4]
            dictionary = a['pc'] == 8876
            assert [a['pc'],b['pc'],c['pc'],d['pc']] == (
                [8876,8881,8886,8872] if dictionary else [8858,8862,8867,8872])
            if a['type'] != 12:
                yield pid, 'predicate', a,b,c,d
                continue
            if dictionary:
                current = a['left']
            key = current, a['span']
            assert key not in seen
            p = index[key]
            seen.add(key)
            assert a['size'] == p['raw'] * (1 if dictionary else 2)
            if dictionary:
                assert p['kind'] == 'dict'
                assert p['rows']-1 <= d['keys']-a['keys'] <= p['rows']
            else:
                assert a['rows'] == p['rows']
                assert a['left'] - d['left'] == a['rows']
                assert (a['encoding'] != 0) == (p['kind'] == 'ids')
                if p['kind'] == 'plain':
                    assert d['keys']-a['keys'] == p['nonempty']
            kind = p['kind']
            if kind != 'dict' and not p['mask_hits']:
                kind = 'empty'
            yield pid, kind,a,b,c,d
    assert seen == index.keys()


def report(root):
    inventory = defaultdict(list)
    for page in read(root/'page-rows.csv'):
        inventory[page['case']].append(page)
    traces = defaultdict(lambda: defaultdict(list))
    for r in read(root/'pages.csv'):
        traces[r['case'], r['round']][r['pid']].append(r)
    results = defaultdict(list)
    for (case, rnd), procs in traces.items():
        parents = [k for k, events in procs.items() if events[0]['pc']==8786]
        assert len(parents)==1
        parent = procs.pop(parents[0])
        assert [e['pc'] for e in parent]==[8786,8802,8806,8810]
        assert len(procs)==8
        busiest = max(procs, key=lambda k: procs[k][-1]['keys'])
        w = procs[busiest]
        stats = Counter(wall=wall(*parent[::3]), rank=wall(*parent[2:]),
                        worker=wall(w[0],w[-1]), cpu=cpu(w[0],w[-1]),
                        sys=(w[-1]['sys']-w[0]['sys'])/1000)
        for pid,kind,a,b,c,d in match(inventory[case], procs):
            if pid != busiest:
                continue
            if kind == 'plain':
                stats['snappy'] += cpu(a,b)
                stats['intern'] += cpu(b,c)
                stats['count'] += cpu(c,d)
            else:
                stats[kind] += cpu(a,d)
        stats['other'] = stats['cpu'] - sum(stats[k] for k in
            ('predicate','empty','dict','ids','snappy','intern','count'))
        if rnd:
            results[case].append(stats)

    print('### Direct page measurements on v32\n')
    print('All times are milliseconds. Worker columns describe the process with the most key lookups. '
          'Times after the first three columns use CPU time. System time is included in CPU and in the phases. '
          'Each column is a separate median. The first run of each query is excluded.\n')
    columns = 'wall rank worker cpu sys predicate empty dict ids snappy intern count other'.split()
    print('| Query | ' + ' | '.join(columns) + ' |')
    print('|---|' + '---:|' * len(columns))
    for case, runs in results.items():
        print('| Q' + case[-2:] + ' | ' +
              ' | '.join(f'{median(r[k] for r in runs):.2f}' for k in columns) + ' |')
    print('\nEmpty covers data pages whose incoming mask selected no rows. Dictionary covers all dictionary '
          'pages of the grouping column. The remaining data pages split into ID pages and PLAIN pages. '
          'The latter show decompression, key lookup or insertion, and frequency updates separately. '
          'Other includes file handling and time outside these page intervals.\n')
    for case, rows in inventory.items():
        empty = [p for p in rows if p['kind']!='dict' and p['mask_hits']==0]
        entries = sum(p['rows'] for p in rows if p['kind']=='dict')
        used = sum(p['unique_used'] for p in rows)
        print(f"- Q{case[-2:]} had {len(empty)} empty data pages across workers, "
              f"{sum(p['raw'] for p in empty)/1e6:.3f} MB after expansion. "
              f"Selected nonempty rows used {used:,} of {entries:,} dictionary entries.")


if __name__ == '__main__':
    report(Path(sys.argv[1]) if len(sys.argv)>1 else Path('benchmarks/results/goal'))
