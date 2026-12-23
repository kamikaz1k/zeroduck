"""Read complete interleaved timing files, discarding only run zero."""
import csv
from pathlib import Path
from statistics import median
import sys
from mac_cases import cases

path=Path(sys.argv[1])
native=not path.name.startswith('linux')
groups={}
with path.open() as src:
    for row in csv.DictReader(src):
        engine=row['engine'].replace('inline','lookup')
        workers=engine[-1] if native else ''
        key=(row['case'],workers)
        engine=engine[:-1] if native else engine
        runs=groups.setdefault(key,{}).setdefault(engine,{})
        run=int(row['run'])
        assert run not in runs and float(row['ms'])>0
        runs[run]=float(row['ms'])
if native:
    assert set(groups)=={(n,w) for n in cases for w in '18' if ('click','1') in groups or not n.startswith('click')}
else:
    assert set(groups)=={(n,'') for n in 'taxiserial zoneeq hitsscan width click taxi taxigroup hits sparse dense one serialgroup serialscan'.split()}
variant='v14' if 'v14' in next(iter(groups.values())) else 'lookup'
baseline='v14' if variant=='v14' else 'v13'
print(f'| Query | v13 ms | {variant} ms | DuckDB ms | DuckDB / {baseline} | {variant} wins vs v13 |')
print('|---|---:|---:|---:|---:|---:|')
for (name,w),result in groups.items():
    engines=['v13' if native else 'control-v13',variant,'duck']
    assert set(result)==set(engines)
    assert all(set(r)==set(range(8)) for r in result.values())
    a,b,d=[median(result[e][i] for i in range(1,8)) for e in engines]
    wins=sum(result[variant][i]<result[engines[0]][i] for i in range(1,8))
    label=f'{name} {w}'.strip()
    print(f'| {label} | {a:.2f} | {b:.2f} | {d:.2f} | {d/(b if baseline=='v14' else a):.2f}× | {wins}/7 |')
