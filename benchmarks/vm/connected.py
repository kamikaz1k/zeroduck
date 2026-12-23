"""Two long-lived processes. Separate first list, steady state and teardown."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from itertools import product
from pathlib import Path
import re
from statistics import median,geometric_mean
import subprocess
import sys

from goal_report import EXPANDED,load
from paired_lists import ALTERNATE,alternate_oracle
from workload_sweep import VM,BIN,TRACES,REFERENCE,V47,DUCK,TIMER,DRIVERS,files,hashes,summary

OTHER=TRACES/'alternate47.log'
PILOT=('check-original','check-pages','check-prefix','check-language','check-titles')
STREAM='round seat engine case us cpu_us kernel_us read_bytes reader_rss_kib duck_rss_kib'.split()
CODES=('channel-fresh','channel-keys','channel-idle','channel-next','channel-pool','channel-busy',
       'channel-reset','channel-brief','channel-lend','channel-pages','channel-log','channel-punch')
EXTRA=[VM/file for file in ('connected.py','connected.sh','alternate_cases.sh','channel_client.sh','paired_lists.py')]


def rotation(reader,side,rounds):
    assert rounds>0 and rounds%4==0 and side in ('a','b')
    order=(reader,'duck') if side=='a' else ('duck',reader)
    pairs=[order]+[order if a else order[::-1] for _ in range(rounds//4) for a in [1,0,0,1]]
    assert Counter(pairs[1:])==Counter({order:rounds//2,order[::-1]:rounds//2})
    assert Counter((a[1],b[0]) for a,b in zip(pairs,pairs[1:]))==Counter(
        {p:rounds//4 for p in product(order,repeat=2)})
    return pairs


def measure(path,reader,side,rounds,keys):
    command=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),
             path.stem,VM/'guests.sh','apple','bash','/scripts/vm/connected.sh',reader,side,str(rounds),*keys]
    with path.open('x') as f,path.with_suffix('.log').open('x') as log:
        status=subprocess.run(command,stdout=f,stderr=log)
    if status.returncode:
        print(path.with_suffix('.log').read_text()[-320:],file=sys.stderr)
        status.check_returncode()


def read(path,reader,side,rounds,keys,oracle,*,sample_log=None):
    order=rotation(reader,side,rounds)
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        host=list(csv.DictReader(f))
    assert host[0]['point']=='start' and host[-1]['point']=='finish'
    text=path.with_suffix('.log').read_text()
    if sample_log is not None:
        text,seen=text.split('SAMPLE\n')
        assert sample_log==seen and sample_log
    log=[r.split() for r in text.splitlines()]
    assert len(log)==8+len(keys)
    assert log[0]==[DUCK,'./duckdb']
    assert log[1][0]==sha256((BIN/reader).read_bytes()).hexdigest() and Path(log[1][1]).name==reader
    assert log[2]==['CLOCK_MONOTONIC',TIMER]
    spans={}
    for p,(phase,names) in enumerate((('open',order[0]),('close',order[0][::-1]))):
        start=3 if p==0 else 6+len(keys)
        for name,row in zip(names,log[start:start+2],strict=True):
            assert row[:2]==[phase,name] and len(row)==3 and int(row[2])>0
            spans[phase,name]=int(row[2])
    assert log[5][:2]==['threads','8'] and len(log[5])==3 and int(log[5][2])>0
    spans['config','duck']=int(log[5][2])
    assert log[6:-2]==[[k,oracle[k],'-'] for k in keys]
    expected=((r,s,e,k) for r,pair in enumerate(order) for s,e in enumerate(pair) for k in keys)
    trials=defaultdict(dict)
    with path.open() as f:
        records=csv.DictReader(f)
        assert records.fieldnames==STREAM
        for row,position in zip(records,expected,strict=True):
            assert None not in row and None not in row.values()
            assert (int(row['round']),int(row['seat']),row['engine'],row['case'])==position
            r,s,e,k=position
            values={key:int(row[key]) for key in STREAM[4:]}
            assert min(values.values())>=0 and min(values[k] for k in ('us','reader_rss_kib','duck_rss_kib'))>0
            assert (e,k) not in trials[side,r]
            trials[side,r][e,k]=dict(seat=s,**values)
    return trials,spans,trace


def report(tag,trials,spans,reader,labels,*,protocol='connected',description=''):
    def total(row,e,field='us'):
        return sum(row[e,k][field] for k in labels)
    def scores(group):
        a,b=([total(row,e) for row in group] for e in (reader,'duck'))
        ratio=[d/z for d,z in zip(b,a,strict=True)]
        times=[sum(median(row[e,k]['us'] for row in group) for k in labels)/1000 for e in (reader,'duck')]
        geom=geometric_mean(median(r['duck',k]['us']/r[reader,k]['us'] for r in group) for k in labels)
        return (geom,*times,median(ratio),sum(z<=d/2 for z,d in zip(a,b,strict=True)))
    steady=[r for (s,n),r in trials.items() if n]
    print(f'# {reader} and DuckDB 2.0.1 with both processes kept open\n')
    if description:
        print(description+'\n')
    print(f'Each direction keeps one reader and one eight-thread DuckDB open together. Each warms up '
          f'once on the full {len(labels)} queries. Every call reopens its Parquet inputs. '
          'The connections retain their own memory. One list finishes before the other starts. '
          'The first seat follows A, B, B, A. Reversing the queries also exchanges the seats. '
          'Including the warmup-to-first transition, all four transitions between lists occur equally. '
          'The first answer for every case matches the archived reference and every subsequent answer '
          'matches that output. Sorting tied output and comparing bytes occur outside the timer.\n')
    print('This experiment is separate from the command-line reader. Both processes occupy guest '
          'memory throughout, including when idle. Each measured call includes request transfer, '
          'work and reading the complete reply. The warmup, opening and closing are excluded from '
          'steady-state scores. Positive gaps are milliseconds above half DuckDB time. '
          'Median pass uses paired per-list totals. Summed uses independent per-case medians.\n')
    print('| Scope | Lists | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | Reached 2× | Cut at median |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    first=next(iter(labels))
    for name,group in [('Both',steady),
                       *((s,[r for (t,n),r in trials.items() if t==s and n]) for s in 'ab'),
                       *((e+' first',[r for r in steady if r[e,first]['seat']==0]) for e in (reader,'duck'))]:
        geom,z,d,med,hit=scores(group)
        print(f'| {name} | {len(group)} | {geom:.3f}× | {d/z:.3f}× | {z:.2f} | {d:.2f} | '
              f'{z-d/2:+.2f} | {med:.3f}× | {hit}/{len(group)} | {max(0,1-med/2):.1%} |')
    print('\n## Per-query medians\n')
    print('| Query | Reader ms | DuckDB ms | Paired speedup | Gap ms | At 2× |')
    print('|---|---:|---:|---:|---:|---:|')
    for k,title in labels.items():
        z,d=[median(row[e,k]['us'] for row in steady)/1000 for e in (reader,'duck')]
        ratios=[row['duck',k]['us']/row[reader,k]['us'] for row in steady]
        print(f'| {title} | {z:.2f} | {d:.2f} | {median(ratios):.3f}× | {z-d/2:+.2f} | '
              f'{sum(x>=2 for x in ratios)}/{len(steady)} |')
    print('\n## Process lifetime and resources\n')
    print('Open measures shell launch and connection setup. A process can still be initializing '
          'after this returns. DuckDB reports its thread count before warmup. The reader needs no '
          'configuration. RSS is the highest observed after any steady-state reply by either process. '
          'CPU, system time and reads are medians of whole-list sums for the guest cgroup.\n')
    print('| Order | Engine | Open ms | Configure ms | Warmup ms | Close ms | Peak RSS MiB | CPU ms | Kernel ms | Read MiB |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for side in 'ab':
        rows=[r for (s,n),r in trials.items() if n and s==side]
        for e,rss in ((reader,'reader_rss_kib'),('duck','duck_rss_kib')):
            peak=max(values[rss] for row in rows for values in row.values())/1024
            cpu,kernel,reads=[median(total(r,e,k) for r in rows) for k in ('cpu_us','kernel_us','read_bytes')]
            span=spans[side]
            print(f"| {side} | {e} | {span['open',e]/1000:.2f} | {span.get(('config',e),0)/1000:.2f} | "
                  f"{total(trials[side,0],e)/1000:.2f} | {span['close',e]/1000:.2f} | {peak:.2f} | "
                  f"{cpu/1000:.2f} | {kernel/1000:.2f} | {reads/2**20:.2f} |")
    print(f'\n[Forward]({tag}-a.csv) · [Reverse]({tag}-b.csv) · [Protocol]({tag}-{protocol}.txt) · '
          f'[Verification]({tag}-evidence.sha256) · [Driver](../../vm/connected.sh)\n')


def main():
    assert __debug__
    p=ArgumentParser()
    p.add_argument('tag')
    p.add_argument('reader',choices=CODES)
    p.add_argument('panel',choices=('pilot','expanded','other'))
    p.add_argument('--rounds',type=int,default=12)
    p.add_argument('--audit',action='store_true')
    args=p.parse_args()
    tag,reader=args.tag,args.reader
    assert re.fullmatch('[a-zA-Z0-9-]+',tag) and args.rounds>0 and args.rounds%4==0
    if args.panel=='expanded':
        labels=EXPANDED
        _,oracle,sig=load(REFERENCE,'table',True)
        assert sig==(V47,DUCK,V47,TIMER)
        references=[REFERENCE,REFERENCE.with_suffix('.log')]
    else:
        labels=ALTERNATE if args.panel=='other' else {k:ALTERNATE[k] for k in PILOT}
        oracle=alternate_oracle(OTHER)
        references=[OTHER]
    rec=[*DRIVERS,*EXTRA,*references,*(BIN/key for key in ('duckdb','monotonic',reader))]
    def signed_drivers():
        if args.audit and tag in ('open-pilot48','open-other48'):
            # Original complete runs never called scan_setup() with Q37 or Q38.
            # Audit the two original scripts and every other unchanged input.
            assert all(key.startswith('check-') for key in labels)
            initial=TRACES/'connected-initial'
            return ''.join(hashes([f],initial) if f in (VM/'connected.py',VM/'connected.sh')
                           else hashes([f]) for f in rec)
        return hashes(rec)
    header=signed_drivers()
    def stamp(suffix,text):
        path=TRACES/(tag+suffix)
        if args.audit:
            assert path.read_text()==text,path
        else:
            with path.open('x') as f:
                f.write(text)
        return path
    config=f"{reader} {args.panel} {args.rounds} "+' '.join(labels)+'\n'
    evidence=[stamp('-drivers.sha256',header),stamp('-connected.txt',config)]
    trials={}
    phases={}
    traces=[]
    for side,keys in (('a',list(labels)),('b',list(labels)[::-1])):
        path=TRACES/f'{tag}-{side}.csv'
        if not args.audit:
            measure(path,reader,side,args.rounds,keys)
        assert signed_drivers()==header
        values,phases[side],trace=read(path,reader,side,args.rounds,keys,oracle)
        trials.update(values)
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),trace,*files(trace)])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        report(tag,trials,phases,reader,labels)
        summary(traces)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
