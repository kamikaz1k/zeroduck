"""Attribute scan and coordinator time without instrumenting individual records."""
from pathlib import Path
from statistics import median
from collections import defaultdict
from hashlib import sha256
import csv
import sys

path = Path(sys.argv[1])
profile, reader = sys.argv[2:4]
log = path.with_suffix('.log').read_text()
for exe in (reader,profile,'duckdb'):
    assert sha256((Path('.build/runtime-bin')/exe).read_bytes()).hexdigest() in log

groups = defaultdict(list)
rounds = defaultdict(int)
with path.open() as f:
    for r in csv.DictReader(f):
        name = r['case']
        assert int(r['round'])==rounds[name]
        rounds[name]+=1
        if r['round']=='0':
            continue
        start,wait = int(r['start']),int(r['wait'])
        entry = int(r['entry'] or wait)
        complete = int(r['complete'] or wait)
        assert start<wait<=entry<=complete
        step = 1000/int(r['clock_hz'])
        groups[name].append([(wait-start)*step, (entry-wait)*step, (complete-entry)*step,
                             (complete-start)*step, (complete-entry)/(complete-start)])
assert len(set(rounds.values()))==1 and min(rounds.values())>=2
assert set(groups)=={row.split()[0] for row in log.splitlines() if row.endswith(' -')}
print(f'### Ranking costs in {reader}\n')
print(f'Medians of {len(next(iter(groups.values())))} instrumented calls per case in ms. '
      'The parent reads the virtual counter before launching workers, after waiting, '
      'at ranking entry and at final selection. These intervals exclude schema setup, '
      'CSV emission and process teardown. Distinct counts stop at the wait. '
      'The final column is the median of within-run ranking fractions.\n')
print('| Case | Workers | After wait | Ranking | Total | Ranking share |')
print('|---|---:|---:|---:|---:|---:|')
for name,rows in groups.items():
    w,g,r,t,s = map(median,zip(*rows))
    print(f'| {name} | {w:.2f} | {g:.2f} | {r:.2f} | {t:.2f} | {s:.1%} |')
print(f'\n[Events]({path.name}) · [Checksums]({path.stem}.log)')
