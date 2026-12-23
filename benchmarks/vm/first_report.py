"""Audit per-worker first-measure tallies collected outside timings."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys


def reports(path):
    rows=defaultdict(lambda:defaultdict(dict))
    log=path.with_suffix('.err').read_text().splitlines()
    for name in ('duckdb','first-count'):
        signature=sha256((Path('.build/runtime-bin')/name).read_bytes()).hexdigest()
        assert sum(line.startswith(signature+'  ') and line.endswith('/'+name) for line in log)==1
    with path.open() as source:
        for row in csv.DictReader(source):
            workers=rows[row['case']][int(row['repeat'])]
            worker=int(row['worker'])
            assert worker not in workers
            stats=tuple(int(row[col]) for col in ('attempts','installed','matched','logged'))
            assert min(stats)>=0 and stats[0]>=sum(stats[1:])
            workers[worker]=stats
    assert len(rows)==12
    print('## Temporary first measures in byte groups\n')
    print('Averages over three runs with separate counters for each worker. '
          'Every result matched DuckDB. The loop has already excluded NULLs and '
          'equal adjacent pairs. The producer can install the first measure, '
          'match that measure, write a 16-byte pair, or use the shared fallback. '
          'The saved volume is the logical payload of the first two paths. '
          'The diagnostic binary is excluded from timings.\n')
    print('| Case | Entered | Installed | Matched | Logged | Fallback | Kept out of log | Payload saved, MiB |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,reps in rows.items():
        assert sum(line.startswith(name+' ') and line.endswith('  -') for line in log)==1
        assert set(reps)=={1,2,3}
        runs=[]
        for workers in reps.values():
            assert set(workers)==set(range(8))
            n,claimed,hit,logged=map(sum,zip(*workers.values()))
            assert n>=claimed>0
            if name.startswith('degree-'):
                assert claimed==(256 if name=='degree-common' else 131072)
                assert n==1048576+55
                # Only the first value is cached. With two measures the
                # other four occurrences all reach the ordinary reducer.
                # A leader's extra measure could arrive first on a worker.
                repetitions={'degree-single':8,'degree-paired':4,
                             'degree-unique':1,'degree-common':1}[name]
                assert (claimed-10)*(repetitions-1)<=hit<=claimed*(repetitions-1)
                assert claimed+hit+logged==n
            runs.append((n,claimed,hit,logged,n-claimed-hit-logged))
        assert len({r[1] for r in runs})==1
        n,claimed,hit,logged,left=map(mean,zip(*runs))
        saved=claimed+hit
        print(f'| {name} | {n:,.0f} | {claimed:,.0f} | {hit:,.0f} | {logged:,.0f} | '
              f'{left:,.0f} | {saved/n:.2%} | {saved*16/(1<<20):.2f} |')
    print(f'\n[Per-worker counts]({path.name}) · [Result and reader hashes]({path.stem}.err)')


if __name__=='__main__':
    reports(Path(sys.argv[1]))
