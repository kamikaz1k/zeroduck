"""Summarize interleaved rounds. Preserve warm-ups on disk and exclude them here."""
import csv
import sys
from collections import defaultdict
from statistics import median

series = defaultdict(dict)
with open(sys.argv[1]) as f:
    for row in csv.DictReader(f):
        runs = series[row['case'], row['engine']]
        if int(row['run']) != len(runs) or float(row['ms']) <= 0:
            raise ValueError(row)
        runs[len(runs)] = float(row['ms'])
paired = any(k == 'duck' for _, k in series)
if paired:
    print('| Case | v10 | v11 | v12 | DuckDB | v10 / v12 | DuckDB / v12 | Wins | ≥2× |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|---:|')
else:
    print('case v10 wide candidate gain')
for case in dict.fromkeys(c for c, _ in series):
    def values(k):
        runs = series[case, k]
        if len(runs) != 8:
            raise ValueError((case, k, len(runs)))
        return [runs[i] for i in range(1, 8)]
    old, wide, new = map(values, ('control-v10', 'wide', 'table'))
    a, b, c = map(median, (old, wide, new))
    if not paired:
        print(case, round(a, 2), round(b, 2), round(c, 2), round(a/c, 2))
        continue
    duck = values('duck')
    gain = median(x/y for x, y in zip(old, new))
    ratios = [x/y for x, y in zip(duck, new)]
    print(f'| {case} | {a:.2f} | {b:.2f} | {c:.2f} | {median(duck):.2f} | '
          f'{gain:.2f}× | {median(ratios):.2f}× | {sum(r>1 for r in ratios)}/7 | '
          f'{sum(r>=2 for r in ratios)}/7 |')
