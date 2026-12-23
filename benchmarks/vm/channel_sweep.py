"""Compare mixed query sequences without holding two ZeroLang workspaces open."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import itertools
from pathlib import Path
import re
from statistics import geometric_mean,median
import subprocess
import sys

from goal_report import EXPANDED,SUITE,load
from workload_sweep import (VM,BIN,TRACES,REFERENCE,DRIVERS,DUCK,TIMER,V47,
                            files,hashes,summary)

ENGINES=('duck','v47','channel-fresh','channel-keys','channel-small','channel-all')
PILOT=['taxi','Title','adgroups','original37','original38']
CASES=['phrases100','top100','report-Q14-100','report-Q15-100','original37','original38']


def rotation(side):
    pattern=[0,1,5,2,4,3]
    if side=='b':
        pattern.reverse()
    grid=[[ENGINES[(i+seat)%6] for seat in pattern] for i in range(6)]
    assert all(sorted(row)==sorted(ENGINES) for row in [*grid,*zip(*grid)])
    pairs=Counter((a,b) for row in grid for a,b in zip(row,row[1:]))
    assert pairs==Counter(itertools.permutations(ENGINES,2))
    return grid


def measure(path,keys,side):
    command=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),
             path.stem,VM/'guests.sh','apple','bash','/scripts/vm/channel_sweep.sh',side,*keys]
    with path.open('x') as output,path.with_suffix('.log').open('x') as log:
        result=subprocess.run(command,stdout=output,stderr=log)
    if result.returncode:
        print('\n'.join(path.with_suffix('.log').read_text().splitlines()[-6:]),file=sys.stderr)
        result.check_returncode()


def check(path,keys,side,oracle):
    lines=[line.split() for line in path.with_suffix('.log').read_text().splitlines()]
    assert lines[6]==['CLOCK_MONOTONIC',TIMER]
    recorded={Path(p).name:h for h,p in lines[:6]}
    assert recorded=={k:sha256((BIN/k).read_bytes()).hexdigest() for k in ('duckdb',*ENGINES[1:])}
    assert recorded['duckdb']==DUCK and recorded['v47']==V47
    assert lines[7:]==[[k,oracle[k],'-'] for k in keys]
    sample=defaultdict(dict)
    sizes=defaultdict(set)
    with path.open() as source:
        rows=csv.DictReader(source)
        expected=((n,i,engine,p,k) for n,row in enumerate(rotation(side))
                  for i,engine in enumerate(row) for p in (1,2) for k in keys)
        for row,position in zip(rows,expected,strict=True):
            assert None not in row and None not in row.values()
            actual=(int(row.pop('block')),int(row.pop('seat')),row.pop('engine'),
                    int(row.pop('pass')),row.pop('case'))
            assert position==actual,(path,actual,position)
            n,_,engine,p,k=actual
            data={k:int(v) for k,v in row.items()}
            assert data['us']>0 and data['stop_us']>=0
            assert (data['stop_us']>0)==(engine in ENGINES[2:] and p==2 and k==keys[-1])
            assert data['virtual_kib']>=data['rss_kib']>=0
            assert (data['virtual_kib']==0)==(engine=='v47')
            assert data['read_bytes']>=0 and data['cpu_us']>=0
            sizes[engine].add(data['virtual_kib'])
            sample[side,n,p][engine,k]=data
    assert all(len(sizes[e])==1 for e in ENGINES[2:])
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        phases=list(csv.DictReader(f))
    assert phases[0]['point']=='start' and phases[-1]['point']=='finish'
    return sample,trace


def comparison(trials,keys,tag):
    print(f'# Two consecutive lists of {len(keys)} queries with changing arguments\n')
    print('Each ZeroLang session receives a different argument list on every call. '
          'Files are reopened and all work is recomputed. The CLI reference starts v47 '
          'from scratch on every query. The fresh session releases every mapping used '
          'for query data. Keys retains record pages only. Small also retains and clears '
          '16 MiB of slots, and All does the same with all 128 MiB. None reuse any '
          'previous result, input mapping or index entry. Only one ZeroLang reader is '
          'live at a time. This is a separate diagnostic on the local Apple guest.\n')
    print('There are six blocks per direction. Each engine runs two consecutive lists '
          'per block. Every engine occupies each seat exactly once and every ordered '
          'pair occurs once within blocks in each direction. Direction B reverses '
          'query order and seat sequence. DuckDB 2.0.1 stays open with eight threads '
          'throughout each direction and supplies the initial warmup answers. Every '
          'timed response is compared with these and the original release digests.\n')
    print('Each time includes sending the query, executing it and collecting output. '
          'The first call includes starting the ZeroLang reader. The session cleanup '
          'occurs before every reply. The final shutdown is charged to the second '
          'list in the pass totals. The per-query medians exclude that final shutdown. '
          'Only preparation of arguments and comparisons happen outside the timer.\n')
    def t(row,e,k):
        return row[e,k]['us']/1000
    def total(row,e):
        return sum((row[e,k]['us']+row[e,k]['stop_us'])/1000 for k in keys)
    def summed(data,e,selection):
        return sum(median(t(x,e,k) for x in data) for k in selection)
    def fraction(data,a,b):
        return median(total(x,a)/total(x,b) for x in data)
    def series(arg=None):
        return [v for (side,n,p),v in trials.items() if arg in (None,side,p)]
    print('## Cost of changing queries\n')
    print('Summed uses the ratio of summed medians. Geometric gives each paired '
          'query speedup equal weight. List speedups are medians of whole-list ratios '
          'in the same block and pass. Peak is the largest resident size observed '
          'after any reply. Zero for the CLI means the process has already exited.\n')
    print('| Reader | Summed ms | Summed vs DuckDB | Geometric vs DuckDB | List vs DuckDB | Lists ≥ 2× | List vs v47 | List vs fresh | Peak MiB |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    data=series()
    assert len(data)==24
    for e in ENGINES:
        ms=summed(data,e,keys)
        ratios=[total(x,'duck')/total(x,e) for x in data]
        peak=max(x[e,k]['rss_kib'] for x in data for k in keys)/1024
        geo=geometric_mean(median(t(x,'duck',k)/t(x,e,k) for x in data) for k in keys)
        print(f'| {e} | {ms:.1f} | {summed(data,"duck",keys)/ms:.3f}× | {geo:.3f}× | '
              f'{median(ratios):.3f}× | {sum(r>=2 for r in ratios)}/24 | '
              f'{fraction(data,"v47",e):.3f}× | {fraction(data,"channel-fresh",e):.3f}× | {peak:.1f} |')
    print('\n## Does the benefit survive the first list?\n')
    print('List A and B compare whole lists to the fresh session in each direction. '
          'The first and second columns compare the corresponding lists to DuckDB. '
          'The final column measures a complete two-list block, including shutdown.\n')
    print('| Reader | List A | List B | First vs DuckDB | Second vs DuckDB | Stop ms | Both vs DuckDB |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for e in ENGINES[1:]:
        stops=[sum(x[e,k]['stop_us'] for k in keys)/1000 for x in series(2)]
        def double(side,n,engine):
            return sum(total(trials[side,n,p],engine) for p in (1,2))
        ratios=[double(side,n,'duck')/double(side,n,e) for side in 'ab' for n in range(6)]
        vs=[fraction(series(s),'channel-fresh',e) for s in 'ab']
        passes=[fraction(series(p),'duck',e) for p in (1,2)]
        print(f'| {e} | {vs[0]:.3f}× | {vs[1]:.3f}× | {passes[0]:.3f}× | {passes[1]:.3f}× | '
              f'{median(stops):.2f} | {median(ratios):.3f}× |')
    if keys==list(EXPANDED):
        print('\n## Same calls, different subsets\n')
        print('Ratios of summed medians for the two familiar subsets and for the six '
              'reports including Q6, Q13, Q14, Q15, Q37 and Q38.\n')
        print('| Reader | Core 14 | Additional 4 | Six reports |')
        print('|---|---:|---:|---:|')
        for e in ENGINES[1:]:
            parts=[list(SUITE),[k for k in keys if k not in SUITE],CASES]
            scores=[summed(data,'duck',part)/summed(data,e,part) for part in parts]
            print('| '+e+' | '+' | '.join(f'{r:.3f}×' for r in scores)+' |')
    print('\n## Query medians in milliseconds\n')
    print('| Query | DuckDB | v47 | Fresh | Keys | Small | All |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for k in keys:
        values=[median(t(x,e,k) for x in data) for e in ENGINES]
        print('| '+EXPANDED[k]+' | '+' | '.join(f'{v:.2f}' for v in values)+' |')
    print('\n## Cost of retained memory\n')
    print('Each row gives total guest page faults, kernel milliseconds and disk reads '
          'in MiB per complete list, then the peak reader RSS after any response in '
          'the list. These are medians of the same 24 lists. Resource counters cover '
          'the guest and can lag. Physical disk activity on the Mac may differ.\n')
    print('| Reader | Guest faults | Kernel ms | Reads MiB | Retained MiB |')
    print('|---|---:|---:|---:|---:|')
    for e in ENGINES:
        def resource(field,scale):
            return median(sum(x[e,k][field] for k in keys)/scale for x in data)
        kept=median(max(x[e,k]['rss_kib'] for k in keys)/1024 for x in data)
        print(f'| {e} | {resource("faults",1):,.0f} | {resource("kernel_us",1000):,.0f} | '
              f'{resource("read_bytes",1048576):,.1f} | {kept:.1f} |')
    print(f'\n[Order A]({tag}-a.csv) · [Order B]({tag}-b.csv)\n')


def main():
    parser=ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and re.fullmatch('[a-zA-Z0-9-]+',args.tag)
    _,oracle,sign=load(REFERENCE,'table',True)
    assert set(oracle)==set(EXPANDED) and sign==(V47,DUCK,V47,TIMER)
    keys=PILOT if args.pilot else list(EXPANDED)
    signature=[*DRIVERS,VM/'channel_sweep.py',VM/'channel_sweep.sh',VM/'channel_client.sh',
               *(BIN/name for name in ('v47','duckdb','monotonic',*ENGINES[2:])),
               REFERENCE,REFERENCE.with_suffix('.log')]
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
    trials={}
    traces=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,order,side)
        assert hashes(signature)==header
        rows,trace=check(path,order,side,oracle)
        trials.update(rows)
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),trace,*files(trace)])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        comparison(trials,keys,args.tag)
        summary(traces)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
