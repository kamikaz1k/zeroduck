import csv,sys
from statistics import median
data={}
for row in csv.DictReader(open(sys.argv[1])):
    by_run=data.setdefault(row['case'],{}).setdefault(row['engine'],{})
    run=int(row['run'])
    assert run not in by_run
    by_run[run]=float(row['ms'])
claims='control-v14' in next(iter(data.values()))
control='control-v14' if claims else 'control-v13'
label='files' if claims else 'v13'
print(f'| Case | {label} ms | Candidate ms | DuckDB ms | {label} / candidate | DuckDB / candidate | Wins vs {label} |')
print('|---|---:|---:|---:|---:|---:|---:|')
for name,rows in data.items():
    assert len(rows)==3 and all(set(r)==set(range(8)) for r in rows.values())
    trial,=set(rows)-{control,'duck'}
    a,b,c=[[rows[k][i] for i in range(1,8)] for k in (control,trial,'duck')]
    ratio=lambda x: median(u/v for u,v in zip(x,b))
    print(f'| {name} | {median(a):.2f} | {median(b):.2f} | {median(c):.2f} | {ratio(a):.2f}× | {ratio(c):.2f}× | {sum(u>v for u,v in zip(a,b))}/7 |')
assert len(data)==(4 if claims else 16)
