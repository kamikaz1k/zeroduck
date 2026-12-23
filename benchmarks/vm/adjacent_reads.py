"""Price an immediate repeat inside a run of different analytical queries."""
from argparse import ArgumentParser
from contextlib import redirect_stdout
import csv
from hashlib import sha256
from io import StringIO
from pathlib import Path
import re
from statistics import median

from paired_lists import (BIN, DRIVERS, DUCK, EXPANDED, ORDERS, REFERENCE, TIMER,
                          TRACES, V47, VM, aggregate, audit_crossover, files, hashes,
                          load, measure, summary, times, usage)


def expected_order(keys, reader, plan, rounds):
    names=('table','duck',reader)
    audit_crossover(plan)
    assert rounds>0 and rounds%6==0
    for n,order in enumerate(['012']+plan*(rounds//6)):
        for seat,e in enumerate(order):
            for key in keys:
                for attempt in range(2):
                    yield n,seat,names[int(e)],key,attempt


def verify(path, keys, reader, side, rounds, oracle):
    plan=ORDERS[side]
    log=path.with_suffix('.log').read_text().splitlines()
    names=('table','duckdb',reader)
    digests=(V47,DUCK,sha256((BIN/reader).read_bytes()).hexdigest())
    if reader=='control-copy':
        assert digests[-1]==V47
    for line,engine,digest in zip(log[:3],names,digests,strict=True):
        sig,exe=line.split()
        assert sig==digest and Path(exe).name==engine
    assert log[3:5]==['CROSSOVER '+' '.join(plan),'CLOCK_MONOTONIC '+TIMER]
    assert [line for line in log[5:] if not line.startswith('usage,')]==[
        f'{k} {oracle[k]}  -' for k in keys for _ in range(2)]
    guest=iter(usage(path))
    output=[]
    with path.open() as f:
        for (n,seat,engine,key,attempt),row in zip(expected_order(keys,reader,plan,rounds),
                                                   csv.DictReader(f),strict=True):
            assert (int(row['round']),int(row['position']),row['engine'],row['case']) == (
                n,seat,engine,key)
            assert int(row['us'])>0
            if not n:
                continue
            if len(output)<n:
                output.append({})
            record=next(guest)
            assert all(record[field]==val for field,val in row.items())
            entry=(engine,key,attempt)
            assert entry not in output[-1]
            output[-1][entry]=tuple(int(record[k]) for k in ('us','cpu_us','read_bytes','major'))
    assert next(guest,None) is None and len(output)==rounds
    assert all(len(p)==len(keys)*6 for p in output)
    trace=path.with_name(path.stem+'-load.csv')
    with trace.open() as f:
        marks=list(csv.DictReader(f))
    assert marks[0]['point']=='start' and marks[-1]['point']=='finish'
    assert all(row['order']==path.stem for row in marks)
    return output,trace


def grouped(calls, reader, attempts):
    return [dict(times={key:[sum(p[e,key,j][0] for j in attempts)/1000
                             for e in ('table','duck',reader)] for key in EXPANDED}) for p in calls]


def report(tag, reader, calls):
    n=len(calls)
    keys=list(EXPANDED)
    print(f'# Switching queries and repeating them immediately · {reader}\n')
    print('Each engine runs all 18 analytical queries twice in a row per query, before '
          'changing engines. A and B reverse the order of the pairs. All six engine '
          'orders occur equally often after one warmup list per direction. ZeroLang '
          'launches a new command per call. DuckDB remains active for one direction. '
          'All 36 calls count toward the actual pass. First and Repeat below are '
          'subtotals of measured calls within that pass.\n')
    print('A repeated query may benefit from several effects, including cached input, '
          'CPU scheduling, allocator reuse and warm state in DuckDB. The comparison '
          'does not isolate any single effect. Raw outputs are checked against the '
          'same 18 reference results on each invocation. The diagnostic is separate '
          'from both the single-query trial and the original full passes.\n')
    print('| Order | Calls | Reader | Geometric | Reader ms | DuckDB ms | Summed | Gap ms | Median ratio | At 2× |')
    print('|---|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for side,part in (('A',calls[:n//2]),('B',calls[n//2:]),('Both',calls)):
        for label,attempts in (('First',[0]),('Repeat',[1]),('All 36',[0,1])):
            groups=grouped(part,reader,attempts)
            for idx,name in ((0,'v47'),(2,reader)):
                g,z,d,s,gap,typical,hits,_=aggregate(groups,keys,idx)
                print(f'| {side} | {label} | {name} | {g:.3f}× | {z:.2f} | {d:.2f} | '
                      f'{s:.3f}× | {gap:+.2f} | {typical:.3f}× | {hits}/{len(part)} |')
    print('\nGeometric averages the median paired speedups per query. The All 36 row '
          'combines both calls to each query before taking any medians. Gap is the '
          'sum of the reader medians less half the sum of the DuckDB medians, in ms. '
          'Median ratio and hits use each measured pass or subtotal.\n')
    for engine in ('table',reader,'duck'):
        label={'table':'v47','duck':'DuckDB'}.get(engine,engine)
        print(f'## {label} differences by query\n')
        print('Times in ms, read volumes in MiB. First and Repeat are separate medians. '
              'Saved and the ratio are medians of within-pair differences and ratios. '
              'Reads and CPU include any concurrent guest activity.\n')
        print('| Query | First | Repeat | Saved | A | B | Ratio | Repeat faster | Reads first | Reads repeat | MiB first | MiB repeat | CPU first | CPU repeat |')
        print('|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
        for key in keys:
            series=[[p[engine,key,j] for p in calls] for j in range(2)]
            def med(index,field,scale):
                return median(v[field] for v in series[index])/scale
            first,again=series
            success=[a[0]/b[0] for a,b in zip(first,again,strict=True)]
            change=median(a[0]-b[0] for a,b in zip(first,again,strict=True))/1000
            hits=[sum(x[2]>0 for x in times) for times in series]
            print(f'| {EXPANDED[key]} | {med(0,0,1000):.2f} | {med(1,0,1000):.2f} | '
                  f'{change:+.2f} | {median(success[:n//2]):.3f}× | {median(success[n//2:]):.3f}× | '
                  f'{median(success):.3f}× | {sum(v>1 for v in success)}/{n} | {hits[0]}/{n} | '
                  f'{hits[1]}/{n} | {med(0,2,1048576):.2f} | {med(1,2,1048576):.2f} | '
                  f'{med(0,1,1000):.2f} | {med(1,1,1000):.2f} |')
        print()
    print('## Actual totals in milliseconds\n')
    print('| Pass | v47 | DuckDB | Trial | Trial vs v47 | Trial vs DuckDB |')
    print('|---|---:|---:|---:|---:|---:|')
    for i,g in enumerate(grouped(calls,reader,[0,1])):
        z,d,t=times(g,keys)
        row=('A' if i<n//2 else 'B')+str(i%(n//2)+1)
        print(f'| {row} | {z:.2f} | {d:.2f} | {t:.2f} | {z/t:.3f}× | {d/t:.3f}× |')
    print(f'\n[Forward]({tag}-a.csv) · [Reverse]({tag}-b.csv) · [Audit](../../vm/adjacent_reads.py)\n')


def main():
    p=ArgumentParser()
    p.add_argument('tag')
    p.add_argument('reader',choices=('control-copy','direct-index-next'))
    p.add_argument('--rounds',type=int,default=6)
    p.add_argument('--audit',action='store_true')
    args=p.parse_args()
    assert __debug__ and re.fullmatch('[a-zA-Z0-9-]+',args.tag)
    assert args.rounds>0 and args.rounds%6==0
    _,oracle,sig=load(REFERENCE,'table',True)
    assert sig==(V47,DUCK,V47,TIMER) and set(oracle)==set(EXPANDED)
    sources=[*DRIVERS,VM/'paired_lists.sh',VM/'paired_lists.py',VM/'alternate_cases.sh',
             VM/'channel_client.sh',VM/'adjacent_reads.py',REFERENCE,REFERENCE.with_suffix('.log'),
             *(BIN/k for k in ('v47','duckdb',args.reader,'monotonic'))]
    before=hashes(sources)
    def stamp(suffix,body):
        path=TRACES/(args.tag+suffix)
        if args.audit:
            assert path.read_text()==body,path
        else:
            with path.open('x') as f:
                f.write(body)
        return path
    evidence=[stamp('-double.sha256',before),stamp('-protocol.txt',
        f'{args.reader} {args.rounds} each-query-twice '+' '.join(EXPANDED)+'\n')]
    calls=[]
    traces=[]
    for side,keys in (('a',list(EXPANDED)),('b',list(EXPANDED)[::-1])):
        path=TRACES/f'{args.tag}-{side}.csv'
        if not args.audit:
            measure(path,[k for k in keys for _ in range(2)],args.reader,side,args.rounds)
        assert hashes(sources)==before
        records,trace=verify(path,keys,args.reader,side,args.rounds,oracle)
        calls+=records
        traces.append(trace)
        evidence.extend([path,path.with_suffix('.log'),path.with_name(path.stem+'-stats.csv'),
                         trace,*files(trace)])
        print(f'Checked {path.stem}',flush=True)
    out=StringIO()
    with redirect_stdout(out):
        report(args.tag,args.reader,calls)
        summary(traces)
    evidence.append(stamp('.md',out.getvalue()))
    stamp('-evidence.sha256',hashes(evidence))


if __name__=='__main__':
    main()
