"""Compare successive changes in one audited five-engine rotation."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
import sys

from factors import observations,compare,fmt,totals
from goal_report import EXPANDED
from trial_orders import BIN,VM,plans,run
from trial_summary import read

STEPS={
    'combined48':('v47','stream-direct','direct-index','direct-index-next'),
}


def extract(folder,tag):
    row=plans(VM/'trials48.tsv')[tag]
    names=(row['baseline'],*row['candidates'].split())
    assert names==STEPS[tag]
    assert row['storage']=='local' and row['crossover']=='1'
    with redirect_stdout(sys.stderr):
        run(row,folder,audit=True)
    orders=[read(folder/f'{tag}-{side}.csv',names[0],BIN) for side in 'ab']
    x,y=orders
    assert x[1]==y[1][::-1] and x[3]==y[3] and x[2]==y[2]
    assert x[4]==y[4] and x[4] and list(x[0])==list(y[0])[::-1]==list(names[1:])
    return names,{k:[observations(order,names,k) for order in orders] for k in x[1]}


def report(tag,names,cases):
    print('# Successive changes in one rotation\n')
    print('Each step changes the preceding reader. Each input uses the same '
          'balanced sequence of engine positions in both query orders. The '
          'three experiments, the installed reader and DuckDB run on the '
          'same input in every round. No timings are removed after warmup. '
          f'[Reader comparison]({tag}-summary.md) · [Guest readings]({tag}-io.md)\n')
    print(' → '.join('`'+e+'`' for e in names)+'\n')
    print('## Sum of per-query medians\n')
    print('Times are milliseconds for one of each included query. Each step is '
          'relative to the previous reader. The last two columns compare the '
          'last step against the original reader and DuckDB. Controls are '
          'separate from the subset of the release panel.\n')
    print('| Set | Order | '+ ' | '.join(names)+' | DuckDB | Step 1 | Step 2 | Step 3 | Total | vs DuckDB |')
    print('|---|---|'+'---:|'*10)
    for panel in [True,False]:
        subset=[k for k in cases if (k in EXPANDED)==panel]
        if not subset:
            continue
        title=('Panel' if panel else 'Controls')+f' ({len(subset)})'
        for order,which in [('A',[0]),('B',[1]),('Both',[0,1])]:
            t=totals([[item for i in which for item in cases[k][i]] for k in subset])
            ratios=[t[i]/t[j] for i,j in [(0,1),(1,2),(2,3),(0,3),(4,3)]]
            print('| '+' | '.join([title,order,*(f'{v:.1f}' for v in t),*map(fmt,ratios)])+' |')
    print('\n## Within-round ratios by step\n')
    print('Each cell shows medians in A and B. Above one favors the new step. '
          'The CPU and paired savings columns combine both orders and compare '
          'the last step with the original reader. CPU time includes the whole guest.\n')
    print('| Query | Step 1 | Step 2 | Step 3 | Total | vs DuckDB | CPU | Saved ms |')
    print('|---|'+'---:|'*7)
    for k,parts in cases.items():
        cells=[EXPANDED.get(k,k)]
        for i,j in [(0,1),(1,2),(2,3),(0,3),(4,3)]:
            cells.append(' / '.join(fmt(compare(part,i,j)) for part in parts))
        data=parts[0]+parts[1]
        cells.append(fmt(compare(data,0,3,1)))
        cells.append(f'{median(v[0]-v[3] for v,_ in data):+.2f}')
        print('| '+' | '.join(cells)+' |')


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag',choices=STEPS)
    parser.add_argument('folder',type=Path)
    args=parser.parse_args()
    report(args.tag,*extract(args.folder,args.tag))
