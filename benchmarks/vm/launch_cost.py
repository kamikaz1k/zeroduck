"""Report overhead-only probes separately from complete small queries."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from hashlib import sha256
from itertools import product
from pathlib import Path
from statistics import median

from paired_lists import BIN, EXPANDED, ORDERS, audit_crossover
from counter_data import source

ENGINES={'launch':('launch-cli','launch-frame','launch-child'),
         'real':('v47','duck','channel-fresh')}


def expected():
    data=dict(source())
    rows={}
    for name in ['tail','one','reverse']:
        pairs=data[name]
        for task,n in [('count',sum(k!=b'' for k,_ in pairs)),
                       ('empty',sum(k==b'' for k,_ in pairs)),
                       ('x',sum(k==b'x' for k,_ in pairs)),
                       ('values',len({k for k,_ in pairs if k})),
                       ('nonneg',sum(n is not None and n>=0 for _,n in pairs)),
                       ('users',len({n for _,n in pairs if n is not None}))]:
            rows[name+'-'+task]=n
    return rows


def checked(file):
    samples=defaultdict(list)
    widths={}
    lines=file.with_suffix('.err').read_text().splitlines()
    groups=expected()
    assert lines[-1]=='Verified all three no-query controls and small Parquet answers'
    hashes={x.split()[0] for x in lines[:8]}
    for name in ('v47','channel-fresh','launch-cli','launch-child','launch-frame','duckdb','monotonic'):
        digest=sha256((BIN/name).read_bytes()).hexdigest()
        assert digest in hashes or name=='monotonic' and 'CLOCK_MONOTONIC '+digest in lines
    assert sha256(Path('.build/vm-input/counter.sha256').read_bytes()).hexdigest() in hashes
    assert [x for x in lines if x.startswith('answer ')]==[f'answer {k} {v}' for k,v in groups.items()]
    with file.open() as f:
        records=csv.DictReader(f)
        for kind,side in product(ENGINES,'ab'):
            audit_crossover(ORDERS[side])
            items=list(EXPANDED) if kind=='launch' else list(groups)
            if side=='b':
                items.reverse()
            for n,rotation in enumerate(['012']+ORDERS[side]*4):
                for seat,which in enumerate(rotation):
                    engine=ENGINES[kind][int(which)]
                    for i,key in enumerate(items):
                        row=next(records)
                        assert [row[k] for k in 'kind side pass seat engine item case'.split()]==[
                            kind,side,str(n),str(seat),engine,str(i),key]
                        size=int(row['bytes'])
                        assert 0<size<1048576 and widths.setdefault((kind,key),size)==size
                        us=int(row['us'])
                        assert us>0
                        if n:
                            samples[kind,side,n,engine].append(us)
        assert next(records,None) is None
    assert all(len(row)==18 for row in samples.values()) and len(samples)==288
    return samples


def totals(data,kind,order):
    sides='ab' if order=='both' else order
    return [[sum(data[kind,s,n,name])/1000 for s in sides for n in range(1,25)]
            for name in ENGINES[kind]]


def report(file):
    data=checked(file)
    print('# Process overhead and short reads\n')
    print('Same monotonic clock and argument transport as the complete passes. '
          'Each configuration ran 24 measured rounds per direction in all six '
          'engine orders. A and B reverse the queries. Timings include launch, '
          'any request and response transfer, output and shutdown. The first '
          'round in each direction warms the programs and is excluded.\n')
    print('## Empty responses to 18 full-size argument lists\n')
    print('These diagnostic executables execute no query. CLI exits immediately. '
          'Frame parses the requests and acknowledges them without a child. '
          'Child also starts and waits for the ordinary child process, with an '
          'immediate exit and empty cleanup. All use the real argument lists. '
          'Times are median milliseconds for 18 requests. The last column is '
          'the median of paired time differences.\n')
    print('| Direction | CLI | Frame | Child | CLI − Child |')
    print('|---|---:|---:|---:|---:|')
    for order in ('a','b','both'):
        x,y,z=totals(data,'launch',order)
        delta=median(a-b for a,b in zip(x,z,strict=True))
        print(f'| {order.upper()} | {median(x):.3f} | {median(y):.3f} | {median(z):.3f} | {delta:+.3f} |')
    print('\n## 18 actual queries on small Parquet files\n')
    print('Six scalar counts including two exact DISTINCT queries on each of '
          'three small files, using a serial ZeroLang scan and a persistent '
          'DuckDB CLI with eight threads available. All 18 results matched '
          'construction and DuckDB. These small scans help price requests. '
          'They stay outside the analytical comparisons. Ratios are medians '
          'of paired full-list times.\n')
    print('| Direction | CLI ms | DuckDB ms | Fresh session ms | CLI / session | DuckDB / CLI | DuckDB / session |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for order in ('a','b','both'):
        x,y,z=totals(data,'real',order)
        def ratio(first,second):
            return median(a/b for a,b in zip(first,second,strict=True))
        print(f'| {order.upper()} | {median(x):.3f} | {median(y):.3f} | {median(z):.3f} | '
              f'{ratio(x,z):.3f}× | {ratio(y,x):.3f}× | {ratio(y,z):.3f}× |')
    print(f'\n[Calls]({file.name}) · [Reader digests and reference counts]({file.with_suffix(".err").name})')
    print('\nThe absolute costs apply to this harness and machine. These separate '
          'measurements cannot be subtracted from [the analytical experiment](freshlists47.md).')


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path)
    report(parser.parse_args().file)
