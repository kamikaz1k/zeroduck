"""Compare direction and effect size, keeping experiments and input sizes distinct."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from pathlib import Path
from statistics import median
import sys

from goal_report import EXPANDED
from trial_orders import BIN, VM, plans, run
from trial_summary import read

# Use all eligible rows from both orders, including negative controls. A
# row is a diagnostic, never a simulated score for the whole release.
COSTLY=('phrases100','report-Q9-100','top100','report-Q14-100','report-Q15-100',
        'google100','report-Q11-100','users100','lineitem','original37','original38')


def collect(folder,manifest):
    assert __debug__
    expected={}
    data=[]
    pending=[]
    for tag,row in plans(manifest).items():
        if (row['storage'],row['baseline'],row['crossover'])!=('local','v47','1'):
            continue
        if not (folder/f'{tag}-summary.md').exists():
            pending.append(tag)
            continue
        with redirect_stdout(sys.stderr):
            run(row,folder,audit=True)
        a,b=(read(folder/f'{tag}-{s}.csv','v47',BIN) for s in 'ab')
        assert a[1]==b[1][::-1] and a[3]==b[3] and a[4] and a[4]==b[4]
        for k,digest in a[3].items():
            assert expected.setdefault(k,digest)==digest,(tag,k)
        for name in a[0]:
            for case in a[1]:
                scores=dict(trial=tag,reader=name,query=case,suite=int(case in EXPANDED),
                            pairs=a[2]+b[2],peak_load=max(a[-1][1],b[-1][1]))
                cpu=[]
                guest=[0,0,0]
                for order,d in zip('ab',[a,b]):
                    items=d[0][name][case]
                    scores[order]=median(x/z for x,_,z in items)
                    scores['ms_'+order]=median(x-z for x,_,z in items)
                    for i in range(1,d[2]+1):
                        stats=[d[5][case,e][i] for e in ('table','duck',name)]
                        x,_,z=[int(s['cpu_us']) for s in stats]
                        if min(x,z)>0:
                            cpu.append(x/z)
                        for j,s in enumerate(stats):
                            guest[j]+=int(s['read_bytes'])>0
                allrows=a[0][name][case]+b[0][name][case]
                scores.update(paired=median(x/z for x,_,z in allrows),
                              duck=median(y/z for _,y,z in allrows),
                              saved_ms=median(x-z for x,_,z in allrows),
                              control_ms=median(x for x,_,_ in allrows),
                              reader_ms=median(z for _,_,z in allrows),
                              duck_ms=median(y for _,y,_ in allrows),
                              cpu=median(cpu) if len(cpu)==len(allrows) else None,
                              reads_control=guest[0],reads_duck=guest[1],reads_reader=guest[2])
                data.append(scores)
    return data,pending


def render(data,pending):
    cases=defaultdict(list)
    readers=defaultdict(list)
    for r in data:
        cases[r['query']].append(r)
        readers[r['trial'],r['reader']].append(r)
    print('# Candidate comparisons with v47\n')
    print(f'{len(readers)} reader comparisons over {len(cases)} distinct queries and '
          f'{len(data):,} reader and query combinations. '
          '[All measured cases](candidate-evidence.csv) · [Trial definitions](../../vm/trials48.tsv)\n')
    print('Only completed, registered local Apple VM trials against v47 with balanced '
          'predecessors and positions appear here. All underlying audit checks must pass. '
          'A and B are the speedups over v47 in two independently measured orders. '
          'The same reader can appear in more than one experiment. A positive time '
          'saving is the median of v47 time minus candidate time in the same round. '
          'CPU covers the whole guest. Reads count calls with guest disk reads, in '
          'v47 / DuckDB / candidate order. Peak load is the highest one-minute Mac '
          'load observed over the whole experiment. These figures include every '
          'measured call and exclude the warmup.\n')
    print('The first table counts changes of at least 1.05× in the same direction '
          'in each order. For losses the threshold is the reciprocal. The threshold '
          'helps scan the table. It is not a significance test. Even the identical '
          'v47 control can move. Only a fresh full-panel comparison can establish '
          'the effect of integrating a candidate.\n')
    if ('read48','read-next') in readers:
        print('The `read-next` experiment changes only the virtual-mount path. '
              'On the local block device it acts as a control. Its local speedups '
              'cannot be credited to the hint. The separate [mounted comparison]'
              '(host48-summary.md) measures the changed path.\n')
    if ('noise48','control-copy') in readers:
        print('The `control-copy` executable is byte-for-byte identical to v47. '
              'See the [block comparison](noise48-comparison.md) before attributing '
              'small changes to an implementation.\n')
    if pending:
        print('Awaiting complete evidence for '+', '.join(pending)+'.\n')
    print('## Changes in both orders\n')
    print('| Trial | Candidate | Panel cases | Faster | Slower | Other cases | Faster | Slower |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for (trial,reader),rows in readers.items():
        cells=[]
        for kind in (1,0):
            block=[r for r in rows if r['suite']==kind]
            faster=sum(min(r['a'],r['b'])>=1.05 for r in block)
            slower=sum(max(r['a'],r['b'])<=1/1.05 for r in block)
            cells.extend(map(str,(len(block),faster,slower)))
        print(f'| [{trial}]({trial}-summary.md) | {reader} | '+ ' | '.join(cells)+' |')
    for key in dict.fromkeys([*COSTLY,*EXPANDED]):
        if key not in cases:
            continue
        print(f'\n## {EXPANDED[key]}\n')
        print('| Trial | Candidate | A | B | Saved ms | CPU | vs DuckDB | Reads | Peak load |')
        print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
        for r in cases[key]:
            cpu=f"{r['cpu']:.2f}×" if r['cpu'] else '—'
            print(f"| [{r['trial']}]({r['trial']}-summary.md) | {r['reader']} | "
                  f"{r['a']:.3f}× | {r['b']:.3f}× | {r['saved_ms']:+.2f} | {cpu} | "
                  f"{r['duck']:.2f}× | {r['reads_control']}/{r['reads_duck']}/{r['reads_reader']} | "
                  f"{r['peak_load']:.1f} |")


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('folder',type=Path)
    ap.add_argument('--manifest',type=Path,default=VM/'trials48.tsv')
    ap.add_argument('--csv',type=Path,required=True)
    args=ap.parse_args()
    data,pending=collect(args.folder,args.manifest)
    assert data
    with args.csv.open('w') as f:
        writer=csv.DictWriter(f,list(data[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(data)
    render(data,pending)


if __name__=='__main__':
    main()
