"""Summarize worker imbalance independently of end-to-end latency."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean, median
import sys


def observe(rows):
    assert [r['worker'] for r in rows]==list(range(len(rows)))
    assert 1<=len(rows)<=8
    lo,hi,hz = (rows[0][field] for field in ('launch','finish','hz'))
    assert 0<lo<hi and hz>0
    for r in rows[1:]:
        assert r['launch']==r['finish']==r['hz']==0
    ms = 1000/hz
    for r in rows:
        assert lo<=r['spawn']<=r['ready']<=r['done']<=hi,r
        if r['opens']:
            assert r['ready']<=r['last_open']<=r['done']
        else:
            assert r['last_open']==0
        if not r['reduce_start']:
            assert r['reduce_end']==r['bytes']==r['partitions']==0
    last = max(r['done'] for r in rows)
    reducers = [r for r in rows if r['reduce_start']]
    assert sum(r['partitions'] for r in rows)==(64 if reducers else 0)
    start = min((r['reduce_start'] for r in reducers),default=hi)
    assert all(last<=start<=r['reduce_start']<=r['reduce_end']<=hi for r in reducers)
    # Only measure time from each worker's own completion to that of
    # the last peer. This separates the tail from the launch and wait.
    opens = [r['opens'] for r in rows]
    last_reducer = max((r['reduce_end'] for r in reducers),default=hi)
    return (len(rows), (min(r['ready'] for r in rows)-lo)*ms,
            (last-lo)*ms, (last-min(r['done'] for r in rows))*ms,
            mean(last-r['done'] for r in rows)*ms, min(opens), max(opens),
            (start-last)*ms, len(reducers), sum(r['bytes'] for r in reducers)/(1<<20),
            (last_reducer-start)*ms,
            mean(last_reducer-r['reduce_end'] for r in reducers)*ms if reducers else 0,
            (hi-last_reducer)*ms,(hi-lo)*ms)


def report(path):
    log = path.with_suffix('.err').read_text()
    for engine in ('worker-phases','v47','duckdb'):
        assert sha256((Path('.build/runtime-bin')/engine).read_bytes()).hexdigest() in log
    runs = defaultdict(lambda:defaultdict(list))
    with path.open() as f:
        for row in csv.DictReader(f):
            case = row.pop('case')
            k = int(row.pop('round'))
            runs[case][k].append({key:int(value) for key,value in row.items()})
    counts = {len(calls)-1 for calls in runs.values()}
    assert len(counts)==1 and min(counts)>0
    print('## Finishing times of scan and reduction workers\n')
    print(f'Medians over {min(counts)} instrumented calls after one warmup. '
          'All outputs agreed with DuckDB and the uninstrumented reader. '
          'Each producer records its last file open and its completion in a private slot. '
          'A reducer can reuse the same slot after all producers have exited. '
          'Times cover launch through the last wait, excluding ranking, output and process teardown.\n')
    print('The spread runs from the first worker to finish to the last. Mean wait is the average time '
          'from a worker’s finish to its last peer’s finish in that phase. It includes scheduling delays. '
          'The measure describes imbalance. Actual speedups require separate timing. '
          'Opens include reopening a file to share row groups. Claimed bytes include unused partition tails.\n')
    print('| Input | Producers | Until first ready, ms | Through scan, ms | Finish spread, ms | Mean wait, ms | Opens per worker | To reducer or parent, ms | Reducers | Claimed MiB | Reduction, ms | Mean reducer wait, ms | Final wait, ms | Whole interval, ms |')
    print('|---|'+'---:|'*13)
    for case,rounds in runs.items():
        assert f'{case} ' in log and list(rounds)==list(range(len(rounds)))
        values = [observe(rows) for rows in rounds.values()]
        n,launch,scan,gap,wait,low,high,pause,m,volume,reduce,lag,end,total = map(median,zip(*values[1:]))
        print(f'| {case} | {n:g} | {launch:.2f} | {scan:.2f} | {gap:.2f} | {wait:.2f} | '
              f'{low:g}–{high:g} | {pause:.2f} | {m:g} | {volume:.2f} | {reduce:.2f} | '
              f'{lag:.2f} | {end:.2f} | {total:.2f} |')
    print(f'\n[Events]({path.name}) · [Checksums]({path.stem}.err) · '
          '[Timing hooks](../../../tests/check_worker_phases.py)')


if __name__=='__main__':
    report(Path(sys.argv[1]))
