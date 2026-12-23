"""Compare one change at a time across paired changing-query sessions."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from statistics import median
import subprocess
import sys

from paired_lists import ALTERNATE, EXPANDED, TRACES, VM
from reach_report import collect
from lend_summary import checked

# Name the two readers being compared before loading any timings.
STUDIES = {
    'pool': ('hard reset brief pool', [('hard', 'reset'), ('reset', 'brief'), ('reset', 'pool')]),
    'resident': ('advice idle busy next', [('advice', 'busy'), ('idle', 'next'), ('busy', 'next')]),
    'log': ('idle wipe punch log', [('idle', 'wipe'), ('wipe', 'punch'), ('punch', 'log'), ('idle', 'log')]),
    'borrow': ('idle next lend pages', [('idle', 'next'), ('next', 'lend'), ('next', 'pages'), ('lend', 'pages')]),
}


def measurements(tag, panel, engines):
    names = ['channel-'+e for e in engines]
    subprocess.run([sys.executable, VM/'request_sweep.py', tag, panel, '--readers', *names, '--audit'],
                   check=True, stdout=subprocess.DEVNULL)
    keys = list(EXPANDED if panel == 'expanded' else ALTERNATE)
    data = defaultdict(dict)
    for side in 'ab':
        with (TRACES/f'{tag}-{side}.csv').open() as f:
            for row in csv.DictReader(f):
                trial = side, int(row['block']), int(row['pass'])
                entry = row['engine'].removeprefix('channel-'), row['case']
                assert entry not in data[trial]
                data[trial][entry] = tuple(int(row[name]) for name in
                    ('us', 'stop_us', 'rss_kib', 'cpu_us', 'read_bytes', 'child_minor'))
    assert set(data) == {(s, b, p) for s in 'ab' for b in range(6) for p in (1, 2)}
    assert all(len(r) == 6*len(keys) for r in data.values())
    return keys, [row for _, row in sorted(data.items())]


def statistics(rows, keys, before, after):
    assert len(rows) == 24 and len(set(keys)) == len(keys) and keys
    def totals(reader):
        result = []
        for row in rows:
            t, stop, rss, cpu, reads, faults = zip(*(row[reader, k] for k in keys), strict=True)
            assert all(i > 0 for i in t)
            if reader != 'duck':
                assert min(faults) >= 0
            result.append((sum(t)+sum(stop), max(rss), sum(cpu), sum(reads), sum(faults)))
        return result
    a, b, d = map(totals, (before, after, 'duck'))
    def session(values):
        return [v[0]+w[0] for v, w in zip(values[::2], values[1::2], strict=True)]
    pairs = list(zip(session(a), session(b), strict=True))
    speed = [t/u for t, u in pairs]
    duck = [x[0]/y[0] for x, y in zip(d, b, strict=True)]
    def delta(i):
        return median(y[i]-x[i] for x, y in zip(a, b, strict=True))
    def by_pass(i):
        return median(x[0]/y[0] for x, y in zip(a[i::2], b[i::2], strict=True))
    return dict(forward=median(speed[:6]), reverse=median(speed[6:]), both=median(speed),
                wins=sum(t>u for t,u in pairs), first=by_pass(0), second=by_pass(1),
                saved=median(t-u for t,u in pairs)/2000, faults=delta(4), reads=delta(3)/2**20,
                rss=delta(1)/1024, cpu=delta(2)/1000, ratio=median(duck), hits=sum(s>=2 for s in duck))


def subsets(name, keys, paths, work):
    yield 'All', keys
    if name == 'resident':
        part = [k for k in keys if any(paths[k][f] for f in ('refs', 'index', 'extra'))]
        label = 'Offset, index or prefetch'
    elif name == 'log':
        part = [k for k in keys if paths[k]['index']]
        label = 'Grouped DISTINCT'
    elif name == 'borrow':
        part = [k for k in keys if any(
            any(v[1] for v in work.get((k, engine, '+'), {}).values())
            for engine in ('lent-one', 'lend-meter'))]
        label = 'Had scalar help'
    else:
        return
    assert part and len(part)<len(keys)
    yield label, part
    yield 'Remaining', [k for k in keys if k not in part]


def report(name):
    readers, comparisons = STUDIES[name]
    paths = collect('paths48', True)
    work, _ = checked(TRACES/'lend48-work.csv')
    print('# Changing one session feature at a time\n')
    print('Compare the same two consecutive full passes in each of 12 session blocks. '
          'A and B give the two orders. First and second compare positions within a '
          'session, each with all 12 pairs of passes. Values above one favor the second '
          'reader in the row. Wins uses the 12 two-pass sessions. Saved time is the '
          'median session saving divided by two, in ms.\n')
    print('The remaining deltas are medians by pass, second reader minus first. '
          'RSS is the peak after a reply within the listed queries. Faults are minor '
          'faults of waited-for children. CPU time and disk reads include unrelated guest '
          'activity during calls. Only wall time includes final shutdown. The DuckDB '
          'columns compare the second reader to DuckDB on the same passes.\n')
    print('Subsets use the [operation coverage](paths48.md) and [worker counts](lend48-work.md) '
          'from separate calls. Had scalar help uses all fields helped in at least '
          'one of the instrumented files-first calls. The remaining queries can still be affected by cache '
          'state and intervening requests. All passes are retained.\n')
    for suffix, panel in [('Other', 'other'), ('Main', 'expanded')]:
        tag = name + suffix + '48'
        keys, rows = measurements(tag, panel, readers.split())
        print(f'## [{len(keys)} queries]({tag}.md)\n')
        for label, subset in subsets(name, keys, paths, work):
            print(f'### {label} · {len(subset)}\n')
            print('| Readers | A | B | Both | Wins | First | Second | Saved ms | RSS MiB | Child faults | CPU ms | Read MiB | DuckDB ratio | At 2× |')
            print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
            for a, b in comparisons:
                x = statistics(rows, subset, a, b)
                print(f"| {a} → {b} | {x['forward']:.3f}× | {x['reverse']:.3f}× | {x['both']:.3f}× | "
                      f"{x['wins']}/12 | {x['first']:.3f}× | {x['second']:.3f}× | {x['saved']:+.2f} | "
                      f"{x['rss']:+.1f} | {x['faults']:+,.0f} | {x['cpu']:+.2f} | {x['reads']:+.1f} | "
                      f"{x['ratio']:.3f}× | {x['hits']}/24 |")
            print()


if __name__ == '__main__':
    assert __debug__
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('name', choices=STUDIES)
    report(parser.parse_args().name)
