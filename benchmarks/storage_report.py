"""Validate matched DuckDB results. Break-even uses medians of paired time savings."""
import csv,sys,math
from pathlib import Path
from statistics import median
root=Path(sys.argv[1])
load={}
for line in (root/'storage.log').read_text().splitlines():
    if ' load_ms ' in line:
        n,_,ms,*_=line.split()
        load[n]=float(ms)
runs={}
for r in csv.DictReader((root/'storage.csv').open()):
    case=(r['threads'],r['query'])
    arm=runs.setdefault(case,{}).setdefault(r['source'],{})
    i=int(r['run'])
    assert i not in arm and float(r['ms'])>0
    arm[i]=(float(r['ms']),r['matches'])
assert len(runs)==20
for n in ('1','8'):
    print(f'\n## {n} million rows, {n} thread(s)\n')
    print('| Filter | Original ms | Native ms | Narrow Snappy ms | Narrow raw ms | Original / native | Reads to repay load |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for (count,q),arms in runs.items():
        if count!=n:continue
        assert len(arms)==4 and all(set(a)==set(range(9)) for a in arms.values())
        assert len({row[1] for a in arms.values() for row in a.values()})==1
        a,b,c,d=([arms[k][r][0] for r in range(1,9)] for k in ('parquet','native','snappy','uncompressed'))
        savings=median(x-y for x,y in zip(a,b))
        repay=math.ceil(load[n]/savings) if savings>0 else '—'
        print(f'| {q} | {median(a):.2f} | {median(b):.2f} | {median(c):.2f} | {median(d):.2f} | {median(x/y for x,y in zip(a,b)):.2f}× | {repay} |')
