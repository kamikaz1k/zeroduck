"""Compare original per-key merge, reduction in workers and resident DuckDB."""
import csv,sys
from statistics import median
groups={}
for path in sys.argv[1:]:
    trial={}
    for row in csv.DictReader(open(path)):
        case=row['case']
        runs=trial.setdefault(case,{}).setdefault(row['engine'],{})
        i=int(row['run'])
        assert i not in runs and float(row['ms'])>0
        runs[i]=float(row['ms'])
    assert trial and (not groups or set(trial)==set(groups)),path
    for case,arms in trial.items():
        assert set(arms)=={'join','baseline','duck'} and all(set(r)==set(range(8)) for r in arms.values()),case
        for i in range(1,8):
            groups.setdefault(case,[]).append(tuple(arms[k][i] for k in ('baseline','join','duck')))
print('| Workload | Original ms | New ms | DuckDB ms | Original / new | DuckDB / new | Wins vs original |')
print('|---|---:|---:|---:|---:|---:|---:|')
for case,rounds in groups.items():
    a,b,d=map(median,zip(*rounds))
    x=median(old/new for old,new,_ in rounds)
    y=median(duck/new for _,new,duck in rounds)
    print(f'| {case} | {a:.2f} | {b:.2f} | {d:.2f} | {x:.2f}× | {y:.2f}× | {sum(old>new for old,new,_ in rounds)}/{len(rounds)} |')
