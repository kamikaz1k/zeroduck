"""Compare two changes alone and together, using the very same measured rounds."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
import sys

from goal_report import EXPANDED
from trial_orders import BIN, VM, plans, run
from trial_summary import read

# Baseline, A, B, A+B. Order in the CSV changes with the direction.
READERS = {
    'offsets': ('v47','stream-direct','ahead-next','direct-next'),
    'full': ('v47','active-cache','full-stock','full-recent'),
    'stores': ('v47','store-high','store-split','store-both'),
    'joint': ('slots-four','joint-four','joint-alloc','joint-both')
}


def observations(order, names, query):
    data,_,n,_,_,resources,_=order
    trials=names[1:]
    values=[]
    for r, triple in enumerate(zip(*(data[e][query] for e in trials),strict=True),1):
        control,duck=triple[0][:2]
        assert all(tuple(x[:2])==(control,duck) for x in triple)
        wall=(control, *(x[2] for x in triple), duck)
        cpu=tuple(int(resources[query,k][r]['cpu_us']) for k in ('table',*trials,'duck'))
        assert min(wall)>0 and min(cpu)>=0
        values.append((wall,cpu))
    assert len(values)==n and n%20==0
    return values


def compare(rows, a, b, channel=0):
    pairs=[(v[channel][a],v[channel][b]) for v in rows]
    if any(min(x,y)==0 for x,y in pairs):
        return None
    return median(x/y for x,y in pairs)


def totals(part):
    # goal_report.load already converts raw microseconds into milliseconds.
    return tuple(sum(median(item[0][i] for item in case) for case in part)
                 for i in range(5))


def fmt(x):
    return '—' if x is None else f'{x:.3f}×'


def report(folder,row):
    names=(row['baseline'],*row['candidates'].split())
    assert names==READERS[row['report']]
    assert row['storage']=='local' and row['crossover']=='1'
    base,A,B,AB=names
    tag=row['tag']
    orders=[read(folder/f'{tag}-{side}.csv',base,BIN) for side in 'ab']
    x,y=orders
    assert x[1]==y[1][::-1] and x[3]==y[3]
    assert x[2]==y[2] and x[4]==y[4] and x[4]
    assert list(x[0])==list(y[0])[::-1]==[A,B,AB]
    obs={q:[observations(d,names,q) for d in orders] for q in x[1]}
    print('## Which changes still help together?\n')
    print(f'The baseline is `{base}`. A is `{A}`, B is `{B}` and A+B is `{AB}`. '
          f'All four readers and DuckDB share the same {2*x[2]} rounds for each input. '
          'Query order and candidate positions reverse between directions. '
          f'[Full trial]({tag}-summary.md) · [Guest I/O]({tag}-io.md)\n')
    print('### One of each query\n')
    print('Times sum the median milliseconds per query. Each ratio divides the '
          'time of the named reference by that of A+B. The panel subset includes '
          'only the queries in this experiment. The remaining controls have their '
          'own input scales. Neither total is a release score.\n')
    print('| Subset | Queries | Order | Baseline | A | B | A+B | DuckDB | vs baseline | vs A | vs B | vs DuckDB |')
    print('|---|---:|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for title,target in [('Panel',True),('Controls',False)]:
        cases=[q for q in obs if (q in EXPANDED)==target]
        if not cases:
            continue
        for label,idx in [('Forward',[0]),('Reverse',[1]),('Both',[0,1])]:
            data=[[it for j in idx for it in obs[q][j]] for q in cases]
            t=totals(data)
            ratios=[fmt(t[i]/t[3]) for i in (0,1,2,4)]
            print('| '+' | '.join([title,str(len(data)),label,*(f'{v:.1f}' for v in t),*ratios])+' |')
    print('\n### What each change adds\n')
    print('Each cell gives the median speedup within paired calls, forward then '
          'reverse. Above one favors the change indicated. The A with B column '
          'compares A+B against B alone. B with A compares A+B against A. '
          'This tests each incremental change in both directions.\n')
    print('| Input | A | A with B | B | B with A | Both vs baseline | Both vs DuckDB |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for q,parts in obs.items():
        cells=[EXPANDED.get(q,q)]
        for a,b in [(0,1),(2,3),(0,2),(1,3),(0,3),(4,3)]:
            cells.append(' / '.join(fmt(compare(rows,a,b)) for rows in parts))
        print('| '+' | '.join(cells)+' |')
    print('\n### Cost and CPU\n')
    print('Time saved is the median paired difference in milliseconds across both orders. '
          'Guest CPU covers the whole guest. A dash indicates a zero CPU observation. '
          'The final column counts rounds where A+B was faster than both A and B. '
          'All calls after warmup are included.\n')
    print('| Input | Saved vs baseline | Saved vs A | Saved vs B | CPU vs baseline | CPU vs A | CPU vs B | Beat both |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for q,parts in obs.items():
        data=parts[0]+parts[1]
        diffs=[median(v[i]-v[3] for v,_ in data) for i in (0,1,2)]
        cpu=[fmt(compare(data,i,3,1)) for i in (0,1,2)]
        wins=sum(v[3]<min(v[1],v[2]) for v,_ in data)
        print('| '+' | '.join([EXPANDED.get(q,q),*(f'{v:+.2f}' for v in diffs),
                                *cpu,f'{wins}/{len(data)}'])+' |')


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    row=plans(VM/'trials48.tsv')[args.tag]
    with redirect_stdout(sys.stderr):
        run(row,args.folder,audit=True)
    report(args.folder,row)
