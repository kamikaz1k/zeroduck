"""Independent recomputation of the published order summaries."""
import csv
import sys
from pathlib import Path
from statistics import median

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'benchmarks' / 'vm'))
from order_pressure import TRACES, context, split, stats


def inputs(tag, side, size):
    path = TRACES/f'{tag}-{side}.csv'
    times = {}
    with path.open() as f:
        for r in csv.DictReader(f):
            if r['engine'] in ('table','duck') and int(r['round']):
                key = int(r['round']), r['case'], r['engine']
                assert key not in times
                times[key] = int(r['us'])
    rounds = sorted({k[0] for k in times})
    keys = sorted({k[1] for k in times})
    assert len(keys) == size
    passes = [{k:(times[i,k,'table'], times[i,k,'duck']) for k in keys} for i in rounds]
    result = context(tag, side, passes)
    assert len(result['times']) == len(rounds)
    for i, cell in zip(rounds, result['times'], strict=True):
        z = sum(t for (j,_,e),t in times.items() if j==i and e=='table')
        d = sum(t for (j,_,e),t in times.items() if j==i and e=='duck')
        assert (cell[0],cell[1],cell[4],cell[5]) == (z/1000,d/1000,d/z,int(2*z<=d))
    return result


def verify(path):
    report = path.read_text()
    total = 0
    for size in (18,14):
        section = report.split(f'## {size} queries\n')[1].split('\n## ')[0]
        lines = [line for line in section.splitlines() if line.startswith('| ')]
        names = [line.split(']')[0][3:] for line in lines if line.startswith('| [')]
        assert len(set(names)) == len(names) and len(names)>2
        assert {k[:-2] for k in names if k.endswith('-a')} == {k[:-2] for k in names if k.endswith('-b')}
        records = [inputs(*name.rsplit('-',1),size) for name in names]
        for field in ('load','swap'):
            low, high = split(records,field)
            assert len(low) == 2*(len(names)//4)
            for side in 'ab':
                assert max(e[field] for e in low if e['side']==side)<=min(e[field] for e in high if e['side']==side)
            assert sorted(r['tag']+'-'+r['side'] for r in low+high)==sorted(names)
            for label, items in [(f'Lower {field}',low),(f'Higher {field}',high),('All',records)]:
                z,d,rz,rd,ratio,h,n = stats(items)
                by_order = [median(r[4] for r in x['times']) for x in items]
                assert median(by_order)==ratio
                assert n == sum(len(x['times']) for x in items)
                assert h == sum(r[4]>=2 for x in items for r in x['times'])
                expected = f'| {z:,.1f} | {d:,.1f} | {rz:,.1f} | {rd:,.1f} | {ratio:.3f}× | {h}/{n} |'
                assert sum(s.startswith(f'| {label} | {len(items)} |') and s.endswith(expected) for s in lines)==1
        total += sum(len(e['times']) for e in records)
    print(f'Checked both workloads, direction splits and {total} individual passes')


if __name__=='__main__':
    verify(Path(sys.argv[1]))
