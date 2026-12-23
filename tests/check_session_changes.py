"""Check pass and session weighting independently of the measured speedups."""
from pathlib import Path
from statistics import median
import sys

sys.path.insert(0, 'benchmarks/vm')
from session_changes import statistics, STUDIES, measurements, subsets, checked, collect, TRACES


def test():
    rows = []
    for i in range(24):
        # Forward 5+3 vs 2+2, reverse 1+3 vs 2+2.
        units = 3 if i%2 else (5 if i < 12 else 1)
        r = {}
        for k in ('k', 's'):
            r['base', k] = (units*1000, 0, 1024, 2000, 2**20, 5)
            r['new', k] = (1800, 200, 3072, 1500, 0, 2)
            r['duck', k] = (4000-(i%3==1), 0, 0, 0, 0, -1)
        rows.append(r)
    assert statistics(rows, ['k', 's'], 'base', 'new') == dict(
        forward=2, reverse=1, both=1.5, first=1.5, second=1.5, wins=6, saved=2,
        rss=2, reads=-2, cpu=-1, faults=-6, hits=16, ratio=2)
    assert statistics(rows, ['k'], 'base', 'new')['saved'] == 1
    print('Verified session weighting, shutdown, query subsets and all deltas')


def check(name):
    readers, comparisons = STUDIES[name]
    paths = collect('paths48', True)
    work, _ = checked(TRACES/'lend48-work.csv')
    for prefix, shape in [('Other','other'),('Main','expanded')]:
        tag = name + prefix + '48'
        keys, rows = measurements(tag, shape, readers.split())
        groups = list(subsets(name, keys, paths, work))
        if len(groups) > 1:
            assert sorted(k for _, ks in groups[1:] for k in ks) == sorted(keys)
        text = (TRACES/(tag+'.md')).read_text().splitlines()
        for a, b in comparisons:
            actual = statistics(rows, keys, a, b)
            full, = [line.split('|') for line in text if line.startswith(f'| Both | channel-{b} | ')]
            assert full[8].strip() == f"{actual['ratio']:.3f}×"
            assert full[9].strip() == f"{actual['hits']}/24"
            if a == readers.split()[0]:
                assert full[10].strip() == f"{actual['both']:.3f}×"
                assert abs(float(full[11])-2*actual['saved']) < 0.006
                assert full[12].strip() == f"{actual['wins']}/12"
            if b == readers.split()[-1]:
                for side, stat in [('A','forward'), ('B','reverse'), ('BOTH','both')]:
                    pair, = [line.split('|') for line in text if line.startswith(f'| channel-{a} | {side} | ')]
                    assert pair[3].strip() == f"{actual[stat]:.3f}×"
        print('Matched', tag, 'estimates to the independent reference report')


if __name__ == '__main__':
    assert __debug__
    test()
    for arg in sys.argv[1:]:
        check(arg)
