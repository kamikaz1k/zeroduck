"""Verify two query orders under each of the two three-engine rotations."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from pathlib import Path
from random import Random
from statistics import median
import csv

from goal_audit import read_panel, score, combine, band
from goal_io import usage
from goal_report import EXPANDED, SUITE


def change(panel):
    return {k:[(t,b,t) for b,d,t in rows] for k,rows in panel.items()}


def baseline(panel):
    return {k:[(t,d,b) for b,d,t in rows] for k,rows in panel.items()}


def mirror(base, trial, paths, bindir, draws=4000):
    assert __debug__ and len({p.resolve() for p in paths})==4 and base!=trial
    assert len({p.resolve().parent for p in paths})==1
    engines = [base,'duck',trial]
    identity = {}
    for name in (base,trial,'duckdb','monotonic'):
        identity[name] = sha256((bindir/name).read_bytes()).hexdigest()
    rotations = defaultdict(Counter)
    following = defaultdict(list)
    resources = defaultdict(list)
    all_runs = []
    subpanels = []
    for i,path in enumerate(paths):
        swap = i>=2
        first, last = (trial,base) if swap else (base,trial)
        cases,width,rounds,data,outputs,sigs = read_panel(path,last,i%2)
        assert width==3 and rounds%3==0 and cases in (tuple(SUITE),tuple(EXPANDED))
        assert sigs==tuple(identity[k] for k in (first,'duckdb',last,'monotonic'))
        if i:
            assert previous==(cases,rounds,outputs)
        previous = cases,rounds,outputs
        if swap:
            data={k:[(b,d,a) for a,d,b in rows] for k,rows in data.items()}
        all_runs.append(data)
        subpanels.append((path.stem,data))
        rename={'table':first,'duck':'duck',last:last}
        with path.open() as stream:
            records=list(csv.DictReader(stream))
        for j in range(0,len(records),3):
            k = records[j]['case']
            order = tuple(rename[r['engine']] for r in records[j:j+3])
            if records[j]['round']!='0':
                rotations[k][order]+=1
            else:
                assert order==(first,'duck',last)
        for row in usage(path):
            k = row['case']
            eng=rename[row['engine']]
            resources[k,eng].append(row)
        for prev,cur in zip(records,records[1:]):
            if cur['round']=='0':
                continue
            assert cur['case']==prev['case']
            eng,prior=rename[cur['engine']],rename[prev['engine']]
            assert eng!=prior
            following[cur['case'],eng,prior].append(int(cur['us'])/1000)
    n=4*rounds
    for k in cases:
        assert rotations[k]==Counter({p:n//6 for p in permutations(engines)})
        for name in engines:
            for prev in engines:
                if name!=prev:
                    assert len(following[k,name,prev])==n//2
    data=combine(all_runs,3)
    print(f'## {trial}, {base} and DuckDB in all six engine orders\n')
    print(f'Each case has {n} paired rounds in the guest on local files. Each engine '
          f'permutation occurs {n//6} times. Every engine follows each other engine equally '
          'often, including across round boundaries. Both versions ran first in the '
          'untimed reference position in two of the four runs. Both query orders, '
          'results, recorded timings, binaries and the monotonic clock were checked.\n')
    print(f'| Runs | {base} vs DuckDB | {trial} vs DuckDB | {base} sum | {trial} sum | '
          f'{trial} vs {base} | {trial} wins vs {base} |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for name,panel in [*subpanels,('Balanced',data)]:
        g,t,_,_=score(panel)
        bg,bt,_,_=score(baseline(panel))
        c,_,_,wins=score(change(panel))
        print(f'| {name} | {bg:.2f}× | {g:.2f}× | {bt:.2f}× | {t:.2f}× | {c:.2f}× | {wins}/{len(cases)} |')
    rng=Random(461)
    g,t,c,r=[],[],[],[]
    for _ in range(draws):
        sim=combine(all_runs,3,rng)
        gm,ts,_,_=score(sim)
        z,ratio,_,_=score(change(sim))
        g.append(gm)
        t.append(ts)
        c.append(z)
        r.append(ratio)
    print(f'\nThe central 95% ranges from {draws:,} resamples of complete three-engine '
          f'rotations within each run and query were {band(g)} by geometric mean and '
          f'{band(t)} by summed medians for {trial} against DuckDB. Against {base} '
          f'they were {band(c)} and {band(r)}. These describe variation within this '
          'comparison. Runs on different hardware or under different load may vary more.\n')
    print('### Paired results\n')
    print('Medians in milliseconds. Speedups are medians of per-round ratios. '
          'CPU is the whole guest cgroup during each timed call. The last column '
          'counts calls with recorded guest reads in the same order as the time columns.\n')
    print(f'| Query | {base} | DuckDB | {trial} | vs {base} | vs DuckDB | {base} CPU | {trial} CPU | With reads |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for k in cases:
        rows=data[k]
        b,d,t=[median(col) for col in zip(*rows)]
        c=median(a/z for a,y,z in rows)
        q=median(y/z for a,y,z in rows)
        def cpu(engine):
            return median(int(row['cpu_us']) for row in resources[k,engine])/1000
        reads=' / '.join(str(sum(int(row['read_bytes'])>0 for row in resources[k,e])) for e in engines)
        print(f'| {EXPANDED[k]} | {b:.2f} | {d:.2f} | {t:.2f} | {c:.2f}× | {q:.2f}× | '
              f'{cpu(base):.1f} | {cpu(trial):.1f} | {reads} |')
    print('\n### Previous engine\n')
    print('Each cell is median wall time in ms after a call to the named engine. '
          'These are associations. Other changes, such as file cache pressure, can '
          'also affect successive calls.\n')
    print(f'| Query | {base} after DuckDB | {base} after {trial} | {trial} after DuckDB | '
          f'{trial} after {base} | DuckDB after {base} | DuckDB after {trial} |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for k in cases:
        sequence=[(base,'duck'),(base,trial),(trial,'duck'),(trial,base),('duck',base),('duck',trial)]
        print('| '+EXPANDED[k]+' | '+' | '.join(f'{median(following[k,e,p]):.2f}' for e,p in sequence)+' |')
    print('\n'+' · '.join(f'[{p.stem}]({p.name})' for p in paths))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('base')
    parser.add_argument('trial')
    parser.add_argument('runs',nargs=4,type=Path)
    parser.add_argument('--bindir',type=Path,default=Path('.build/runtime-bin'))
    args=parser.parse_args()
    mirror(args.base,args.trial,args.runs,args.bindir)
