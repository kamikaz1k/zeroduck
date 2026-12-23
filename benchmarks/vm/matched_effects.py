"""Compare complete lists and the same measured calls grouped by executed code."""
from argparse import ArgumentParser
from collections import defaultdict
from statistics import median
import re
import subprocess
import sys

from paired_lists import ALTERNATE, EXPANDED, LABELS, VM, TRACES, usage
from reach_report import collect


def group(row):
    if 1 in row.values():
        return 'Route varied'
    changes=[label for key,label in [('refs','Offsets'),('index','Index'),('extra','Prefetch')] if row[key]]
    if changes:
        return ' + '.join(changes)
    return 'Queue guard only' if row['queue'] else 'None observed'


def verified(tag):
    assert re.fullmatch('[A-Za-z0-9-]+',tag)
    reader,n,*keys=(TRACES/f'{tag}-config.txt').read_text().split()
    assert keys in (list(EXPANDED),list(ALTERNATE))
    cmd=[sys.executable,VM/'paired_lists.py',tag,reader,'--audit','--rounds',n]
    if keys==list(ALTERNATE):
        cmd.append('--alternate')
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL)
    passes=[]
    for side in 'ab':
        slots=[{} for _ in range(int(n))]
        for r in usage(TRACES/f'{tag}-{side}.csv'):
            i=int(r['round'])-1
            key=r['engine'],r['case']
            assert 0<=i<len(slots) and key not in slots[i]
            slots[i][key]=[int(r[k]) for k in ('us','cpu_us','read_bytes')]
        assert all(len(row)==len(keys)*3 for row in slots)
        passes.extend(slots)
    return reader,keys,passes


def measure(reader,cases,passes):
    assert len(cases)>0
    def total(p,name,i):
        return sum(p[name,k][i] for k in cases)
    samples=[]
    reads=[0,0,0]
    for p in passes:
        names=('table',reader,'duck')
        a,b,d=(total(p,name,0) for name in names)
        x,y=(total(p,name,1) for name in names[:2])
        for i,name in enumerate(names):
            reads[i]+=sum(p[name,k][2]>0 for k in cases)
        assert min(a,b,d)>0 and min(x,y)>=0
        samples.append((a/b,(a-b)/1000,x/y if min(x,y) else None,d/a,d/b,2*a<=d,2*b<=d,
                        (b-d/2)/1000,b/1000))
    ratios,saved,cpu,before,after,old,new,gaps,wall=zip(*samples,strict=True)
    n=len(passes)
    return dict(a=median(ratios[:n//2]),b=median(ratios[n//2:]),delta=median(saved),
                cpu=None if None in cpu else median(cpu),old=median(before),new=median(after),
                relative=median(ratios),hits=sum(new),previous=sum(old),wins=sum(e>1 for e in ratios),
                gap=median(gaps),reads=reads,time=median(wall),count=n)


def render(paths,items):
    print('# Whole passes and the operations reached on each query\n')
    print(f'[Untimed controls]({paths}.md) show where the reader with all three '
          'changes reached a direct offset store, compact reducer lookup or extra '
          'prefetch. Only that reader has all three changes. The reader without '
          'the prefetch and the identical control use the same query groupings '
          'for comparison. The queue guard can execute even if no extra '
          'prefetch is issued. A route can vary with allocation or scheduling. '
          'The table includes every measured query and pass.\n')
    print('For each set of queries sum the observed times in a pass, then compare '
          'with v47 and DuckDB in that pass. A and B are medians of paired speedups '
          'over v47. A ratio over one favors the trial. CPU ratios compare guest '
          'CPU time, including other guest activity. A positive saving is a median '
          'paired improvement in milliseconds. A positive gap is time still needed '
          'to halve DuckDB’s elapsed total. Read counts list individual queries '
          'with a positive guest read delta in v47, trial, DuckDB order. '
          'No time is corrected for load, read volume or inactive paths.\n')
    for tag,reader,keys,passes,groups in items:
        what='Other 14' if keys==list(ALTERNATE) else 'Expanded 18'
        n=len(passes)
        print(f'## {what} · [{reader}]({tag}.md) · {n} passes\n')
        if reader=='control-copy':
            print('The two reader binaries are byte-identical.\n')
        print('| Queries | Count | A | B | vs v47 | Wins | CPU | Saved ms | v47 vs DuckDB | Trial vs DuckDB | Lists ≥ 2× | Gap ms | Reads |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|')
        for label,cases in [('All',keys),*groups.items()]:
            r=measure(reader,cases,passes)
            cpu='—' if r['cpu'] is None else f"{r['cpu']:.3f}×"
            reads=' / '.join(map(str,r['reads']))
            print(f"| {label} | {len(cases)} | {r['a']:.3f}× | {r['b']:.3f}× | {r['relative']:.3f}× | "
                  f"{r['wins']}/{n} | {cpu} | {r['delta']:+.2f} | {r['old']:.3f}× | {r['new']:.3f}× | "
                  f"{r['previous']} → {r['hits']} | {r['gap']:+.2f} | {reads} |")
        print('\nMedians across subsets do not add. Hit counts compare v47 → trial.\n')
        for label,cases in groups.items():
            print(f'* **{label}** · '+', '.join(LABELS[k] for k in cases))
        print('\n| Query | Trial ms | Saved ms | A | B | CPU | vs DuckDB | At 2× | Gap ms | Reads |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---|')
        rows=[(k,measure(reader,[k],passes)) for k in keys]
        for k,r in sorted(rows,key=lambda item:-item[1]['gap']):
            cpu='—' if r['cpu'] is None else f"{r['cpu']:.3f}×"
            reads=' / '.join(map(str,r['reads']))
            print(f"| {LABELS[k]} | {r['time']:.2f} | {r['delta']:+.2f} | {r['a']:.3f}× | {r['b']:.3f}× | "
                  f"{cpu} | {r['new']:.3f}× | {r['hits']}/{n} | {r['gap']:+.2f} | {reads} |")
        print()


def reports(paths,tags):
    routes=collect(paths,True)
    items=[]
    for tag in tags:
        reader,keys,passes=verified(tag)
        subsets=defaultdict(list)
        for k in keys:
            subsets[group(routes[k])].append(k)
        flat=[k for cases in subsets.values() for k in cases]
        assert set(flat)==set(keys) and len(flat)==len(keys)
        items.append((tag,reader,keys,passes,subsets))
    render(paths,items)


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('paths')
    parser.add_argument('tags',nargs='+')
    args=parser.parse_args()
    reports(args.paths,args.tags)
