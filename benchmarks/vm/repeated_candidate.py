"""Compare the same experimental reader across independently timed rotations."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from pathlib import Path
from statistics import median
import sys

from goal_report import EXPANDED
from trial_orders import BIN, VM, plans, run
from trial_summary import read


def load_comparisons(folder,name,tags):
    assert __debug__ and len(set(tags))==len(tags)>=2
    cfg=plans(VM/'trials48.tsv')
    oracle={}
    trials=[]
    for tag in tags:
        row=cfg[tag]
        assert row['baseline']=='v47' and row['storage']=='local' and row['crossover']=='1'
        assert name in row['candidates'].split()
        with redirect_stdout(sys.stderr):
            run(row,folder,audit=True)
        sides=[]
        for suffix in 'ab':
            results,keys,n,answers,plan,stats,load=read(folder/f'{tag}-{suffix}.csv','v47',BIN)
            assert plan and n>0
            metrics={}
            for k in keys:
                assert oracle.setdefault(k,answers[k])==answers[k]
                pairs=results[name][k]
                ratio=median(z/t for z,_,t in pairs)
                vs_duck=median(d/t for _,d,t in pairs)
                saved=median(z-t for z,_,t in pairs)
                records=[[stats[k,e][i] for e in ('table','duck',name)] for i in range(1,n+1)]
                cpu=[int(z['cpu_us'])/int(t['cpu_us']) for z,_,t in records
                     if min(int(z['cpu_us']),int(t['cpu_us']))>0]
                disk=[sum(int(r[i]['read_bytes'])>0 for r in records) for i in range(3)]
                metrics[k]=dict(ratio=ratio,duck=vs_duck,saved=saved,reads=disk,
                                cpu=median(cpu) if len(cpu)==n else None,
                                times=tuple(median(x[i] for x in pairs) for i in range(3)))
            sides.append((tag,suffix,n,load,metrics))
        assert list(sides[0][-1])==list(sides[1][-1])[::-1]
        trials.extend(sides)
    return trials


def render(trials,name):
    cases=[k for k in trials[0][-1] if all(k in t[-1] for t in trials)]
    assert cases
    target=[k for k in cases if k in EXPANDED]
    assert target
    def stats(q):
        return [t[-1][q] for t in trials]
    def spread(xs):
        return f'{min(xs):.3f}–{max(xs):.3f}×'
    print(f'# Repeating `{name}` against v47\n')
    print(f'{len(trials)} orders, {sum(t[2] for t in trials)} paired rounds per shared '
          f'input. {len(cases)} inputs appear in every run. {len(target)} are in the '
          'expanded suite. Only these common inputs appear here. The experiments '
          'use different sets of readers and run under different host loads. '
          'Each order has equal weight in the cross-run comparisons. No measurements '
          'from the warmups enter the table.\n')
    print('## Time across the shared panel subset\n')
    print('Times are sums of per-query medians in milliseconds within each order. '
          'Host load is the range of one-minute averages over that whole order. '
          'Neither the per-order ratios nor the query scores are a complete release result.\n')
    print('| Order | Pairs | Host load | v47 | Reader | DuckDB | vs v47 | vs DuckDB |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for tag,side,n,load,m in trials:
        z,d,t=[sum(m[k]['times'][j] for k in target) for j in (0,1,2)]
        print(f'| [{tag}-{side}]({tag}-summary.md) | {n} | {load[0]:.0f}–{load[1]:.0f} | '
              f'{z:.1f} | {t:.1f} | {d:.1f} | {z/t:.3f}× | {d/t:.3f}× |')
    print('\n## Repeated effects\n')
    print('The table reports medians of paired effects from each order. The range spans '
          'all orders. Saved time is the paired v47 time minus reader time. CPU is '
          'a ratio of whole-guest CPU times. Disk counts all calls with guest reads, '
          'in v47 / DuckDB / reader order. These counts can include other guest work. '
          'The counts describe repeatability. They do not establish significance.\n')
    print('| Input | Won orders | vs v47 | Range | Saved ms | CPU | vs DuckDB | Disk |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for k in cases:
        data=stats(k)
        ratios=[m['ratio'] for m in data]
        cpu=[m['cpu'] for m in data]
        saved=median(m['saved'] for m in data)
        cpu_text='—' if None in cpu else f'{median(cpu):.3f}×'
        reads=' / '.join(str(sum(m['reads'][j] for m in data)) for j in range(3))
        print(f"| {EXPANDED.get(k,k)} | {sum(v>1 for v in ratios)}/{len(ratios)} | "
              f"{median(ratios):.3f}× | {spread(ratios)} | {saved:+.2f} | {cpu_text} | "
              f"{median(m['duck'] for m in data):.3f}× | {reads} |")
    print('\n## Each order\n')
    print('The same v47 executable is the reference in every column.\n')
    print('| Input | '+' | '.join(f'[{t}-{s}]({t}-{s}.csv)' for t,s,*_ in trials)+' |')
    print('|---|'+'---:|'*len(trials))
    for k in cases:
        print('| '+EXPANDED.get(k,k)+' | '+' | '.join(f"{m['ratio']:.3f}×" for m in stats(k))+' |')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('folder',type=Path)
    p.add_argument('reader')
    p.add_argument('tags',nargs='+')
    args=p.parse_args()
    render(load_comparisons(args.folder,args.reader,args.tags),args.reader)
