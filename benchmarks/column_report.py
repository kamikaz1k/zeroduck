"""Report paired full-output timings for the column-role workloads."""
from statistics import median
import csv,sys
print('| Workload-workers | ZeroLang ms | DuckDB ms | Median DuckDB / ZeroLang |')
print('|---|---:|---:|---:|')
for path in sys.argv[1:]:
    groups={}
    for row in csv.DictReader(open(path)):
        key=(row['engine'],int(row['run']))
        times=groups.setdefault(row['case'],{})
        assert key not in times
        times[key]=float(row['ms'])
    assert groups
    for name,t in groups.items():
        assert len(t)==16
        a,b=([t[k,r] for r in range(1,8)] for k in ('join','duck'))
        print(f'| {name} | {median(a):.2f} | {median(b):.2f} | {median(y/x for x,y in zip(a,b)):.2f}× |')
