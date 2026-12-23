"""Benchmark a fixed query reopened in a ZeroLang process with reusable workspaces."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
from statistics import geometric_mean,median
import subprocess
import sys

from goal_report import EXPANDED
from trial_summary import read
from workload_sweep import VM,BIN,TRACES,DRIVERS,DUCK,TIMER,V47,files,hashes,summary

ENGINES=('duck','v47','session-fresh','session-keys','session-slots')
CANDIDATES=ENGINES[2:]
REF=TRACES/'starts48-a.csv'
PILOT=['phrases8','top8','self-spread-group']
HEAVY=['phrases100','top100','report-Q14-100','report-Q15-100']


def rotation(side):
    pattern=[0,1,4,2,3]
    if side=='b':
        pattern.reverse()
    rows=[[ENGINES[(block+col)%5] for col in pattern] for block in range(5)]
    assert all(set(column)==set(ENGINES) for column in zip(*rows))
    return rows


def validate_orders():
    counts=Counter((x,y) for side in 'ab' for row in rotation(side) for x,y in zip(row,row[1:]))
    assert counts=={(x,y):2 for x in ENGINES for y in ENGINES if x!=y}


def measure(path,order,side):
    trace=path.with_name(path.stem+'-load.csv')
    command=[sys.executable,VM/'host_memory.py',trace,path.stem,VM/'guests.sh','apple',
             'bash','/scripts/vm/session_trials.sh',side,*order]
    with path.open('x') as dst,path.with_suffix('.log').open('x') as log:
        proc=subprocess.run(command,stdout=dst,stderr=log)
    if proc.returncode:
        print('\n'.join(path.with_suffix('.log').read_text().splitlines()[-6:]),file=sys.stderr)
        proc.check_returncode()


def check(path,order,side,outputs):
    lines=[line.split() for line in path.with_suffix('.log').read_text().splitlines()]
    assert lines[5]==['CLOCK_MONOTONIC',TIMER]
    recorded={Path(p).name:h for h,p in lines[:5]}
    assert recorded=={k:sha256((BIN/k).read_bytes()).hexdigest()
                      for k in ('duckdb','v47',*CANDIDATES)}
    assert recorded['v47']==V47 and recorded['duckdb']==DUCK
    assert lines[6:]==[[k,outputs[k],'-'] for k in order]
    with path.open() as src:
        rows=list(csv.DictReader(src))
    expected=[(case,i,seat,exe,call) for case in order for i,row in enumerate(rotation(side))
              for seat,exe in enumerate(row) for call in range(3)]
    matched=defaultdict(lambda:defaultdict(list))
    assert len(rows)==len(expected)
    for row,wanted in zip(rows,expected):
        assert None not in row and None not in row.values()
        actual=(row.pop('case'),int(row.pop('block')),int(row.pop('position')),
                row.pop('engine'),int(row.pop('call')))
        assert actual==wanted
        case,block,seat,exe,turn=actual
        numbers={k:int(v) for k,v in row.items()}
        assert numbers['us']>0 and numbers['stop_us']>=0
        assert (numbers['stop_us']>0)==(exe in CANDIDATES and turn==2)
        assert numbers['virtual_kib']>=numbers['retained_kib']>=0
        assert (numbers['virtual_kib']==0)==(exe=='v47')
        matched[case][exe].append(numbers)
    for case in order:
        for exe in CANDIDATES:
            # Variations in RSS are expected. The virtual mappings should be
            # identical once the parent has acknowledged completion.
            assert len({r['virtual_kib'] for r in matched[case][exe]})==1,(case,exe)
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        stats=list(csv.DictReader(f))
    assert stats[0]['point']=='start' and stats[-1]['point']=='finish'
    return matched,trace


def comparison(trials,keys):
    print('# Reopening the same query in a ZeroLang session\n')
    print('Diagnostic only. Each block starts one ZeroLang reader at a time. The first call '
          'includes launching it. Two further calls retain the argument list and, where '
          'eligible, anonymous pages used for string keys. Every call reopens the files, '
          'decodes the data and computes a new answer. Cleanup precedes the response. '
          'Shutdown releases the remaining memory before the next block. All responses '
          'match the original references. One eight-thread DuckDB process stays open '
          'per direction. The fresh-process v47 reader uses the original file output. '
          'Session times also include a pipe round trip and collecting the output.\n')
    print('There are five blocks per engine per query in each order. The second direction '
          'reverses both the queries and positions. All ordered pairs of different engines '
          'occur twice as adjacent blocks within a rotation. Repeat columns use both later '
          'calls in every block, 20 matched rounds. The three-call comparison sums the '
          'first call, both repeats and shutdown for each block. Ratios above 1 favor '
          'the listed reader. Medians include all measurements. These workloads are '
          'selected controls and do not enter release scores.\n')
    print('The fresh session releases its mappings for every query. Keys retains only '
          'the record area. Slots also retains the index and clears its full 128 MiB '
          'on eligible calls. Both reset new and abandoned record counts. None retain '
          'file mappings or decoded query state.\n')
    both={}
    def repeats(rows):
        return [row for i,row in enumerate(rows) if i%3]
    def times(rows):
        return [r['us']/1000 for r in repeats(rows)]
    def blocks(rows):
        return [sum(r['us']+r['stop_us'] for r in rows[i:i+3])/1000 for i in range(0,len(rows),3)]
    def ratio(a,b):
        assert len(a)==len(b)>0
        return median(x/y for x,y in zip(a,b))
    for k in keys:
        both[k]={e:trials[0][k][e]+trials[1][k][e] for e in ENGINES}
    if all(k in keys for k in HEAVY):
        print('## Four full string-heavy queries\n')
        print('Q6, Q13, Q14 and Q15 each enter once. The first two ratios use '
              'the sum of query medians. The final column includes startup and shutdown.\n')
        print('| Reader | Repeat ms | Summed vs v47 | Summed vs DuckDB | Geometric vs DuckDB | Three calls vs DuckDB |')
        print('|---|---:|---:|---:|---:|---:|')
        def cost(e,fn=times):
            return sum(median(fn(both[k][e])) for k in HEAVY)
        for e in ENGINES[1:]:
            geo=geometric_mean(ratio(times(both[k]['duck']),times(both[k][e])) for k in HEAVY)
            print(f'| {e} | {cost(e):.2f} | {cost("v47")/cost(e):.3f}× | {cost("duck")/cost(e):.2f}× | '
                  f'{geo:.2f}× | {cost("duck",blocks)/cost(e,blocks):.2f}× |')
    for e in CANDIDATES:
        print(f'\n## {e}\n')
        print('First, repeat and shutdown times are milliseconds. A and B compare the '
              'repeats to the resident control in their respective orders. The last three '
              'columns show paired ratios over both orders.\n')
        print('| Workload | First | Repeat | Stop | A | B | vs v47 | vs DuckDB | Three calls vs DuckDB |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
        for k in keys:
            label=EXPANDED.get(k,k)
            t=both[k][e]
            first=median(r['us'] for r in t[::3])/1000
            stop=median(r['stop_us'] for r in t[2::3])/1000
            a,b=[ratio(times(p[k]['session-fresh']),times(p[k][e])) for p in trials]
            print(f'| {label} | {first:.2f} | {median(times(t)):.2f} | {stop:.2f} | {a:.3f}× | {b:.3f}× | '
                  f' {ratio(times(both[k]["v47"]),times(t)):.3f}× | {ratio(times(both[k]["duck"]),times(t)):.2f}× | '
                  f'{ratio(blocks(both[k]["duck"]),blocks(t)):.2f}× |')
    print('\n## Anonymous memory and guest CPU\n')
    print('Each cell lists the fresh session, retained keys and retained slots in that '
          'order. RSS is the resident process size after completion, in MiB. Guest '
          'page faults and aggregate kernel CPU time in milliseconds are cgroup deltas '
          'around the call, including other processes in the guest. Counters can update '
          'in batches. The table uses median repeat values.\n')
    print('| Workload | RSS MiB | Faults | Major | Kernel ms |')
    print('|---|---:|---:|---:|---:|')
    for k in keys:
        def show(field,unit=1):
            return ' / '.join(f"{median(r[field] for r in repeats(both[k][e]))/unit:,.1f}" for e in CANDIDATES)
        print(f'| {EXPANDED.get(k,k)} | {show("retained_kib",1024)} | {show("faults")} | {show("major")} | {show("kernel_us",1000)} |')


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and re.fullmatch('[a-zA-Z0-9-]+',args.tag)
    validate_orders()
    _,keys,_,outputs,*_=read(REF,'v47',BIN)
    keys=PILOT if args.pilot else keys
    assert all(k in outputs for k in keys)
    signature=[*DRIVERS,VM/'trial_summary.py',VM/'session_trials.sh',VM/'session_trials.py',
               *(BIN/name for name in ('v47','duckdb','monotonic',*CANDIDATES)),
               REF,REF.with_suffix('.log'),REF.with_name(REF.stem+'-stats.csv'),
               REF.with_name(REF.stem+'-load.csv')]
    header=hashes(signature)
    def stamp(suffix,value):
        p=TRACES/(args.tag+suffix)
        if args.audit:
            assert p.read_text()==value,p
        else:
            with p.open('x') as out:
                out.write(value)
        return p
    evidence=[stamp('-drivers.sha256',header),stamp('-config.txt',' '.join(keys)+'\n')]
    trials=[]
    traces=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,order,side)
        assert hashes(signature)==header
        rows,trace=check(path,order,side,outputs)
        trials.append(rows)
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),trace,*files(trace)])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        comparison(trials,keys)
        print(f'\n[Order A]({args.tag}-a.csv) · [Order B]({args.tag}-b.csv)\n')
        summary(traces)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
