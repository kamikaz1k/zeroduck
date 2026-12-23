"""Paired resident DuckDB and two engine builds. Trial zero warms the scans."""
from csv import DictReader
from statistics import median
import sys
print('| Case | Control ms | Candidate ms | DuckDB ms | Control / candidate | DuckDB / candidate |')
print('|---|---:|---:|---:|---:|---:|')
for path in sys.argv[1:]:
    groups={}
    with open(path) as f:
        for row in DictReader(f):
            t=groups.setdefault(row['case'],{})
            k=row['engine'],int(row['run'])
            assert k not in t
            t[k]=float(row['ms'])
    assert groups
    for case,t in groups.items():
        assert len(t)==24
        a,b,c=([t[engine,i] for i in range(1,8)] for engine in ('baseline','join','duck'))
        def ratio(x): return median(y/z for y,z in zip(x,b))
        print(f'| {case} | {median(a):.2f} | {median(b):.2f} | {median(c):.2f} | {ratio(a):.2f}× | {ratio(c):.2f}× |')
