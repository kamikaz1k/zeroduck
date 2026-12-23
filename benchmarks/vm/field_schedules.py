"""Isolate file order and worker scheduling on the second set of queries."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import re
from statistics import median
import subprocess
import sys

from alternate_trials import check_script
from goal_io import usage
from goal_report import load
from paired_lists import ALTERNATE, TRACES, alternate_oracle, files, summary, DUCK, TIMER, V47
from trial_orders import BIN, VM, DRIVERS, hashes
from worker_phases import observe

EXTRA=[VM/name for name in ('field_schedules.py','field_schedules.sh','worker_phases.sh',
       'worker_phases.py','alternate_trials.sh','alternate_cases.sh','alternate_trials.py',
       'paired_lists.py')]
EXTRA += [BIN/k for k in ('worker-phases','v47','duckdb','monotonic')]
REFERENCE=TRACES/'alternate47.log'
BLOCKS=[('a',1,0),('b',-1,1),('c',1,1),('d',-1,0)]


def verify_script():
    check_script()
    original=(VM/'alternate_trials.sh').read_text()
    changed=(VM/'field_schedules.sh').read_text()
    assert changed.count('  alternate_setup "$item"')==1
    first=changed.index('  [[ ${SCHEDULES:-0} == 1')
    last=changed.index('  if [[ ${SCHEDULES:-0} == 1',first)
    changed=changed[:first]+changed[last:]
    changed=changed.replace('#[cd]?','#')
    assert changed.count('    echo "field_order ')==1
    assert ''.join(line for line in changed.splitlines(keepends=True)
                   if not line.startswith('    echo "field_order '))==original


def execute(path,keys,reverse,n,schedule):
    phase=schedule is not None
    cmd=[VM/'guests.sh','apple','env','CASES='+' '.join(keys),f'ROUNDS={n}']
    if phase:
        cmd.extend(['SCHEDULE='+schedule,f'FILE_REVERSE={reverse}','bash','/scripts/vm/worker_phases.sh'])
    else:
        trace=path.with_name(path.stem+'-load.csv')
        cmd=[sys.executable,VM/'host_memory.py',trace,path.stem,*cmd,
             'BASELINE=v47','SCHEDULES=1','CROSSOVER=1','RESOURCES=1',
             f'REVERSE_FILES={reverse}','bash','-ec','source /scripts/vm/field_schedules.sh',
             'goal','apple']
    log=path.with_suffix('.err' if phase else '.log')
    with path.open('x') as out,log.open('x') as err:
        result=subprocess.run(cmd,stdout=out,stderr=err)
    if result.returncode:
        print(*log.read_text().splitlines()[-6:],sep='\n',file=sys.stderr)
        result.check_returncode()
    if not phase:
        with path.with_name(path.stem+'-stats.csv').open('x') as f:
            for line in log.read_text().splitlines(True):
                if line.startswith('usage,'):
                    f.write(line[6:])


def ends(reverse):
    return [f'/store/parquet/hits/{n}.parquet' for n in (92,99)[::1-2*reverse]]


def phases(path,keys,reverse,n,schedule,oracle):
    lines=[line.split() for line in path.with_suffix('.err').read_text().splitlines()]
    for reader in ('v47','worker-phases','duckdb'):
        digest=sha256((BIN/reader).read_bytes()).hexdigest()
        assert sum(row[0]==digest for row in lines if row)==1
    assert [r for r in lines if r and r[0]=='schedule']==[
        ['schedule',k,schedule,*ends(reverse)] for k in keys]
    assert [r for r in lines if r and r[0] in keys]==[[k,oracle[k],'-'] for k in keys]
    values=defaultdict(lambda:defaultdict(list))
    with path.open() as f:
        for r in csv.DictReader(f):
            key=r.pop('case')
            run=int(r.pop('round'))
            values[key][run].append({k:int(v) for k,v in r.items()})
    assert list(values)==keys
    result={}
    for key,runs in values.items():
        assert list(runs)==list(range(n+1))
        observations=[]
        for run,records in runs.items():
            v=observe(records)
            assert v[0]==8 and v[2]>0 and v[4]<=v[2]
            if run:
                observations.append((v[2],v[4],v[4]/v[2],sum(r['opens'] for r in records)))
        result[key]=observations
    return result


def timed(path,keys,reverse,n,oracle):
    log=[line.split() for line in path.with_suffix('.log').read_text().splitlines()]
    ledger=[r for r in log if r and r[0]=='field_order']
    assert [r[1] for r in ledger]==keys
    assert [r for r in log if r[:1]==['rowgroups']]==[['rowgroups','table']]
    assert [r for r in log if r[:1]==['CROSSOVER']]==[
        'CROSSOVER 120 201 012 021 210 102'.split()]
    for _,key,a,b,*paths in ledger:
        assert a.startswith('+') and b=='^'+a[1:] and paths==ends(reverse)
    series,results,sums=load(path,'rowgroups')
    assert sums==(V47,DUCK,V47,TIMER) and results==oracle
    assert list(series)==keys and all(len(r)==n for r in series.values())
    cpu=defaultdict(dict)
    for row in usage(path):
        key=(row['case'],int(row['round']))
        assert row['engine'] not in cpu[key]
        cpu[key][row['engine']]=int(row['cpu_us'])
    assert len(cpu)==len(keys)*n and all(set(r)=={'table','rowgroups','duck'} for r in cpu.values())
    return {k:[(*vals,cpu[k,i]['table'],cpu[k,i]['rowgroups']) for i,vals in enumerate(series[k],1)]
            for k in keys}


def report(results,workers,traces,n,tag):
    print('# Worker scheduling on the last eight shards\n')
    print('Each direction of file order runs with each direction of query order. '
          'Both schedules use the identical installed reader, with the same eight '
          'worker limit. The default assigns files first and permits stealing '
          'remaining row groups. The other uses a shared row-group cursor. '
          'All answers are checked against DuckDB and the archived results.\n')
    print(f'The main table uses {4*n} timed calls per schedule per query. The timer '
          'includes startup and output. Each six-round block balances position '
          'and previous engine. Larger ratios favor row groups over files. CPU '
          'compares guest time, including other work in the guest.\n')
    print('| Query | Files ms | Groups ms | DuckDB ms | Files / groups | Files ascending | '
          'Files descending | CPU ratio | Wins | DuckDB / groups |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    totals=[0.,0.,0.]
    for key,label in ALTERNATE.items():
        direct=sum((r[key] for r,reverse in results if not reverse),[])
        rev=sum((r[key] for r,reverse in results if reverse),[])
        combined=direct+rev
        assert len(rev)==len(direct)==2*n
        f,d,g=map(median,list(zip(*combined))[:3])
        totals=[s+t for s,t in zip(totals,(f,d,g))]
        ratios=[median(r[0]/r[2] for r in rows) for rows in (combined,direct,rev)]
        cpu=[r[3]/r[4] for r in combined if r[4] and r[3]]
        cost='—' if len(cpu)!=len(combined) else f'{median(cpu):.3f}×'
        wins=sum(r[0]>r[2] for r in combined)
        print(f'| {label} | {f:.2f} | {g:.2f} | {d:.2f} | '+
              ' | '.join(f'{ratio:.3f}×' for ratio in ratios)+
              f' | {cost} | {wins}/{4*n} | {median(r[1]/r[2] for r in combined):.3f}× |')
    f,d,g=totals
    print(f'\nSumming independent query medians, files took {f:.2f} ms, groups {g:.2f} ms '
          f'and DuckDB {d:.2f} ms. This gives {d/f:.3f}× for files and {d/g:.3f}× for groups.\n')
    print('## Untimed worker diagnostics\n')
    print('Median of twelve separate calls for each query and schedule across '
          'both file orders and both query orders. Wait means '
          'the average gap between a producer finishing and the last producer '
          'finishing. Scan runs from launch through that last finish. The percentage '
          'is the median of the within-call ratios. It includes scheduling effects. '
          'Opens counts all workers and can include a file being reopened. '
          'Reduction, ranking, output and teardown are outside these intervals.\n')
    print('| Query | Files scan ms | Wait ms | Share | Opens | Groups scan ms | Wait ms | Share | Opens |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    for key,label in ALTERNATE.items():
        cells=[label]
        for kind in (0,1):
            values=sum((r[key] for r,k in workers if k==kind),[])
            assert len(values)==12
            scan,wait,fraction,opens=map(median,zip(*values))
            cells+=[f'{scan:.2f}',f'{wait:.2f}',f'{fraction:.1%}',f'{opens:g}']
        print('| '+' | '.join(cells)+' |')
    print(f'\n[Drivers]({tag}-drivers.sha256) · [All raw data checksums]({tag}-evidence.sha256)\n')
    summary(traces)


def run(tag,n,audit):
    assert __debug__ and re.fullmatch('[a-zA-Z0-9-]+',tag) and n>=6 and n%6==0
    verify_script()
    oracle=alternate_oracle(REFERENCE)
    def save(suffix,text):
        file=TRACES/(tag+suffix)
        if audit:
            assert file.read_text()==text,file
        else:
            with file.open('x') as out:
                out.write(text)
    drivers=hashes([*DRIVERS,*EXTRA,REFERENCE])
    save('-drivers.sha256',drivers)
    results=[]
    workers=[]
    evidence=[]
    traces=[]
    for kind in (0,1,None):
        phase=kind is not None
        for side,direction,reverse in BLOCKS:
            keys=list(ALTERNATE)[::direction]
            key=tag+(f'-workers{kind}-' if phase else '-')+side
            path=TRACES/(key+'.csv')
            schedule=('+','^')[kind] if phase else None
            if not audit:
                execute(path,keys,reverse,3 if phase else n,schedule)
            evidence.append(path)
            if phase:
                workers.append((phases(path,keys,reverse,3,schedule,oracle),kind))
                evidence.append(path.with_suffix('.err'))
            else:
                results.append((timed(path,keys,reverse,n,oracle),reverse))
                trace=TRACES/(key+'-load.csv')
                traces.append(trace)
                evidence.extend([path.with_suffix('.log'),TRACES/(key+'-stats.csv'),trace,*files(trace)])
            print(f'Checked {key}',flush=True)
    assert hashes([*DRIVERS,*EXTRA,REFERENCE])==drivers
    save('-evidence.sha256',hashes(evidence))
    output=StringIO()
    with redirect_stdout(output):
        report(results,workers,traces,n,tag)
    save('.md',output.getvalue())


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('--rounds',type=int,default=6)
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    run(args.tag,args.rounds,args.audit)
