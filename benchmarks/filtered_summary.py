"""Summarize complete interleaved comparisons in the three release sessions."""
from pathlib import Path
from statistics import median
import csv
import sys

out=Path(sys.argv[1])
samples={}
for session in ('release','repeat','third'):
    with (out/(session+'.csv')).open() as f:
        for row in csv.DictReader(f):
            key=(row['case'],row['engine'],session,int(row['run']))
            assert key not in samples
            samples[key]=float(row['ms'])
assert len(samples)==3*2*3*8
print('| Report | Reader ms | v29 ms | DuckDB ms | v29 / reader | DuckDB / reader |')
print('|---|---:|---:|---:|---:|---:|')
for q in ('Q37','Q38'):
    def series(engine):
        return [samples[q+'-100m-8',engine,s,r] for s in ('release','repeat','third') for r in range(1,8)]
    new,old,duck=map(series,('join','baseline','duck'))
    def ratio(other):
        return median(a/b for a,b in zip(other,new))
    print(f'| {q} | {median(new):.2f} | {median(old):.2f} | {median(duck):.2f} | {ratio(old):.2f}× | {ratio(duck):.2f}× |')
