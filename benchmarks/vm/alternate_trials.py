"""Repeated-query five-engine crossover on the last eight shards."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from io import StringIO
import re
from statistics import median
import subprocess
import sys

from factors import observations, totals, compare, fmt
from hint_effect import check_readers
from paired_lists import ALTERNATE, TRACES, alternate_oracle, files, summary
from reach_report import collect
from trial_orders import BIN, VM, DRIVERS, check_order, hashes
from trial_summary import read, summary as trial_summary


def check_script():
    orig=(VM/'scan_trials.sh').read_text()
    changed=(VM/'alternate_trials.sh').read_text()
    setup='source /scripts/vm/alternate_cases.sh\n'
    assert changed.count(setup)==1 and changed.count('  alternate_setup "$item"')==1
    assert changed.replace(setup,'').replace('  alternate_setup "$item"','  scan_setup "$item"')==orig


def measure(path, keys, candidates, rounds):
    trace=path.with_name(path.stem+'-load.csv')
    command=[sys.executable, VM/'host_memory.py',trace,path.stem,VM/'guests.sh','apple','env',
             'BASELINE=v47','CASES='+' '.join(keys),'RESOURCES=1','CROSSOVER=1',f'ROUNDS={rounds}',
             'HOST_HITS=0','DROP_INPUTS=0','bash','-ec','source /scripts/vm/alternate_trials.sh',
             'goal','apple',*candidates]
    log=path.with_suffix('.log')
    with path.open('x') as out, log.open('x') as err:
        result=subprocess.run(command,stdout=out,stderr=err)
    if result.returncode:
        print(*log.read_text().splitlines()[-6:],sep='\n',file=sys.stderr)
        result.check_returncode()
    with path.with_name(path.stem+'-stats.csv').open('x') as f:
        for line in log.read_text().splitlines(True):
            if line.startswith('usage,'):
                f.write(line[6:])


def comparison(tag, names, paths, rounds):
    orders=[read(p,'v47',BIN) for p in paths]
    assert orders[0][4]==orders[1][4] and orders[0][4]
    oracle=alternate_oracle(TRACES/'alternate47.log')
    for order,step in zip(orders,(1,-1),strict=True):
        assert order[1]==list(ALTERNATE)[::step] and order[2]==rounds and order[3]==oracle
        assert list(order[0])==list(names[1:])[::step]
    rows={k:[observations(order,names,k) for order in orders] for k in ALTERNATE}
    groups={'All':list(ALTERNATE)}
    special=names[1:]==('control-copy','direct-index-quiet','direct-index-next')
    print('# Other 14 queries · repeated within each query\n')
    print('These are single-query repetitions on shards 92–99. In each direction every '
          'reader sees the same number of warmups, positions, and previous engines. '
          'One DuckDB process per query serves all measured rounds in that direction. '
          'The [complete lists](distance48.md) measure a different access pattern.\n')
    if special:
        check_readers(names)
        reach=collect('paths48',True)
        assert all(reach[k]['extra'] in (0,2) for k in ALTERNATE)
        groups['Prefetch']=[k for k in ALTERNATE if reach[k]['extra']]
        groups['Other']=[k for k in ALTERNATE if not reach[k]['extra']]
        assert len(groups['Prefetch'])==4 and len(groups['Other'])==10
        print('A has the same bytes as v47. B and C differ at a single instruction. '
              'B calculates the address and C also issues the prefetch. The Prefetch '
              'subset contains all four queries reaching the hint in both '
              '[untimed checks](paths48.md).\n')
    print('Readers A, B and C in order are '+', '.join(f'`{e}`' for e in names[1:])+'. '
          'These labels stay the same in reverse order. Sums use per-query medians '
          'in milliseconds. Ratios above 1 favor the denominator.\n')
    print('| Queries | Order | v47 | A | B | C | DuckDB | v47 / A | v47 / C | B / C | DuckDB / C |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for label,keys in groups.items():
        for di,side in enumerate(('Forward','Reverse','Both')):
            z,a,b,c,d=totals([sum(rows[k],[]) if di==2 else rows[k][di] for k in keys])
            print(f'| {label} ({len(keys)}) | {side} | {z:.2f} | {a:.2f} | {b:.2f} | {c:.2f} | '
                  f'{d:.2f} | {z/a:.3f}× | {z/c:.3f}× | {b/c:.3f}× | {d/c:.3f}× |')
    print('\n## Within-round comparisons\n')
    print('The CPU column compares guest CPU time for B and C. A positive saving is a '
          'median reduction in time relative to B. Wins count all rounds where C was '
          'faster than B.\n')
    print('| Query | v47 / A | v47 / C | B / C forward | B / C reverse | B / C | CPU B / C | Saved ms | Wins | DuckDB / C |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for k,(first,second) in rows.items():
        both=first+second
        effects=(compare(both,0,1),compare(both,0,3),compare(first,2,3),compare(second,2,3),
                 compare(both,2,3),compare(both,2,3,1))
        change=median(t[2]-t[3] for t,_ in both)
        wins=sum(t[2]>t[3] for t,_ in both)
        print(f'| {ALTERNATE[k]} | '+' | '.join(map(fmt,effects))+
              f' | {change:+.2f} | {wins}/{len(both)} | {fmt(compare(both,4,3))} |')
    print(f'\n[Forward]({tag}-a.csv) · [Reverse]({tag}-b.csv) · [Drivers]({tag}-repeats.sha256)\n')
    trial_summary(*paths,'v47',BIN,'Apple guest, local files')


def main():
    p=ArgumentParser()
    p.add_argument('tag')
    p.add_argument('readers',nargs=3)
    p.add_argument('--rounds',type=int,default=20)
    p.add_argument('--audit',action='store_true')
    args=p.parse_args()
    assert __debug__ and args.rounds>0 and args.rounds%20==0
    assert all(re.fullmatch('[a-zA-Z0-9-]+',word) for word in [args.tag,*args.readers])
    names=('v47',*args.readers)
    assert len(set([*names,'table','duck','monotonic','duckdb']))==8
    check_script()
    inputs=[*DRIVERS,VM/'alternate_trials.py',VM/'alternate_trials.sh',VM/'paired_lists.py',
            VM/'alternate_cases.sh',VM/'alternate_check.sh',VM/'factors.py',VM/'hint_effect.py',
            VM/'reach_report.py',TRACES/'alternate47.log',TRACES/'paths48-evidence.sha256',
            *(BIN/k for k in (*names,'duckdb','monotonic'))]
    before=hashes(inputs)
    row=dict(cases=' '.join(ALTERNATE),rounds=str(args.rounds),baseline='v47',
             candidates=' '.join(args.readers),crossover='1')
    def stamp(suffix,contents):
        path=TRACES/(args.tag+suffix)
        if args.audit:
            assert path.read_text()==contents,path
        else:
            with path.open('x') as f:
                f.write(contents)
        return path
    paths=[]
    traces=[]
    evidence=[stamp('-repeats.sha256',before),stamp('-protocol.txt','\t'.join(row.values())+'\n')]
    for sense,side in ((1,'a'),(-1,'b')):
        path=TRACES/f'{args.tag}-{side}.csv'
        trace=path.with_name(path.stem+'-load.csv')
        if not args.audit:
            measure(path,list(ALTERNATE)[::sense],args.readers[::sense],args.rounds)
        assert hashes(inputs)==before
        check_order(path,row,sense)
        paths.append(path)
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),
                         trace,*files(trace)])
        print('Checked',path.stem,flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        comparison(args.tag,names,paths,args.rounds)
        summary(traces)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
