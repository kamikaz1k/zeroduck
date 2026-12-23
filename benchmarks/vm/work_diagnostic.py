"""Time fixed integer work beside both engines in a separate experiment."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import re
from statistics import correlation, median
import subprocess
import sys

import pressure_profile as pressure
import workload_sweep as sweep
from workload_sweep import VM, TRACES, EXPANDED, BIN

# Full queries only. Include an integer reduction, two string set workloads,
# a decode-heavy query, a grouped distinct and a composite ranking.
CASES=['users100','phrases100','top100','google100','report-Q9-100','report-Q15-100']
CHECK=['adgroups','phrases100']
FIXED='a10b28f5cc1c5d3bff90420b1679df773963acc5a6feab4e36ac6a8627e7dc0c'
AUX=['pressure_profile.py','pressure_sweep.sh','query_pressure.sh',
     'probe_sweep.sh','work_probe.sh','work_diagnostic.py']


def verify_driver():
    pressure.verify_driver()
    lines=(VM/'probe_sweep.sh').read_text().splitlines(True)
    extra=['source /scripts/vm/work_probe.sh\n','      fixed_sample before\n','      fixed_sample after\n']
    assert [line for line in lines if line in extra]==extra
    assert ''.join(line for line in lines if line not in extra)==(VM/'pressure_sweep.sh').read_text()
    assert lines[lines.index(extra[1])+1].strip()=='pressure_sample before'
    assert lines[lines.index(extra[2])-1].strip()=='pressure_sample after'
    assert sha256((BIN/'fixed-work').read_bytes()).hexdigest()==FIXED


def measure(path,keys,reader,rounds):
    cmd=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),
         path.stem,VM/'guests.sh','apple','bash','/scripts/vm/probe_sweep.sh',reader,str(rounds),*keys]
    with path.open('x') as out,path.with_suffix('.log').open('x') as err:
        run=subprocess.run(cmd,stdout=out,stderr=err)
    lines=path.with_suffix('.log').read_text().splitlines(True)
    if run.returncode:
        print(''.join(lines[-5:]),file=sys.stderr)
        run.check_returncode()
    for src,suffix in [('pressure','pressure'),('usage','stats'),('fixed','fixed')]:
        with path.with_name(path.stem+'-'+suffix+'.csv').open('x') as f:
            f.writelines(s[len(src)+1:] for s in lines if s.startswith(src+','))


def interval(r):
    def ns(name):
        part=int(r[name+'_ns'])
        assert 0<=part<1_000_000_000 and int(r[name+'_s'])>=0
        return 1_000_000_000*int(r[name+'_s'])+part
    assert int(r['sum'])==4194304*4194305//2
    start=ns('start')
    stop=ns('stop')
    cpu=ns('cpu_stop')-ns('cpu_start')
    assert cpu>0 and stop>start
    return start,stop,(stop-start)/1e6,cpu/1e6


def probes(path):
    log=path.with_suffix('.log').read_text().splitlines()
    assert [s.split()[0] for s in log if s.endswith('/fixed-work')]==[FIXED]
    fixed=path.with_name(path.stem+'-fixed.csv').read_text().splitlines()
    assert fixed==[s[6:] for s in log if s.startswith('fixed,')]
    records=list(csv.DictReader(fixed))
    with path.open() as f:
        calls=list(csv.DictReader(f))
    assert len(records)==16*len(calls)
    measures=iter(pressure.snapshots(path))
    last=0
    for i,call in enumerate(calls):
        series=[]
        for j,point in enumerate(['before','after']):
            start=16*i+8*j
            wave=records[start:start+8]
            assert [int(r['slot']) for r in wave]==list(range(1,9))
            assert all(r['point']==point and None not in r and None not in r.values() for r in wave)
            assert all(r[k]==call[k] for r in wave for k in ('case','round','position','engine'))
            timing=[interval(r) for r in wave]
            assert min(t[0] for t in timing)>=last
            last=max(t[1] for t in timing)
            series.append(timing)
        if call['round']=='0':
            continue
        row=next(measures)
        assert row['key']==call['case'] and row['engine']==call['engine']
        assert row['name']==path.stem[-1].upper()+call['round']
        for field,col in [('wall',2),('thread',3)]:
            for n,label in enumerate(('before','after')):
                row[label+'_'+field]=median(t[col] for t in series[n])
            row[field]=median(t[col] for wave in series for t in wave)
        yield row
    assert next(measures,None) is None


def rho(rows,x,y):
    left=[r[x] for r in rows]
    right=[r[y] for r in rows]
    if min(left)==max(left) or min(right)==max(right):
        return '—'
    return f"{correlation(left,right,method='ranked'):+.2f}"


def diagnosis(rows,keys,rounds):
    print('## Fixed work around each call\n')
    print('This diagnostic launches eight independent copies of a verified loop before '
          'and after each query, outside the timer and outside the resource snapshots. '
          'Each program adds the integers 1 through 4,194,304, verifies timing calls '
          'and writes a fixed-size record. The harness checks every sum and interval. '
          'The probes change pacing and CPU demand. These results stay separate from '
          'the two release panels. No query time is adjusted or removed.\n')
    print('Times in ms. For a call, the fixed-work result is the median of 16 readings. '
          'The two probe columns compare the fastest and slowest call on this query. '
          'Thread time is guest CPU charged to the probe. Wall time includes waits. '
          'Rank correlations compare probe thread time to query wall time and to all '
          'guest user CPU during the query. They describe association only. A brief '
          'measurement before or after a query can miss a stall inside it.\n')
    print('| Query | Engine | Fast → slow | Query wall | Probe thread | Probe wall | ρ wall | ρ user |')
    print('|---|---|---|---:|---:|---:|---:|---:|')
    for key in keys:
        for engine in ('table','duck'):
            group=[r for r in rows if r['engine']==engine and r['key']==key]
            assert len(group)==2*rounds
            fast,slow=[fn(group,key=lambda r:r['ms']) for fn in (min,max)]
            def show(k):
                return f"{fast[k]:.2f} / {slow[k]:.2f}"
            print(f"| {EXPANDED[key]} | {'ZeroLang' if engine=='table' else 'DuckDB'} | "
                  f"{fast['name']} → {slow['name']} | {show('ms')} | {show('thread')} | {show('wall')} | "
                  f"{rho(group,'thread','ms')} | {rho(group,'thread','user')} |")
    print('\n## Before and after\n')
    print('Rank correlations between each probe wave and the measured query time. '
          'The final column compares the two waves. Low agreement limits how much '
          'the short probes can explain about an individual call.\n')
    print('| Query | Engine | Before | After | Before vs after |')
    print('|---|---|---:|---:|---:|')
    for key in keys:
        for engine in ('table','duck'):
            group=[r for r in rows if r['engine']==engine and r['key']==key]
            print(f"| {EXPANDED[key]} | {'ZeroLang' if engine=='table' else 'DuckDB'} | "
                  f"{rho(group,'before_thread','ms')} | {rho(group,'after_thread','ms')} | "
                  f"{rho(group,'before_thread','after_thread')} |")


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('reader')
    parser.add_argument('--rounds',type=int,default=8)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and args.rounds>=2 and args.rounds%2==0
    assert all(re.fullmatch('[a-zA-Z0-9-]+',s) for s in (args.tag,args.reader))
    verify_driver()
    keys=CHECK if args.pilot else CASES
    dependencies=[*sweep.DRIVERS,*(VM/k for k in AUX),VM.parent/'fixed_work.hex',
                  *(BIN/k for k in ('fixed-work',args.reader,'duckdb','monotonic')),
                  sweep.REFERENCE,sweep.REFERENCE.with_suffix('.log')]
    originals=sweep.hashes(dependencies)
    def stamp(suffix,value):
        p=TRACES/(args.tag+suffix)
        if args.audit:
            assert p.read_text()==value,p
        else:
            with p.open('x') as out:
                out.write(value)
        return p
    evidence=[stamp('-drivers.sha256',originals),
              stamp('-config.txt',f"{args.reader} {args.rounds} {' '.join(keys)}\n")]
    trials=[]
    rows=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,order,args.reader,args.rounds)
        assert sweep.hashes(dependencies)==originals
        trial=sweep.check(path,order,args.reader,args.rounds)
        rows.extend(probes(path))
        trials.append(trial)
        evidence.extend([path,path.with_suffix('.log'),trial[2],*sweep.files(trial[2]),
                         *(path.with_name(path.stem+'-'+s+'.csv') for s in ('stats','fixed','pressure'))])
        print(f'Checked {path.stem}',flush=True)
    csvout=StringIO(newline='')
    writer=csv.DictWriter(csvout,fieldnames=list(rows[0]),lineterminator='\n')
    writer.writeheader()
    writer.writerows(rows)
    merged=stamp('-paired.csv',csvout.getvalue())
    capture=StringIO()
    with redirect_stdout(capture):
        sweep.report(trials,keys,args.reader,args.rounds)
        diagnosis(rows,keys,args.rounds)
        print(f'\n[Paired measurements]({merged.name}) · '
              f'[First order]({args.tag}-a-fixed.csv) · [Second order]({args.tag}-b-fixed.csv)')
    evidence.extend([merged,stamp('.md',capture.getvalue())])
    stamp('-evidence.sha256',sweep.hashes(evidence))


if __name__=='__main__':
    main()
