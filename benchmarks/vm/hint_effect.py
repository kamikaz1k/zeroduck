"""Distinguish the secondary prefetch from reader order and code placement."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from hashlib import sha256
from statistics import median
import sys

from factors import BIN, VM, plans, read, observations, totals, compare, fmt, run
from paired_lists import EXPANDED, TRACES
from reach_report import collect


def check_readers(names):
    assert names==('v47','control-copy','direct-index-quiet','direct-index-next')
    old,copy,off,on=[(BIN/k).read_bytes() for k in names]
    assert old==copy
    i=120+4*12203
    assert len(on)==len(off)==120+4*12206
    assert on[:i]==off[:i] and on[i+4:]==off[i+4:]
    assert on[i:i+4].hex()=='e069a5f8' and off[i:i+4].hex()=='1f2003d5'


def sets(paths):
    keys=list(EXPANDED)
    assert all(paths[k][name] in (0,2) for k in keys for name in ('refs','index','queue','extra'))
    hint=[k for k in keys if paths[k]['extra']]
    other=[k for k in keys if not paths[k]['extra']]
    affected=[k for k in keys if any(paths[k][name] for name in ('refs','index','queue'))]
    control=[k for k in keys if k not in affected]
    assert set(hint)<=set(affected)
    assert (len(keys),len(affected),len(control),len(hint),len(other))==(18,6,12,4,14)
    return {'All':keys,'Changed':affected,'Untouched':control,'Hint':hint,'No hint':other}


def load_rows(row,folder):
    names=(row['baseline'],*row['candidates'].split())
    check_readers(names)
    assert row['storage']=='local' and row['crossover']=='1'
    orders=[read(folder/(row['tag']+'-'+s+'.csv'),names[0],BIN) for s in 'ab']
    a,b=orders
    assert a[1]==b[1][::-1]==list(EXPANDED)
    assert a[2]==b[2] and a[3]==b[3] and a[4]==b[4] and a[4]
    assert list(a[0])==list(b[0])[::-1]==list(names[1:])
    return {k:[observations(order,names,k) for order in orders] for k in a[1]}


def summary(rows,group,direction):
    parts=[rows[k][0]+rows[k][1] if direction==2 else rows[k][direction] for k in group]
    base,copy,off,on,db=totals(parts)
    return (base,copy,off,on,db,base/copy,base/on,off/on,db/on)


def report(row,rows,groups):
    tag=row['tag']
    n=sum(map(len,rows[next(iter(rows))]))
    print('# Does a second prefetch help?\n')
    print(f'All five engines ran {n} measured rounds per query across two directions. '
          'A and B reverse the order of queries and candidates. The copy and v47 '
          'have identical bytes. Off and On differ at only one instruction. Both '
          'compute the address, but only On requests the data. Both keep the '
          'direct offsets and smaller reducer. Ratios over one favor the denominator. '
          f'[All calls]({tag}-summary.md) · [Resources]({tag}-io.md)\n')
    print('Changed and Untouched separate the six queries reaching a changed operation '
          'from the other twelve. Hint and No hint split the same 18 by whether the '
          'secondary prefetch ran in both [untimed checks](paths48.md). The two splits '
          'overlap. There is no timing correction for the controls.\n')
    print('## Summed median times in milliseconds\n')
    print('| Queries | Order | v47 | Copy | Off | On | DuckDB | v47 / Copy | v47 / On | Off / On | DuckDB / On |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for label,keys in groups.items():
        for i,name in enumerate(['A','B','Both']):
            s=summary(rows,keys,i)
            print(f'| {label} ({len(keys)}) | {name} | '+' | '.join(
                [*(f'{x:.2f}' for x in s[:5]),*map(fmt,s[5:])])+' |')
    print('\n## Paired ratios\n')
    print('Each ratio is a median of within-round time ratios. CPU uses guest-wide '
          'CPU time. A positive millisecond difference is a median saving from the '
          'prefetch. Wins compare elapsed time and use every measured round.\n')
    print('| Query | Hint | v47 / Copy | v47 / On | Off / On A | Off / On B | Off / On | CPU off / on | Saved ms | Wins | DuckDB / On |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for k,(a,b) in rows.items():
        both=a+b
        seen='Yes' if k in groups['Hint'] else 'No'
        ratios=[compare(both,0,1),compare(both,0,3),compare(a,2,3),compare(b,2,3),
                compare(both,2,3),compare(both,2,3,1)]
        delta=median(v[2]-v[3] for v,_ in both)
        wins=sum(v[2]>v[3] for v,_ in both)
        print(f'| {EXPANDED[k]} | {seen} | '+' | '.join(map(fmt,ratios))+
              f' | {delta:+.2f} | {wins}/{n} | {fmt(compare(both,4,3))} |')
    print('\n## Executables\n')
    for name in (row['baseline'],*row['candidates'].split(),'duckdb'):
        print(f"* {name} · `{sha256((BIN/name).read_bytes()).hexdigest()}`")


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    args=parser.parse_args()
    row=plans(VM/'trials48.tsv')[args.tag]
    with redirect_stdout(sys.stderr):
        run(row,TRACES,audit=True)
    report(row,load_rows(row,TRACES),sets(collect('paths48',True)))
