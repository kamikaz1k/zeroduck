"""Measure whole query lists per engine under a resident DuckDB session."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
from statistics import geometric_mean, median
import subprocess
import sys
from goal_io import usage
from goal_report import load, SUITE, EXPANDED
from host_memory import files,summary
from trial_orders import VM, BIN, hashes

TRACES=Path('benchmarks/results/goal')
REFERENCE=TRACES/'v47-repeat-expanded-a.csv'
DUCK='d889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627'
TIMER='925ead931c4c2dab5dec8f7093ce171223e6786fb0d9a1eceba0ecd06d3b9bf0'
V47='28edb8cf1e3c066f330be43dc1406c947771fa963993c51f03be1386b039bf0e'
DRIVERS=[VM/name for name in ('workload_sweep.py','workload_sweep.sh','scan_cases.sh','clock.sh',
                             'host_trace.py','host_memory.py','guests.sh','goal_io.py','goal_report.py',
                             'trial_orders.py')]+[Path('benchmarks/runtime_cases.sh')]
PILOT=['taxi','adgroups','original38','report-Q11-100']


def measure(dst,keys,reader,rounds):
    command=[sys.executable,VM/'host_memory.py',dst.with_name(dst.stem+'-load.csv'),
             dst.stem,VM/'guests.sh','apple','bash','/scripts/vm/workload_sweep.sh',
             reader,str(rounds),*keys]
    with dst.open('x') as output,dst.with_suffix('.log').open('x') as log:
        result=subprocess.run(command,stdout=output,stderr=log)
    if result.returncode:
        print('\n'.join(dst.with_suffix('.log').read_text().splitlines()[-6:]),file=sys.stderr)
        result.check_returncode()
    with dst.with_name(dst.stem+'-stats.csv').open('x') as stats:
        for line in dst.with_suffix('.log').read_text().splitlines(True):
            if line.startswith('usage,'):
                stats.write(line[6:])


def check(dst,keys,reader,rounds):
    data,outputs,sign=load(dst,'table',True)
    _,expected,reference=load(REFERENCE,'table',True)
    assert reference==(V47,DUCK,V47,TIMER)
    assert set(expected)==set(EXPANDED)
    digest=sha256((BIN/reader).read_bytes()).hexdigest()
    assert sign==(digest,DUCK,digest,TIMER)
    assert outputs=={k:expected[k] for k in keys} and list(data)==keys
    assert all(len(rows)==rounds for rows in data.values())
    # A complete list must finish before the next engine begins.
    actual=list(usage(dst))
    with dst.open() as f:
        rows=list(csv.DictReader(f))
    assert [(int(r['round']),int(r['position']),r['engine'],r['case']) for r in rows]==[
        (n,pos,('table','duck')[(n+pos)%2],key)
        for n in range(rounds+1) for pos in (0,1) for key in keys]
    stats=defaultdict(lambda:defaultdict(list))
    for row in actual:
        stats[row['case']][row['engine']].append(row)
    assert all(len(stats[k][e])==rounds for k in keys for e in ['table','duck'])
    trace=dst.with_name(dst.stem+'-load.csv')
    with trace.open() as f:
        host=list(csv.DictReader(f))
    assert host[0]['point']=='start' and host[-1]['point']=='finish'
    return data,stats,trace


def totals(cases,keys):
    z,d=[sum(median(row[i] for row in cases[k]) for k in keys) for i in (0,1)]
    geo=geometric_mean(median(y/x for x,y,_ in cases[k]) for k in keys)
    runs=len(cases[keys[0]])
    ratios=[sum(cases[k][i][1] for k in keys)/sum(cases[k][i][0] for k in keys) for i in range(runs)]
    return geo,z,d,ratios


def report(trials,keys,reader,rounds):
    full=keys==list(EXPANDED)
    print(f'# Complete list per engine · {reader} · {len(keys)} queries\n')
    print(f'Each engine visits every query once before switching. {2*rounds} measured '
          'rounds per query, plus one warmup list per engine in each direction. '
          'The first engine alternates by round. The second campaign reverses query order. '
          'One DuckDB 2.0.1 process stays open per direction, with eight threads. '
          'Each ZeroLang call starts a new process with the same CPU budget. '
          'Times include output. Query setup and validation are outside the timer. '
          'Every result matches the original 18-query run. The guest keeps its page '
          'cache between queries and sweeps. Disk reads are allowed. This test is '
          'separate from the published back-to-back comparisons.\n')
    print('Each summed speedup uses a sum of per-query medians. The sweep column '
          'instead gives the median of the complete time ratios for corresponding '
          'passes. A positive gap is the time ZeroLang must save to take half of '
          'DuckDB’s summed time. The 14 and four are subsets of the same passes.\n')
    print('| Direction | Queries | Geometric | ZeroLang ms | DuckDB ms | Summed | Gap ms | Sweep | Sweeps ≥ 2× |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    merged={k:trials[0][0][k]+trials[1][0][k] for k in keys}
    subsets=[('All',keys)]
    if full:
        subsets.extend([('Original 14',list(SUITE)),('Added four',[k for k in keys if k not in SUITE])])
    for label,cases in [('Forward',trials[0][0]),('Reverse',trials[1][0]),('Both',merged)]:
        for part,subset in subsets:
            g,z,d,series=totals(cases,subset)
            print(f'| {label} | {part} | {g:.2f}× | {z:.2f} | {d:.2f} | {d/z:.2f}× | '
                  f'{z-d/2:+.2f} | {median(series):.2f}× | {sum(v>=2 for v in series)}/{len(series)} |')
    print('\n## Paired queries\n')
    print('Engine medians in milliseconds. Speedups are medians of per-round DuckDB / '
          'ZeroLang times. The remaining columns give median whole-guest CPU time '
          'in milliseconds and the number of calls reporting block reads, ZeroLang '
          'first. Guest reads can hit the host cache.\n')
    print('| Query | ZeroLang | DuckDB | Forward | Reverse | All | CPU | Reads |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for k in keys:
        z,d=(median(row[i] for row in merged[k]) for i in (0,1))
        ratio=lambda cases:median(y/x for x,y,_ in cases[k])
        stats=[trials[0][1][k][e]+trials[1][1][k][e] for e in ('table','duck')]
        reads=' / '.join(str(sum(int(r['read_bytes'])>0 for r in s)) for s in stats)
        cpu=' / '.join(f"{median(int(r['cpu_us']) for r in s)/1000:.1f}" for s in stats)
        print(f'| {EXPANDED[k]} | {z:.2f} | {d:.2f} | {ratio(trials[0][0]):.2f}× | '
              f'{ratio(trials[1][0]):.2f}× | {ratio(merged):.2f}× | {cpu} | {reads} |')
    print()
    summary([trial[2] for trial in trials])
    print()
    print(' · '.join(f'[{name}]({name}.csv)' for name in
                     [trial[2].stem.removesuffix('-load') for trial in trials]))


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('tag')
    ap.add_argument('reader')
    ap.add_argument('--rounds',type=int,default=6)
    ap.add_argument('--pilot',action='store_true')
    ap.add_argument('--audit',action='store_true')
    args=ap.parse_args()
    assert __debug__ and args.rounds>=2 and args.rounds%2==0
    assert all(re.fullmatch('[a-zA-Z0-9-]+',a) for a in (args.tag,args.reader))
    keys=PILOT if args.pilot else list(EXPANDED)
    signature=[*DRIVERS,*(BIN/p for p in (args.reader,'duckdb','monotonic')),REFERENCE,REFERENCE.with_suffix('.log')]
    original=hashes(signature)
    def stamp(suffix,content):
        path=TRACES/(args.tag+suffix)
        if args.audit:
            assert path.read_text()==content,path
        else:
            with path.open('x') as stream:
                stream.write(content)
        return path
    evidence=[stamp('-drivers.sha256',original),stamp('-config.txt',f'{args.reader} {args.rounds} {" ".join(keys)}\n')]
    trials=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,order,args.reader,args.rounds)
        assert hashes(signature)==original
        data=check(path,order,args.reader,args.rounds)
        trials.append(data)
        evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),
                         data[2],*files(data[2])])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        report(trials,keys,args.reader,args.rounds)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
