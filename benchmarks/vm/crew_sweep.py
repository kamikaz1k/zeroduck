"""Order-balanced width diagnostics. Count all timings for the two fixed panels."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from contextlib import redirect_stdout
from hashlib import sha256
from io import StringIO
import csv
import re
from statistics import median, geometric_mean
import subprocess
import sys

from goal_report import load,EXPANDED
from paired_lists import ALTERNATE,alternate_oracle
from workload_sweep import VM,BIN,TRACES,V47,DUCK,TIMER,REFERENCE,DRIVERS,files,hashes,summary

READERS=('crew-four','crew-six','direct-index-next')
DUCKS=('duck4','duck6','duck8')
ENGINES=tuple(e for pair in zip(READERS,DUCKS) for e in pair)
PANELS={'Main 18':list(EXPANDED),'Other 14':list(ALTERNATE)}
PILOT=['taxi','adgroups','report-Q11-100','original38','check-pages','check-original','check-minor']
COLS=('us','cpu','kernel','blocked','read','major','faults')
STEPS=(0,1,5,2,4,3)


def seats(side,rounds):
    assert side in 'ab' and len(side)==1 and rounds>=6 and rounds%6==0
    order=[]
    for r in range(rounds+1):
        start=r-1 if side=='a' else rounds-r
        step=STEPS if side=='a' else STEPS[::-1]
        order.append(tuple(ENGINES[(start+j)%6] for j in step))
    assert all(set(row)==set(ENGINES) for row in order)
    for col in zip(*order[1:]):
        assert set(col)==set(ENGINES) and set(Counter(col).values())=={rounds//6}
    transitions=Counter((a,b) for row in order[1:] for a,b in zip(row,row[1:]))
    assert len(transitions)==30 and set(transitions.values())=={rounds//6}
    return order


def start(path,side,rounds,keys):
    cmd=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),
         path.stem,VM/'guests.sh','apple','bash','/scripts/vm/crew_sweep.sh',
         side,str(rounds),*keys]
    with path.open('x') as out,path.with_suffix('.log').open('x') as err:
        result=subprocess.run(cmd,stdout=out,stderr=err)
    if result.returncode:
        print(path.with_suffix('.log').read_text()[-425:],file=sys.stderr)
        result.check_returncode()


def read(path,side,rounds,keys,oracle):
    log=path.with_suffix('.log').read_text()
    for name,digest in [('duckdb',DUCK),*((e,sha256((BIN/e).read_bytes()).hexdigest()) for e in READERS)]:
        assert re.search(r'^'+digest+r' +\S*/'+name+r'$',log,re.M)
    assert f'CLOCK_MONOTONIC {TIMER}' in log
    outputs=re.findall(r'^oracle (\S+) ([a-f0-9]{64}) +-$',log,re.M)
    assert outputs==[(k,oracle[k]) for k in keys],outputs
    with path.open() as f:
        rows=list(csv.DictReader(f))
    assert len(rows)==len(keys)*(rounds+1)*6
    rows=iter(rows)
    requests=[]
    result=defaultdict(list)
    for key in keys:
        for r,order in enumerate(seats(side,rounds)):
            row={}
            for i,engine in enumerate(order):
                item=next(rows)
                assert (item['case'],int(item['round']),int(item['position']),item['engine'])==(key,r,i,engine)
                if engine in DUCKS:
                    requests.append(f'threads {key} {r} {i} {engine[-1]}')
                nums=tuple(int(item[k]) for k in COLS)
                assert nums[0]>0 and min(nums)>=0, item
                row[engine]=nums
            if r:
                result[key].append(row)
    assert [s for s in log.splitlines() if s.startswith('threads ')]==requests
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        snapshots=list(csv.DictReader(f))
    assert snapshots[0]['point']=='start' and snapshots[-1]['point']=='finish'
    assert all(s['order']==path.stem for s in snapshots)
    return result,trace


def combine(parts,keys):
    return {k:sum((part[k] for part in parts),[]) for k in keys}


def relative(rows,a,b):
    # Always use paired elapsed times for a per-query speedup.
    return median(r[b][0]/r[a][0] for r in rows)


def total(data,keys,exe,index=0):
    return sum(median(row[exe][index] for row in data[k]) for k in keys)


def panel(title,data,keys):
    print(f'### {title}\n')
    print('| Workers | ZeroLang ms | DuckDB ms | Matched geometric | Matched summed | vs DuckDB 8 summed | vs ZeroLang 8 summed | Queries beating 8 in both orders |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for z,d in zip(READERS,DUCKS,strict=True):
        elapsed=total(data,keys,z)
        duck=total(data,keys,d)
        ref=total(data,keys,DUCKS[-1])
        eight=total(data,keys,READERS[-1])
        geo=geometric_mean(relative(data[k],z,d) for k in keys)
        wins=0
        for k in keys:
            n=len(data[k])//2
            wins+=all(relative(part,z,READERS[-1])>1 for part in (data[k][:n],data[k][n:]))
        cell=f'{wins}/{len(keys)}' if z!=READERS[-1] else 'Control'
        print(f'| {d[-1]} | {elapsed/1000:,.2f} | {duck/1000:,.2f} | {geo:.3f}× | '
              f'{duck/elapsed:.3f}× | {ref/elapsed:.3f}× | {eight/elapsed:.3f}× | {cell} |')
    print('\n| Query | ZeroLang 4 ms | 6 ms | 8 ms | 4 vs 8 by order | 6 vs 8 by order | DuckDB 4 ms | 6 ms | 8 ms |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for key in keys:
        rows=data[key]
        n=len(rows)//2
        def times(engines):
            return ' | '.join(f'{total(data,[key],e)/1000:,.2f}' for e in engines)
        def versus(e):
            return ' / '.join(f'{relative(a,e,READERS[-1]):.3f}×' for a in (rows[:n],rows[n:]))
        print(f'| {key} | {times(READERS)} | {versus(READERS[0])} | {versus(READERS[1])} | {times(DUCKS)} |')
    print('\n| Engine | Median CPU sum ms | Kernel ms | Throttled ms | Read MiB | Major faults | Page faults |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for e in ENGINES:
        values=[total(data,keys,e,j)/unit for j,unit in enumerate([1000,1000,1000,2**20,1,1],1)]
        print('| '+e+' | '+' | '.join(f'{v:,.1f}' for v in values)+' |')
    print()


def campaign(tag,pilot=False,audit=False):
    assert re.fullmatch('[a-zA-Z][a-zA-Z0-9-]*',tag)
    panels={'Pilot':PILOT} if pilot else PANELS
    rounds=6 if pilot else 12
    keys=sum(panels.values(),[])
    assert len(keys)==len(set(keys))
    assert seats('a',rounds)[1:]==[r[::-1] for r in seats('b',rounds)[:0:-1]]
    _,oracle,sign=load(REFERENCE,'table',True)
    assert sign==(V47,DUCK,V47,TIMER)
    oracle.update(alternate_oracle(TRACES/'alternate47.log'))
    extra=['alternate_cases.sh','paired_lists.py','crew_sweep.py','crew_sweep.sh','crew_check.sh']
    support=[*DRIVERS,*(VM/f for f in extra),REFERENCE,REFERENCE.with_suffix('.log'),
             TRACES/'alternate47.log',*(BIN/e for e in (*READERS,'monotonic','duckdb'))]
    header=hashes(support)
    def stamp(suffix,txt):
        path=TRACES/(tag+suffix)
        if audit:
            assert path.read_text()==txt,path
        else:
            with path.open('x') as out:
                out.write(txt)
        return path
    evidence=[stamp('-drivers.sha256',header),
              stamp('-protocol.txt',' '.join([str(rounds),*ENGINES,*keys])+'\n')]
    parts=[]
    traces=[]
    for side,cases in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{tag}-{side}.csv'
        if not audit:
            start(path,side,rounds,cases)
        assert hashes(support)==header
        data,trace=read(path,side,rounds,cases,oracle)
        evidence.extend([path,path.with_suffix('.log'),trace,*files(trace)])
        parts.append(data)
        traces.append(trace)
        if not audit:
            print(f'Checked {path.stem}, {len(cases)} queries, {rounds} rounds',flush=True)
    pooled=combine(parts,keys)
    out=StringIO()
    with redirect_stdout(out):
        print('# Scaling from four to eight workers\n')
        print('All engines have access to the same eight virtual CPUs on local files. '
              'The trial readers differ only at the worker limit and the threshold for sharing row groups. '
              'ZeroLang starts afresh each time. One DuckDB 2.0.1 process per direction sets and reports '
              'the requested thread limit before each timed query. This is a worker diagnostic. '
              'Official panels keep DuckDB at eight threads throughout.\n')
        print(f'One warmup and {rounds} measured rounds per direction. Each of the six configurations '
              'visits every position equally often. Every predecessor other than itself occurs equally '
              'often within rounds. Query order, round order and seat order reverse. Every answer is '
              'compared with the archived reference. Geometric means give each query equal weight. '
              'Summed ratios use separate medians. These are repeated queries, so there is no whole-pass score. '
              'A ratio above one favors the first named engine. Guest resource totals sum per-query medians '
              'and may include background activity.\n')
        print(f'[Forward calls]({tag}-a.csv) · [Reverse calls]({tag}-b.csv) · '
              f'[Checksums]({tag}-evidence.sha256) · [Protocol]({tag}-protocol.txt)\n')
        for title,subset in panels.items():
            panel(title,pooled,subset)
        summary(traces)
    evidence.append(stamp('.md',out.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))
    return pooled


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--audit',action='store_true')
    campaign(**vars(parser.parse_args()))
