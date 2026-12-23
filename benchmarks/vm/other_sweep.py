"""Standalone checks on 14 other queries with two complete studies per reader."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import re
import subprocess
import sys

from goal_io import usage
from goal_report import load
from paired_lists import ALTERNATE, alternate_oracle
from solo_summary import FIELDS, by_seat, check_scores, print_result
from workload_sweep import VM, BIN, TRACES, V47, DUCK, TIMER, DRIVERS, files, hashes, summary


ORACLE=TRACES/'alternate47.log'
EXTRA=[VM/f for f in ('other_sweep.py','other_sweep.sh','alternate_cases.sh','paired_lists.py',
                       'solo_summary.py','control_distance.py','matched_effects.py')]
KEYS=list(ALTERNATE)
ROUNDS=8
READERS=('v47','direct-index-next')


def measure(path,reader,keys):
    cmd=[sys.executable,VM/'host_memory.py',path.with_name(path.stem+'-load.csv'),
         path.stem,VM/'guests.sh','apple','bash','/scripts/vm/other_sweep.sh',
         reader,str(ROUNDS),*keys]
    with path.open('x') as out, path.with_suffix('.log').open('x') as err:
        status=subprocess.run(cmd,stdout=out,stderr=err)
    lines=path.with_suffix('.log').read_text().splitlines(True)
    if status.returncode:
        print(''.join(lines[-8:]),file=sys.stderr)
        status.check_returncode()
    with path.with_name(path.stem+'-stats.csv').open('x') as out:
        out.writelines(line[6:] for line in lines if line.startswith('usage,'))


def read(path,reader,side,expected):
    keys=KEYS[::1 if side=='a' else -1]
    data,answers,sign=load(path,'table',True)
    digest=sha256((BIN/reader).read_bytes()).hexdigest()
    assert sign==(digest,DUCK,digest,TIMER) and (reader!='v47' or digest==V47)
    assert list(data)==keys and answers==expected
    assert all(len(s)==ROUNDS for s in data.values())
    with path.open() as f:
        full=list(csv.DictReader(f))
    assert [(int(r['round']),int(r['position']),r['engine'],r['case']) for r in full]==[
        (n,i,('table','duck')[(n+i)%2],k)
        for n in range(ROUNDS+1) for i in (0,1) for k in keys]
    resources=list(usage(path))
    assert len(resources)==len(keys)*ROUNDS*2
    previous=full[2*len(keys)-1]['engine']
    assert previous=='duck'
    records=[]
    for rnd in range(1,ROUNDS+1):
        parts={}
        for seat in (0,1):
            index=(2*(rnd-1)+seat)*len(keys)
            rows=resources[index:index+len(keys)]
            engine=rows[0]['engine']
            assert all(r['engine']==engine for r in rows)
            assert (engine==previous)==(seat==0)
            previous=engine
            parts[engine]={r['case']:tuple(int(r[k]) for k in FIELDS) for r in rows}
        assert set(parts)=={'table','duck'}
        timing={key:tuple(parts[e][key][0] for e in ('table','duck')) for key in KEYS}
        assert all([t/1000 for t in pair]==data[k][rnd-1][:2] for k,pair in timing.items())
        records.append(dict(side=side,first=next(iter(parts)),timing=timing,parts=parts))
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        snapshots=list(csv.DictReader(f))
    assert snapshots[0]['point']=='start' and snapshots[-1]['point']=='finish'
    return records,trace


def describe(tag,studies,traces):
    print('# Standalone runs on the other 14 queries\n')
    print('One ZeroLang executable and DuckDB 2.0.1 share each study. '
          'Each query opens a new reader. DuckDB stays open for one direction. '
          'The order of the four studies is installed, trial, trial, installed. '
          'Each study starts with forward queries and then reverses them. '
          'The two readers therefore have separate DuckDB observations. '
          'Use the [matched comparison](transfer48.md) when attributing changes to code.\n')
    print('Each direction includes a complete warmup, followed by eight measured passes '
          'with the first engine alternating. Input paths on the last eight ClickBench '
          'shards, eight guest CPUs, query definitions and output checks match the other '
          '14-query studies. Each query has the same weight in the geometric mean. '
          'Summed uses independent median times per query. A pass uses both actual totals '
          'in that round. A positive gap is time above half the DuckDB sum. The cut '
          'estimates how much faster a median pass needs to be with DuckDB fixed.\n')
    print('| Reader | Order | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Time cut |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    pooled=defaultdict(list)
    for section,(reader,rows) in enumerate(studies,1):
        print_result(reader,f'Study {section}',rows,KEYS)
        pooled[reader].extend(rows)
    for reader,rows in pooled.items():
        assert len(rows)==32
        for side,title in (('a','Forward'),('b','Reverse')):
            print_result(reader,title,[r for r in rows if r['side']==side],KEYS)
        print_result(reader,'Both',rows,KEYS)
    print('\n## Per-query gap to 2×\n')
    print('Summed query gaps add up to the overall gap for each reader before rounding. '
          'Every DuckDB time in this table belongs to the reader in that row.\n')
    print('| Query | Reader | Reader ms | DuckDB ms | Paired median | Gap ms | At 2× |')
    print('|---|---|---:|---:|---:|---:|---:|')
    for reader,rows in pooled.items():
        by_key={k:check_scores(rows,[k]) for k in KEYS}
        assert abs(sum(x['gap'] for x in by_key.values())-check_scores(rows,KEYS)['gap'])<1e-6
        for k,t in sorted(by_key.items(),key=lambda pair:-pair[1]['gap']):
            print(f"| {ALTERNATE[k]} | {reader} | {t['z']:.2f} | {t['d']:.2f} | "
                  f"{t['r']:.3f}× | {t['gap']:+.2f} | {t['hit']}/{t['n']} |")
    print('\n## Effect of the preceding list\n')
    print('Each line is a median of complete pass totals. The first seat follows a list '
          'on the same engine. The second follows its competitor. The Linux guest '
          'cgroup includes unrelated work in its CPU and read counters.\n')
    print('| Study reader | Engine | Previous | Lists | Time ms | CPU ms | Reads MiB | Major faults |')
    print('|---|---|---|---:|---:|---:|---:|---:|')
    for reader,rows in pooled.items():
        for e,prev,n,wall,cpu,io,major in by_seat(rows):
            print(f'| {reader} | {reader if e=="table" else "DuckDB"} | {prev} | {n} | '
                  f'{wall:.1f} | {cpu:.1f} | {io:.1f} | {major:.1f} |')
    print(f'\n[Drivers]({tag}-drivers.sha256) · [Evidence]({tag}-evidence.sha256)\n')
    summary(traces)


def collect(tag,audit=True):
    assert __debug__ and re.fullmatch('[a-zA-Z0-9-]+',tag)
    assert (VM/'other_sweep.sh').read_text()==(VM/'workload_sweep.sh').read_text().replace(
        'source /scripts/vm/scan_cases.sh','source /scripts/vm/scan_cases.sh\nsource /scripts/vm/alternate_cases.sh'
    ).replace('      scan_setup "$item"','      alternate_setup "$item"')
    expected=alternate_oracle(ORACLE)
    signature=[*DRIVERS,*EXTRA,ORACLE,*(BIN/e for e in ('duckdb','monotonic',*READERS))]
    header=hashes(signature)
    def stamp(suffix,text):
        path=TRACES/(tag+suffix)
        if audit:
            assert path.read_text()==text,path
        else:
            with path.open('x') as out:
                out.write(text)
        return path
    engine_order=READERS+READERS[::-1]
    evidence=[stamp('-drivers.sha256',header),
              stamp('-protocol.txt',' '.join([str(ROUNDS),*engine_order,*KEYS])+'\n')]
    studies=[]
    traces=[]
    for n,reader in enumerate(engine_order,1):
        rows=[]
        for side,order in (('a',KEYS),('b',KEYS[::-1])):
            path=TRACES/f'{tag}-{n}-{side}.csv'
            if not audit:
                measure(path,reader,order)
            assert hashes(signature)==header
            block,trace=read(path,reader,side,expected)
            rows.extend(block)
            traces.append(trace)
            evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),
                             trace,*files(trace)])
            if not audit:
                print(f'Checked {path.stem} {reader}',flush=True)
        studies.append((reader,rows))
    out=StringIO()
    with redirect_stdout(out):
        describe(tag,studies,traces)
    evidence.append(stamp('.md',out.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))
    return studies


if __name__=='__main__':
    parser=ArgumentParser()
    parser.add_argument('tag')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    result=collect(args.tag,args.audit)
    print(f'{sum(len(rows) for _,rows in result)} standalone passes verified on the other 14 queries')
