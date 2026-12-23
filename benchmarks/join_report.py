"""Median elapsed times and paired speedups. Only round zero is discarded."""
from pathlib import Path
import csv,sys
from statistics import median
out=Path(sys.argv[1])
cases={}
with (out/'paired.csv').open() as src:
    for row in csv.DictReader(src):
        runs=cases.setdefault(row['case'],{}).setdefault(row['engine'],{})
        i=int(row['run'])
        assert i not in runs and float(row['ms'])>0
        runs[i]=float(row['ms'])
with (out/'memory.csv').open() as src:
    memory={r['case']:r for r in csv.DictReader(src)}
assert set(cases)==set(memory)==set('taxi1 taxi taxi_dup hits click sf1 sf10 skew skew_dup'.split())
print('| Case | ZeroLang ms | DuckDB ms | DuckDB / ZeroLang | Wins | Peak PSS MiB |')
print('|---|---:|---:|---:|---:|---:|')
for name,arms in cases.items():
    assert set(arms)=={'join','duck'} and all(set(v)==set(range(8)) for v in arms.values())
    z,d=[[arms[k][i] for i in range(1,8)] for k in ('join','duck')]
    ratios=[a/b for a,b in zip(d,z)]
    r=memory[name]
    assert int(r['max_processes'])==(1 if name=='taxi1' else 9)
    peak=int(r['peak_total_pss_kib'])/1024
    print(f'| {name} | {median(z):.2f} | {median(d):.2f} | {median(ratios):.2f}× | {sum(x>1 for x in ratios)}/7 | {peak:.1f} |')
