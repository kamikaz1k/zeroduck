"""One warmup, alternating pairs, matched complete results checked by bucket_full.sh."""
from pathlib import Path
from statistics import median
import csv
import sys

out=Path(sys.argv[1])
print('| Trial | Reader median ms | DuckDB median ms | Median paired speedup | Paired range |')
print('|---|---:|---:|---:|---:|')
for stem in ('full','higher','final-full'):
    with (out/f'{stem}.csv').open() as f:
        rows=list(csv.DictReader(f))
    timings={(r['method'],int(r['round'])):int(r['ms']) for r in rows}
    rounds=sorted(set(n for _,n in timings))
    assert len(timings)==len(rows)==2*len(rounds) and rounds==list(range(len(rounds))) and len(rounds)>1
    a,d=([timings[method,n] for n in rounds[1:]] for method in ('adaptive','duck'))
    ratio=[y/x for x,y in zip(a,d)]
    print(f'| [{stem}]({stem}.csv) | {median(a):,.0f} | {median(d):,.0f} | {median(ratio):.2f}× | {min(ratio):.2f}–{max(ratio):.2f}× |')
