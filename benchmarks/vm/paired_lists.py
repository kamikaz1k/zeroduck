"""Measure a reader and v47 on the same complete passes against DuckDB."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
from io import StringIO
from hashlib import sha256
import csv
import re
from statistics import geometric_mean, median
import subprocess
import sys

from goal_io import usage
from goal_report import load, SUITE, EXPANDED, audit_crossover
from workload_sweep import VM, BIN, TRACES, REFERENCE, V47, DUCK, TIMER, DRIVERS, hashes, files, summary


PILOT=('taxi','regions','adgroups','original37','original38','report-Q11-100')
ALTERNATE={
    'check-os':'Users by OS', 'check-agent':'Users by agent',
    'check-language':'Users by language', 'check-source':'Users by campaign source',
    'check-visitors':'Top titles by users', 'check-country':'Country and OS',
    'check-minor':'Minor version and OS', 'check-pages':'Original URL and search engine',
    'check-original':'Distinct original URLs', 'check-titles':'Distinct titles',
    'check-campaign':'Distinct campaigns', 'check-ip':'Distinct client addresses',
    'check-referer':'Referer contains www.', 'check-prefix':'Original URL starts with https://',
}
LABELS={**EXPANDED,**ALTERNATE}
ORDERS={'a':'120 201 012 021 210 102'.split(), 'b':'021 210 102 120 201 012'.split()}


def alternate_oracle(path):
    rows=[line.split() for line in path.read_text().splitlines()]
    assert rows[:2]==[['reader','v47',V47],['duckdb',DUCK]]
    assert len(rows)==53 and rows[-1]==['issues','0']
    for i,(digest,name) in enumerate(rows[2:10],92):
        assert name.endswith(f'/hits/{i}.parquet') and re.fullmatch('[0-9a-f]{64}',digest)
    outputs={}
    for i,key in enumerate(ALTERNATE):
        entry,plus,caret=rows[10+3*i:13+3*i]
        assert entry[:2]==['oracle',key] and len(entry)==4
        assert re.fullmatch('[0-9a-f]{64}',entry[2]) and int(entry[3])>0
        assert plus==['ok',key,'v47','+'] and caret==['ok',key,'v47','^']
        outputs[key]=entry[2]
    return outputs


def measure(path,keys,reader,side,rounds):
    trace=path.with_name(path.stem+'-load.csv')
    cmd=[sys.executable,VM/'host_memory.py',trace,path.stem,VM/'guests.sh','apple',
         'bash','/scripts/vm/paired_lists.sh',reader,str(rounds),side,*keys]
    with path.open('x') as out,path.with_suffix('.log').open('x') as log:
        r=subprocess.run(cmd,stdout=out,stderr=log)
    if r.returncode:
        print(*path.with_suffix('.log').read_text().splitlines()[-5:],sep='\n',file=sys.stderr)
        r.check_returncode()
    with path.with_name(path.stem+'-stats.csv').open('x') as stats:
        for line in path.with_suffix('.log').read_text().splitlines(keepends=True):
            if line.startswith('usage,'):
                stats.write(line[6:])


def verify(path,keys,reader,side,rounds,oracle):
    data,answers,sig=load(path,reader)
    reader_sha=sha256((BIN/reader).read_bytes()).hexdigest()
    assert sig==(V47,DUCK,reader_sha,TIMER)
    if reader=='control-copy':
        assert reader_sha==V47
    assert answers=={k:oracle[k] for k in keys}
    assert list(data)==keys and all(len(row)==rounds for row in data.values())
    plan=ORDERS[side]
    audit_crossover(plan)
    names=('table','duck',reader)
    orders=['012']+plan*(rounds//6)
    def schedule():
        for n,order in enumerate(orders):
            for seat,index in enumerate(order):
                for k in keys:
                    yield (n,seat,names[int(index)],k)
    with path.open() as f:
        for r,position in zip(csv.DictReader(f),schedule(),strict=True):
            assert (int(r['round']),int(r['position']),r['engine'],r['case'])==position
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        marks=list(csv.DictReader(f))
    assert marks[0]['point']=='start' and marks[-1]['point']=='finish'
    stats={(int(r['round']),r['case'],r['engine']):r for r in usage(path)}
    assert len(stats)==len(keys)*rounds*3
    passes=[]
    for n,order in enumerate(orders[1:],1):
        resources={}
        for j,exe in enumerate(names):
            entries=[stats[n,k,exe] for k in keys]
            assert all(int(row['us'])/1000==data[k][n-1][j] for row,k in zip(entries,keys,strict=True))
            resources[j]=[sum(int(row[field]) for row in entries) for field in ('cpu_us','read_bytes','major')]
        passes.append(dict(direction=side.upper(),number=n,order=order,
                           times={k:data[k][n-1] for k in keys},resources=resources))
    return passes,trace


def times(trial,keys):
    return [sum(trial['times'][k][j] for k in keys) for j in (0,1,2)]


def aggregate(passes,keys,j):
    pairs=[times(p,keys) for p in passes]
    z=sum(median(p['times'][k][j] for p in passes) for k in keys)
    duck=sum(median(p['times'][k][1] for p in passes) for k in keys)
    geo=geometric_mean(median(p['times'][k][1]/p['times'][k][j] for p in passes) for k in keys)
    gaps=[row[j]-row[1]/2 for row in pairs]
    return [geo,z,duck,duck/z,z-duck/2,median(row[1]/row[j] for row in pairs),
            sum(t<=0 for t in gaps),median(gaps)]


def report(tag,reader,passes,keys):
    plen=len(passes)
    assert plen%12==0 and len(keys)>0
    print(f'# {reader}, v47 and DuckDB on matched sequences of {len(keys)} queries\n')
    print('Each engine finishes a full list before the next starts. Each six-list '
          'cycle has every ordering of the three engines once, and every preceding '
          'engine equally often across lists. A uses forward query order and B '
          'reverses it. The first complete list per engine in each direction '
          'warms the files and supplies reference answers. Subsequent calls are '
          'all included. The guest compares all answers with the saved warmup '
          'and the audit verifies the digests against the saved references.\n')
    if list(keys)==list(ALTERNATE):
        print('These 14 additional queries read original shards 92–99, with '
              '7,997,497 rows in total. The file contents overlap the full suite. '
              'These queries use different columns and combinations. Their results '
              'are separate from the original 14 and expanded 18. Both v47 schedules '
              'matched independent DuckDB answers before timing.\n')
    if reader=='channel-fresh':
        print('The session launches on the first query of each pass and shuts down '
              'on the last. Both costs and the request and response transfers are timed. '
              'The session releases its query mappings before each reply. '
              'The v47 control runs in a separate process for every query.\n')
    else:
        print('The two ZeroLang readers start from scratch on every query.\n')
    print('The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 '
          'keeps one running CLI with eight threads per direction. Timers include '
          'output and any CLI launch and teardown. Guest disk reads can hit the '
          'host cache. No time is adjusted for system load.\n')
    if reader=='control-copy':
        print('The two ZeroLang executables are byte-identical. Their differences '
              'measure variation under this particular schedule.\n')
    print('## Whole passes and per-query medians\n')
    print('Geometric gives equal weight to paired query speedups. Summed divides '
          'the sum of DuckDB medians by the sum of reader medians. A pass uses '
          'the measured total for each engine in that round. Gaps are milliseconds '
          'above half the DuckDB time. Negative gaps meet the target.\n')
    print('| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|')
    subsets=[('All',keys)]
    if list(keys)==list(EXPANDED):
        subsets.extend([('Core',list(SUITE)),('Added',[k for k in keys if k not in SUITE])])
    for label in ('A','B','Both'):
        part=[p for p in passes if label in ('Both',p['direction'])]
        for title,cases in subsets:
            for idx,r in [(0,'v47'),(2,reader)]:
                g,z,d,total,gap,typical,hits,actual=aggregate(part,cases,idx)
                print(f'| {label} | {title} | {r} | {g:.3f}× | {z:.1f} | {d:.1f} | '
                      f'{total:.3f}× | {gap:+.1f} | {typical:.3f}× | {hits}/{len(part)} | {actual:+.1f} |')
    print('\n## Paired change from v47\n')
    ratios=[]
    for p in passes:
        z,d,t=times(p,keys)
        ratios.append((z/t,z-t,d/t,d/z))
    wins=sum(x>1 for x,*_ in ratios)
    gained=sum(new>=2>prev for _,_,new,prev in ratios)
    lost=sum(prev>=2>new for _,_,new,prev in ratios)
    print(f'{reader} won {wins} of {plen} passes, with a median ratio of '
          f'{median(v[0] for v in ratios):.3f}× and a paired time saving of '
          f'{median(v[1] for v in ratios):+.1f} ms. {gained} passes crossed 2× '
          f'in the favorable direction and {lost} crossed in the other direction.\n')
    print('A and B show the median paired ratio over v47. Times are medians in milliseconds. '
          'The final column uses the individual engine medians. A negative value is '
          'a contribution toward the 2× objective.\n')
    print('| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for k in keys:
        vals=[p['times'][k] for p in passes]
        z,d,t=[median(v[i] for v in vals) for i in (0,1,2)]
        rel=[v[0]/v[2] for v in vals]
        a,b=median(rel[:plen//2]),median(rel[plen//2:])
        print(f'| {LABELS[k]} | {z:.2f} | {d:.2f} | {t:.2f} | {a:.3f}× | {b:.3f}× | '
              f'{median(rel):.3f}× | {median(v[1]/v[2] for v in vals):.3f}× | '
              f'{sum(r>1 for r in rel)}/{plen} | {t-d/2:+.2f} |')
    print('\n## Actual pass totals\n')
    print('Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. '
          'CPU seconds and disk reads list v47, DuckDB and the candidate in that '
          'fixed order regardless of seats. These counters cover all guest activity.\n')
    print('| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for p in passes:
        z,d,t=times(p,keys)
        cpu=' / '.join(f'{r[0]/1e6:.2f}' for r in p['resources'].values())
        reads=' / '.join(f'{r[1]/1048576:.1f}' for r in p['resources'].values())
        print(f"| {p['direction']}{p['number']} | {p['order']} | {z:.1f} | {d:.1f} | "
              f"{t:.1f} | {z/t:.3f}× | {d/t:.3f}× | {t-d/2:+.1f} | {cpu} | {reads} |")
    print(f'\n[Forward]({tag}-a.csv) · [Reverse]({tag}-b.csv)\n')


def main():
    ap=ArgumentParser(description=__doc__)
    ap.add_argument('tag')
    ap.add_argument('reader')
    ap.add_argument('--rounds',type=int,default=6,help='per direction, a multiple of six')
    choices=ap.add_mutually_exclusive_group()
    choices.add_argument('--pilot',action='store_true')
    choices.add_argument('--alternate',action='store_true')
    ap.add_argument('--audit',action='store_true')
    args=ap.parse_args()
    assert __debug__ and args.rounds>0 and args.rounds%6==0
    assert all(re.fullmatch('[A-Za-z0-9-]+',a) for a in (args.tag,args.reader))
    assert args.reader not in ('duck','table','duckdb','v47','monotonic')
    assert not args.reader.startswith('channel-') or args.reader=='channel-fresh'
    _,oracle,sig=load(REFERENCE,'table',True)
    assert sig==(V47,DUCK,V47,TIMER) and set(oracle)==set(EXPANDED)
    keys=list(PILOT if args.pilot else EXPANDED)
    signature=[*DRIVERS,VM/'paired_lists.sh',VM/'paired_lists.py',VM/'alternate_cases.sh',
               VM/'channel_client.sh',
               *(BIN/name for name in ('v47','duckdb','monotonic',args.reader)),
               REFERENCE,REFERENCE.with_suffix('.log')]
    if args.alternate:
        keys=list(ALTERNATE)
        reference=TRACES/'alternate47.log'
        oracle=alternate_oracle(reference)
        signature.extend([reference,VM/'alternate_check.sh'])
    original=hashes(signature)
    def stamp(suffix,value):
        path=TRACES/(args.tag+suffix)
        if args.audit:
            assert path.read_text()==value,path
        else:
            with path.open('x') as f:
                f.write(value)
        return path
    evidence=[stamp('-drivers.sha256',original),stamp('-config.txt',f'{args.reader} {args.rounds} {" ".join(keys)}\n')]
    traces=[]
    passes=[]
    for side,order in [('a',keys),('b',keys[::-1])]:
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,order,args.reader,side,args.rounds)
        assert hashes(signature)==original
        part,trace=verify(path,order,args.reader,side,args.rounds,oracle)
        passes.extend(part)
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),
                         trace,*files(trace)])
        print(f'Checked {path.stem}',flush=True)
    capture=StringIO()
    with redirect_stdout(capture):
        report(args.tag,args.reader,passes,keys)
        summary(traces)
    evidence.append(stamp('.md',capture.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
