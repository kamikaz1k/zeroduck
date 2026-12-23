"""Pool release repeats at the raw measurement level. Keep each panel independent."""
from argparse import ArgumentParser
from collections import defaultdict
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
import re
from statistics import median

from goal_audit import read_panel, score
from goal_report import EXPANDED, SUITE, report
from workload_sweep import BIN, DUCK, TIMER, TRACES


def checked_file(path,digest):
    assert sha256(path.read_bytes()).hexdigest()==digest,path


def release_code(root, manifest, queries):
    """Verify entire archived files before comparing the code used by these panels."""
    records=[row.split() for row in manifest.splitlines()]
    assert [name for digest,name in records]==[
        'benchmarks/vm/scan_cases.sh','benchmarks/vm/scan_trials.sh',
        'benchmarks/vm/clock.sh','benchmarks/runtime_cases.sh']
    for digest,name in records:
        checked_file(root/name,digest)
    digest,name=records[0]
    # The third v47 campaign adds the equal-* and degree-* diagnostics in
    # the short-* case group. No release query can enter these arms.
    signatures={'4feabcd11bfcf6ee5fbfce9eeb807a117a69db698fc193bff684866f0f57e252',
                '9beeb7316824983bb1c28754aacab877cd8ef538762204d2a4564a7313053841'}
    if digest in signatures:
        assert set(queries)<=set(EXPANDED)
        assert all(not q.startswith(('short-','equal-','degree-')) for q in queries)
        cases=(root/name).read_bytes()
        start=cases.index(b'\n    short-*')
        finish=cases.index(b'\n    distinct-one|distinct-sparse|distinct-hot|distinct-wide)',start)
        digest=sha256(cases[:start]+cases[finish:]).hexdigest()
    return digest,records[1:]


def combine(reader,tags):
    assert len(tags)>=2 and len(set(tags))==len(tags) and tags[0]==reader
    assert all(re.fullmatch(reader+r'(-[a-z0-9-]+)?',tag) for tag in tags)
    binary=sha256((BIN/reader).read_bytes()).hexdigest()
    checked_file(BIN/'duckdb',DUCK)
    checked_file(BIN/'monotonic',TIMER)
    panels={}
    summary=StringIO()
    print(f'# {reader} on the local Apple guest across {len(tags)} campaigns\n',file=summary)
    print('Each campaign uses the same release queries, timing code, answers, reader, DuckDB and monotonic timer. '
          'Each input has one warmup per engine per direction, then an equal number '
          'of repetitions with alternating engines. Host load is the range of system-wide '
          'one-minute averages. All measured pairs count, including pressured periods. '
          'For the combined rows, first pool the raw pairs by query. Geometric uses each '
          'query’s median ratio, summed divides totals of independent medians, and gap is '
          'time above half the DuckDB sum. The two panels have separate measurements. '
          'These are repeated queries. No complete-pass rounds enter this report.\n',file=summary)
    print('| Panel | Campaign | Pairs per query | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | At 2× | Host load |',file=summary)
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|',file=summary)
    signature=None
    manifests=set()
    common={}
    for kind,label,suite,n in [('direct','Core 14',SUITE,10),('expanded','Expanded 18',EXPANDED,8)]:
        paths=[]
        all_loads=[]
        both=defaultdict(list)
        def entry(stem,display,data,loads):
            assert list(data)==list(suite)
            assert len({len(t) for t in data.values()})==1
            z,d=[sum(median(t[i] for t in times) for times in data.values()) for i in (0,1)]
            g,s,hits,_=score(data)
            assert abs(s-d/z)<1e-9
            print(f'| {label} | [{display}]({stem}.md) | {len(next(iter(data.values())))} | '
                  f'{g:.3f}× | {d/z:.3f}× | {z:,.2f} | {d:,.2f} | {z-d/2:+.2f} | '
                  f'{hits}/{len(data)} | {min(loads):.1f}–{max(loads):.1f} |',file=summary)
        for ix,tag in enumerate(tags,1):
            stem=f'{tag}-{kind}'
            drivers=(TRACES/(stem+'-drivers.sha256')).read_text()
            code=release_code(TRACES/(tag+'-drivers'),drivers,suite)
            assert signature is None or signature==code
            signature=code
            manifests.add(drivers)
            each=defaultdict(list)
            for side in 'ab':
                path=TRACES/f'{stem}-{side}.csv'
                keys,width,count,measurements,answers,sign=read_panel(path,reader,side=='b')
                assert width==2 and count==n and keys==tuple(suite)
                assert sign==(binary,DUCK,binary,TIMER)
                for k,times in measurements.items():
                    assert common.setdefault(k,answers[k])==answers[k]
                    each[k].extend(times)
                    both[k].extend(times)
                paths.append(path)
            with (TRACES/(stem+'-load.csv')).open() as source:
                snapshots=list(csv.DictReader(source))
            assert [r['order'] for r in snapshots if r['point']=='start']==['a','b']
            assert [r['order'] for r in snapshots if r['point']=='finish']==['a','b']
            loads=[float(r['load_1m']) for r in snapshots]
            all_loads.extend(loads)
            entry(stem,f'Run {ix}',each,loads)
        title=reader+'-pooled-'+kind
        entry(title,'All runs',both,all_loads)
        out=StringIO()
        with redirect_stdout(out):
            print(f'Pooled {len(tags)} complete {reader} campaigns for {label}. '
                  f'[All runs and host load]({reader}-pooled.md)\n')
            report(paths,reader,reader,direct=True,monotonic=True,expanded=kind=='expanded')
        panels[title+'.md']=out.getvalue()
    if len(manifests)>1:
        print('\nThe archived workload script changed between campaigns. '
              'The only differences add generated equality and group-size tests outside '
              'both panels. All archived files passed their own checksum checks. '
              'The comparison requires byte-for-byte agreement outside these unrelated '
              'branches. [First script](v47-drivers/benchmarks/vm/scan_cases.sh) · '
              '[Third script](v47-third-drivers/benchmarks/vm/scan_cases.sh)',file=summary)
    panels[reader+'-pooled.md']=summary.getvalue()
    return panels


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('reader')
    parser.add_argument('more',nargs='+')
    parser.add_argument('--audit',action='store_true')
    args=parser.parse_args()
    assert __debug__ and re.fullmatch('v[0-9]+',args.reader)
    panels=combine(args.reader,[args.reader,*args.more])
    for name,text in panels.items():
        path=TRACES/name
        if args.audit:
            assert path.read_text()==text,name
        else:
            with path.open('x') as f:
                f.write(text)
    print(panels[args.reader+'-pooled.md'])


if __name__=='__main__':
    main()
