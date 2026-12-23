"""Separate per-request mapping, retention, immediate discard and reclaimable records."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from itertools import permutations
from pathlib import Path
import re
from statistics import geometric_mean, median
import subprocess
import sys

from goal_report import EXPANDED, load
from paired_lists import ALTERNATE, alternate_oracle
from workload_sweep import VM, BIN, TRACES, REFERENCE, V47, DUCK, TIMER, DRIVERS, files, hashes, summary


ENGINES=('duck','v47','channel-fresh','channel-keys','channel-free','channel-hard')
ALTERNATE_REFERENCE=TRACES/'alternate47.log'
COLUMNS='block seat engine pass case us stop_us rss_kib virtual_kib cpu_us kernel_us read_bytes faults major'.split()
EXTRA=[VM/f for f in ('reclaim.py','reclaim.sh','alternate_cases.sh','paired_lists.py','channel_client.sh')]
PILOT=('check-campaign','check-original','check-pages','check-prefix','check-titles')


def rotation(side):
    pattern=(0,1,5,2,4,3)
    if side=='b':
        pattern=pattern[::-1]
    order=[[ENGINES[(block+seat)%6] for seat in pattern] for block in range(6)]
    assert all(set(r)==set(ENGINES) for r in [*order,*zip(*order)])
    assert Counter((a,b) for r in order for a,b in zip(r,r[1:]))==Counter(permutations(ENGINES,2))
    return order


def measure(path,keys,side):
    cmd=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),
         path.stem,VM/'guests.sh','apple','bash','/scripts/vm/reclaim.sh',side,*keys]
    with path.open('x') as out, path.with_suffix('.log').open('x') as err:
        p=subprocess.run(cmd,stdout=out,stderr=err)
    if p.returncode:
        print(*path.with_suffix('.log').read_text().splitlines()[-8:],sep='\n',file=sys.stderr)
        p.check_returncode()


def read(path,keys,side,oracle):
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        rows=list(csv.DictReader(f))
    assert rows[0]['point']=='start' and rows[-1]['point']=='finish'
    logs=[l.split() for l in path.with_suffix('.log').read_text().splitlines()]
    checks={Path(p).name:h for h,p in logs[:6]}
    assert checks=={e:sha256((BIN/e).read_bytes()).hexdigest() for e in ('duckdb',*ENGINES[1:])}
    assert checks['duckdb']==DUCK and checks['v47']==V47
    assert logs[6]==['CLOCK_MONOTONIC',TIMER]
    assert logs[7:]==[[k,oracle[k],'-'] for k in keys]
    trials=defaultdict(dict)
    sizes=defaultdict(set)
    with path.open() as src:
        rows=csv.DictReader(src)
        assert rows.fieldnames==COLUMNS
        expected=((n,i,e,p,k) for n,r in enumerate(rotation(side)) for i,e in enumerate(r)
                  for p in (1,2) for k in keys)
        for r,position in zip(rows,expected,strict=True):
            assert None not in r and None not in r.values()
            actual=(int(r['block']),int(r['seat']),r['engine'],int(r['pass']),r['case'])
            assert position==actual,(position,actual)
            n,i,e,p,k=position
            row={col:int(r[col]) for col in COLUMNS[5:]}
            assert row['us']>0 and row['stop_us']>=0
            assert (row['stop_us']>0)==(e in ENGINES[2:] and p==2 and k==keys[-1])
            assert row['virtual_kib']>=row['rss_kib']>=0
            assert (row['virtual_kib']==0)==(e=='v47')
            assert row['read_bytes']>=0 and row['cpu_us']>=0
            sizes[e].add(row['virtual_kib'])
            trials[side,n,p][e,k]=row
    assert all(len(sizes[e])==1 for e in ENGINES[2:])
    return trials,trace


def report(tag,trials,labels):
    print('# Reclaiming byte-key storage between different queries\n')
    print(f'The Apple guest ran {len(labels)} queries per pass and {len(trials)} passes per engine. '
          'One block contains two consecutive passes per reader, using a new session at the start '
          'of each pair. Each of six blocks per direction assigns a different seat to each reader. '
          'Every ordered pair occurs exactly once within those blocks. B reverses the query list '
          'and the seat pattern. A single eight-thread DuckDB runs throughout each direction. '
          'Its warmup answers match the archived results. Every timed row is checked.\n')
    print('The CLI reader starts afresh on every call. The four channel variants use separate '
          'coordinators and the same v47 query code. Fresh uses new mappings. Keys retains '
          'previously allocated record pages. Free offers the same pages for reclamation '
          'with MADV_FREE. Hard immediately discards them with MADV_DONTNEED. '
          'All variants discard slots and rankings, open the inputs and compute the result anew. '
          'The two retained variants are for one trusted client.\n')
    print('Elapsed times include setup, execution, output and cleanup. Session shutdown is '
          'charged to the final query of the second pass. Summed time uses independent medians '
          'by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB '
          'sum. A positive saving vs Fresh favors the indicated reader. Each two-pass session '
          'counts once in the session comparison.\n')
    def elapsed(row,e,k):
        return row[e,k]['us']+row[e,k]['stop_us']
    def total(row,e):
        return sum(elapsed(row,e,k) for k in labels)
    def series(data,e):
        return [total(r,e) for r in data]
    def summed(data,e):
        return sum(median(elapsed(r,e,k) for r in data) for k in labels)/1000
    def session(data,e):
        a=series(data,e)
        return [x+y for x,y in zip(a[::2],a[1::2],strict=True)]
    print('| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session vs Fresh | Session saving ms | Sessions won |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for side in ('a','b','both'):
        data=[row for (s,_,_),row in sorted(trials.items()) if s==side or side=='both']
        duck=summed(data,'duck')
        before=session(data,'channel-fresh')
        for e in ENGINES[1:]:
            t=summed(data,e)
            passes=[total(row,'duck')/total(row,e) for row in data]
            geo=geometric_mean(median(elapsed(r,'duck',k)/elapsed(r,e,k) for r in data) for k in labels)
            d=list(zip(before,session(data,e),strict=True))
            print(f'| {side.title()} | {e} | {geo:.3f}× | {duck/t:.3f}× | {t:.2f} | {duck:.2f} | '
                  f'{t-duck/2:+.2f} | {median(passes):.3f}× | {sum(x>=2 for x in passes)}/{len(data)} | '
                  f'{median(a/b for a,b in d):.3f}× | {median(a-b for a,b in d)/1000:+.2f} | '
                  f'{sum(a>b for a,b in d)}/{len(d)} |')
    print('\n## Memory and CPU per pass\n')
    print('RSS is the median of the largest reader RSS after a reply in each pass. '
          'Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, '
          'read bytes and faults include the guest cgroup during calls. They omit final shutdown. '
          'A dash in the last column means the process continues or already exited.\n')
    print('| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for e in ENGINES:
        for p in (1,2):
            data=[r for (_,_,i),r in trials.items() if i==p]
            def amount(field):
                return median(sum(r[e,k][field] for k in labels) for r in data)
            rss=median(max(r[e,k]['rss_kib'] for k in labels) for r in data)/1024
            stop=amount('stop_us')/1000
            cells=[e,str(p),f'{median(series(data,e))/1000:.2f}',
                   f'{median(total(r,"duck")/total(r,e) for r in data):.3f}×',
                   f'{amount("cpu_us")/1000:.1f}',f'{amount("kernel_us")/1000:.1f}',
                   f'{amount("read_bytes")/2**20:.1f}',f'{amount("faults"):,.0f}',
                   f'{rss:.1f}' if e!='v47' else '—',f'{stop:.2f}' if stop else '—']
            print('| '+' | '.join(cells)+' |')
    print('\n## Per-query medians in milliseconds\n')
    print('| Query | '+' | '.join(ENGINES)+' |')
    print('|---|'+'---:|'*len(ENGINES))
    for key,label in labels.items():
        print('| '+label+' | '+' | '.join(f'{median(elapsed(r,e,key) for r in trials.values())/1000:.2f}'
                                         for e in ENGINES)+' |')
    print(f'\n[Drivers]({tag}-drivers.sha256) · [Evidence]({tag}-evidence.sha256)\n')


def main():
    parser=ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('panel',choices=('pilot','other','expanded'))
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and re.fullmatch('[a-zA-Z0-9-]+',args.tag)
    if args.panel=='expanded':
        labels=EXPANDED
        _,oracle,sign=load(REFERENCE,'table',True)
        assert sign==(V47,DUCK,V47,TIMER)
        references=[REFERENCE,REFERENCE.with_suffix('.log')]
    else:
        labels=ALTERNATE if args.panel=='other' else {k:ALTERNATE[k] for k in PILOT}
        oracle=alternate_oracle(ALTERNATE_REFERENCE)
        references=[ALTERNATE_REFERENCE]
    signature=[*DRIVERS,*EXTRA,*references,*(BIN/name for name in ('duckdb','monotonic',*ENGINES[1:]))]
    header=hashes(signature)
    def stamp(suffix,text):
        dst=TRACES/(args.tag+suffix)
        if args.audit:
            assert dst.read_text()==text,dst
        else:
            with dst.open('x') as out:
                out.write(text)
        return dst
    evidence=[stamp('-drivers.sha256',header),stamp('-protocol.txt',args.panel+' '+' '.join(labels)+'\n')]
    trials={}
    traces=[]
    for side,order in (('a',list(labels)),('b',list(labels)[::-1])):
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,order,side)
        assert hashes(signature)==header
        rows,trace=read(path,order,side,oracle)
        trials.update(rows)
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),trace,*files(trace)])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        report(args.tag,trials,labels)
        summary(traces)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
