"""One warm-up followed by seven interleaved trials per string filter."""
from pathlib import Path
import csv,sys
from statistics import median
cases={}
for path in sys.argv[1:]:
    trial={}
    with Path(path).open() as f:
        for row in csv.DictReader(f):
            runs=trial.setdefault(row['case'],{}).setdefault(row['engine'],{})
            i=int(row['run'])
            assert i not in runs and float(row['ms'])>0
            runs[i]=float(row['ms'])
    assert set(trial)=={'MobilePhoneModel','UTMSource','SearchPhrase','Title','URL'}
    for name,arms in trial.items():
        assert set(arms)=={'join','duck'} and all(set(a)==set(range(8)) for a in arms.values())
        cases.setdefault(name,[]).extend((arms['join'][i],arms['duck'][i]) for i in range(1,8))
print('| Column | ZeroLang ms | DuckDB ms | Paired DuckDB / ZeroLang |')
print('|---|---:|---:|---:|')
for name,pairs in cases.items():
    a,b=map(median,zip(*pairs))
    print(f'| {name} | {a:.2f} | {b:.2f} | {median(y/x for x,y in pairs):.2f}× |')
