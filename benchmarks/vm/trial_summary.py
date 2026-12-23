"""Compare diagnostic readers with the same control in both query orders."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import geometric_mean, median

from goal_io import usage
from goal_report import EXPANDED, load


def read(path, baseline, bindir):
    with path.open() as source:
        rows=list(csv.DictReader(source))
    warm=[r['engine'] for r in rows if r['round']=='0' and r['case']==rows[0]['case']]
    assert warm[:2]==['table','duck'] and len(set(warm))==len(warm)>=3
    assert all(name.replace('-','').isalnum() for name in [baseline,*warm])
    width=len(warm)
    variants={}
    outputs=None
    for name in warm[2:]:
        variant,answers,binaries=load(path,name)
        assert binaries==tuple(sha256((bindir/key).read_bytes()).hexdigest()
                               for key in (baseline,'duckdb',name,'monotonic'))
        assert outputs is None or outputs==answers
        variants[name]=variant
        outputs=answers
    queries=list(variants[warm[2]])
    rounds=len(variants[warm[2]][queries[0]])
    assert rounds and rounds%width==0
    assert [(r['case'],int(r['round']),int(r['position'])) for r in rows]==[
        (case,r,p) for case in queries for r in range(rounds+1) for p in range(width)]
    assert all([r['engine'] for r in rows[start:start+width]]==warm
               for start in range(0,len(rows),width*(rounds+1)))
    resources=defaultdict(dict)
    for row in usage(path):
        key=(row['case'],row['engine'])
        resources[key][int(row['round'])]=row
    assert len(resources)==len(queries)*width
    assert all(sorted(c)==list(range(1,rounds+1)) for c in resources.values())
    log=path.with_suffix('.log').read_text().splitlines()
    plan=next((line for line in log if line.startswith('CROSSOVER ')),None)
    host=path.with_name(path.stem+'-load.csv')
    with host.open() as stream:
        trace=list(csv.DictReader(stream))
    assert trace[0]['point']=='start' and trace[-1]['point']=='finish'
    loads=[float(row['load_1m']) for row in trace]
    return variants,queries,rounds,outputs,plan,resources,(min(loads),max(loads))


def deletion_span(pairs,width):
    # The audit in goal_report checks every position in each block.
    # This is a sensitivity check. No run is excluded from a reported time.
    assert len(pairs)>=2*width and len(pairs)%width==0
    ratios=[b/t for b,_,t in pairs]
    values=[median(ratios[:i]+ratios[i+width:]) for i in range(0,len(ratios),width)]
    return min(values),max(values)


def ratio(rows):
    return median(b/t for b,_,t in rows)


def summary(first,second,baseline,bindir,storage):
    assert __debug__ and first.resolve()!=second.resolve()
    assert first.parent==second.parent
    a,cases,n,outputs,plan,cpu_a,load_a=read(first,baseline,bindir)
    b,reverse,m,answers,plan_b,cpu_b,load_b=read(second,baseline,bindir)
    assert outputs==answers and plan==plan_b and n==m
    assert cases==reverse[::-1] and list(a)==list(b)[::-1]
    width=len(a)+2
    targets=[key for key in cases if key in EXPANDED]
    controls=[key for key in cases if key not in EXPANDED]
    print(f'## Paired diagnostics against {baseline} and DuckDB\n')
    print(f'{storage}. Each case includes {2*n} measured rounds, {n} per order. '
          'Both query order and the order of candidate readers reverse. '
          'The audit checks each call, executable, answer signature and resource record. '
          'Every engine occupies every position equally often. '+
          ('The previous engine is also balanced. ' if plan else '')+
          f'One-minute Mac load ranged from {load_a[0]:.0f} to {load_a[1]:.0f} '
          f'in A and {load_b[0]:.0f} to {load_b[1]:.0f} in B.\n')
    print(f'The {len(targets)} included queries from the expanded panel and the '
          f'{len(controls)} additional inputs are reported separately. These subsets '
          'do not replace either release panel. Speedups above 1 favor the candidate. '
          'Geometric means give each included query equal weight. Summed ratios '
          'use each query’s median latency once.\n')
    print('| Reader | Subset | vs control | vs DuckDB | Summed vs control | Summed vs DuckDB | Faster than control in A and B |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for name in a:
        for label,keys in [('Panel cases',targets),('Other inputs',controls)]:
            if not keys:
                continue
            sets=[a[name][k]+b[name][k] for k in keys]
            control,duck,trial=[sum(median(r[j] for r in rows) for rows in sets) for j in range(3)]
            gm=geometric_mean(map(ratio,sets))
            dg=geometric_mean(median(d/t for _,d,t in rows) for rows in sets)
            wins=sum(ratio(a[name][k])>1 and ratio(b[name][k])>1 for k in keys)
            print(f'| {name} | {label} | {gm:.3f}× | {dg:.2f}× | {control/trial:.3f}× | '
                  f'{duck/trial:.2f}× | {wins}/{len(keys)} |')
    print('\nEach directional ratio compares the control and candidate in the same round. '
          'The range shows how much the pooled median changes when leaving out each '
          f'complete {width}-engine rotation in turn. This checks sensitivity to one rotation. '
          'All calls remain in the reported scores. CPU ratios use the guest cgroup. '
          'Read counts are calls with guest block reads for control and candidate. '
          'These counters do not capture host file traffic or host swap.\n')
    for name in a:
        print(f'### {name}\n')
        print('| Query | A | B | Pooled | Range | CPU | vs DuckDB | Reads |')
        print('|---|---:|---:|---:|---|---:|---:|---:|')
        for k in cases:
            one,two=a[name][k],b[name][k]
            joined=one+two
            lo,hi=deletion_span(joined,width)
            cpu=[]
            reads=[0,0]
            for counters in (cpu_a,cpu_b):
                for i in range(1,n+1):
                    pair=[counters[k,engine][i] for engine in ('table',name)]
                    before,after=[int(r['cpu_us']) for r in pair]
                    if before and after:
                        cpu.append(before/after)
                    for j,r in enumerate(pair):
                        reads[j]+=int(r['read_bytes'])>0
            ct=f'{median(cpu):.2f}×' if len(cpu)==2*n else '—'
            speed=median(d/t for _,d,t in joined)
            print(f'| {EXPANDED.get(k,k)} | {ratio(one):.3f}× | {ratio(two):.3f}× | '
                  f'{ratio(joined):.3f}× | {lo:.3f}–{hi:.3f}× | {ct} | {speed:.2f}× | '
                  f'{reads[0]} / {reads[1]} |')
        print()
    print(' · '.join(f'[{p.stem}]({p.name})' for p in (first,second)))


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('baseline')
    parser.add_argument('first',type=Path)
    parser.add_argument('second',type=Path)
    parser.add_argument('--bindir',type=Path,default=Path('.build/runtime-bin'))
    parser.add_argument('--storage',default='Apple guest, local files')
    args=parser.parse_args()
    summary(args.first,args.second,args.baseline,args.bindir,args.storage)
