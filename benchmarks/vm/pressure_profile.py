"""Diagnose whole-workload variation with extra guest counters outside the timer."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from io import StringIO
import re
from statistics import median
import subprocess
import sys

import workload_sweep as sweep
from workload_sweep import VM, TRACES, EXPANDED


def verify_driver():
    # Keep the two timed regions and rotation identical. Extra samples
    # may still affect pacing, so this is a separate benchmark series.
    lines=(VM/'pressure_sweep.sh').read_text().splitlines(True)
    additions=['source /scripts/vm/query_pressure.sh\n',
               '      pressure_sample before\n','      pressure_sample after\n']
    assert [line for line in lines if line in additions]==additions
    assert ''.join(line for line in lines if line not in additions)==(VM/'workload_sweep.sh').read_text()
    assert lines[lines.index(additions[1])+1].strip()=='sample'
    assert lines[lines.index(additions[2])-1].strip()=='sample'


def measure(dst,keys,reader,rounds):
    command=[sys.executable,VM/'host_memory.py',dst.with_name(dst.stem+'-load.csv'),
             dst.stem,VM/'guests.sh','apple','bash','/scripts/vm/pressure_sweep.sh',
             reader,str(rounds),*keys]
    with dst.open('x') as output,dst.with_suffix('.log').open('x') as log:
        result=subprocess.run(command,stdout=output,stderr=log)
    if result.returncode:
        print('\n'.join(dst.with_suffix('.log').read_text().splitlines()[-6:]),file=sys.stderr)
        result.check_returncode()
    for prefix,ending in [('usage,','-stats.csv'),('pressure,','-pressure.csv')]:
        with dst.with_name(dst.stem+ending).open('x') as f:
            for line in dst.with_suffix('.log').read_text().splitlines(True):
                if line.startswith(prefix):
                    f.write(line[len(prefix):])


def snapshots(dst):
    path=dst.with_name(dst.stem+'-pressure.csv')
    lines=path.read_text().splitlines()
    assert lines==[s[9:] for s in dst.with_suffix('.log').read_text().splitlines() if s.startswith('pressure,')]
    raw=list(csv.DictReader(lines))
    with dst.with_name(dst.stem+'-stats.csv').open() as f:
        calls=list(csv.DictReader(f))
    assert len(raw)==2*len(calls)
    for i,call in enumerate(calls):
        a,b=raw[i*2:i*2+2]
        assert [a['point'],b['point']]==['before','after']
        for row in a,b:
            assert all(row[key]==call[key] for key in ('case','round','position','engine'))
            assert None not in row and None not in row.values()
            assert all(row[k].isdigit() for k in ('pgfault','anon','file','user_usec','system_usec','duck_rss'))
        if call['round']=='0':
            continue
        def delta(k,divisor):
            if a[k]==b[k]=='':
                return None
            return (int(b[k])-int(a[k]))/divisor
        yield dict(key=call['case'],engine=call['engine'],name=dst.stem[-1].upper()+call['round'],
                   ms=int(call['us'])/1000,cpu=int(call['cpu_us'])/1000,
                   user=delta('user_usec',1000),kernel=delta('system_usec',1000),
                   anon=int(a['anon'])/1e6,cache=int(a['file'])/1e6,rss=int(a['duck_rss'])/1e6,
                   faults=delta('pgfault',1),major=int(call['major']),read=int(call['read_bytes'])/1e6,
                   scan=delta('pgscan',1),direct=delta('pgscan_direct',1),reclaimed=delta('pgsteal',1),
                   refault=delta('workingset_refault_file',1),mem=delta('memory_some',1000),
                   io=delta('io_some',1000),busy=delta('cpu_some',1000))


def diagnostic(paths,keys,rounds):
    print('\n## Guest pressure by call\n')
    print('Each pair shows the median across all calls followed by the value from the '
          'slowest wall-clock call for that engine and query. The two engines can have '
          'different slowest passes. A and B identify the query order. Numbers do not '
          'include warmups. A dash indicates a missing kernel counter. No calls '
          'are removed or adjusted.\n')
    print('CPU time adds all eight workers and other tasks in the guest cgroup. '
          'Timing and resource snapshots bracket the same call, with the extra '
          'samples just outside the clock. Block reads can hit the host cache. '
          'Faults, scans, pages reclaimed and refaults use Linux cgroup counters, '
          'which may update in batches. Pressure counts milliseconds when at least '
          'one task in the cgroup was waiting for the resource. These waits can '
          'overlap. Memory figures describe the instant just before the call. '
          'DuckDB stays open during ZeroLang execution.\n')
    rows=defaultdict(list)
    for path in paths:
        for r in snapshots(path):
            rows[r['engine'],r['key']].append(r)
    sections=[
        ('Time and reads',('ms','user','kernel','read','major','mem','io','busy'),
         'Wall ms | User ms | Kernel ms | Read MB | Major faults | Memory wait ms | I/O wait ms | CPU wait ms'),
        ('Memory',('rss','anon','cache','faults','scan','direct','reclaimed','refault'),
         'DuckDB RSS MB | Anon MB | File MB | Faults | Scanned | Direct scan | Reclaimed | File refaults')]
    for title,fields,head in sections:
        print(f'### {title}\n')
        print(f'| Query | Engine | Slowest | {head} |')
        print('|---|---|---|'+('---:|'*len(fields)))
        for key in keys:
            for engine in ('table','duck'):
                calls=rows[engine,key]
                assert len(calls)==2*rounds
                slow=max(calls,key=lambda r:r['ms'])
                cells=[]
                for field in fields:
                    vals=[c[field] for c in calls]
                    if None in vals:
                        assert all(x is None for x in vals)
                        cells.append('—')
                    else:
                        digits=1 if field in ('ms','kernel','user','read','io','mem','busy') else 0
                        cells.append(f'{median(vals):,.{digits}f} / {slow[field]:,.{digits}f}')
                who='ZeroLang' if engine=='table' else 'DuckDB'
                print(f'| {EXPANDED[key]} | {who} | {slow["name"]} | '+' | '.join(cells)+' |')
        print()
    print(' · '.join(f'[{p.stem} snapshots]({p.stem}-pressure.csv)' for p in paths))


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('tag')
    parser.add_argument('reader')
    parser.add_argument('--rounds',type=int,default=6)
    parser.add_argument('--pilot',action='store_true')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and args.rounds>=2 and args.rounds%2==0
    assert all(re.fullmatch('[a-zA-Z0-9-]+',s) for s in (args.tag,args.reader))
    verify_driver()
    keys=sweep.PILOT if args.pilot else list(EXPANDED)
    signature=[*sweep.DRIVERS,*(VM/p for p in ('pressure_profile.py','pressure_sweep.sh','query_pressure.sh')),
               *(sweep.BIN/p for p in (args.reader,'duckdb','monotonic')),
               sweep.REFERENCE,sweep.REFERENCE.with_suffix('.log')]
    original=sweep.hashes(signature)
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
    paths=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{args.tag}-{side}.csv'
        paths.append(path)
        if not args.audit:
            measure(path,order,args.reader,args.rounds)
        assert sweep.hashes(signature)==original
        data=sweep.check(path,order,args.reader,args.rounds)
        trials.append(data)
        evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),
                         path.with_name(path.stem+'-pressure.csv'),data[2],*sweep.files(data[2])])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        sweep.report(trials,keys,args.reader,args.rounds)
        diagnostic(paths,keys,args.rounds)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',sweep.hashes(evidence))


if __name__=='__main__':
    main()
