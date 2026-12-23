"""Validate and summarize the complete large-dimension runs, excluding warmups."""
from collections import Counter
import csv
from pathlib import Path
from statistics import median
import sys
root=Path(sys.argv[1])
def records(name):
    with (root/(name+'.csv')).open() as f:
        yield from csv.DictReader(f)
def timings(name):
    cases={}
    for row in records(name):
        runs=cases.setdefault(row['case'],{}).setdefault(row['engine'],{})
        r=int(row['run'])
        assert r not in runs and float(row['ms'])>0
        runs[r]=float(row['ms'])
    expected={f'{order}-{size}-{workers}' for size in (256,4096,32768,131072)
              for order in ('random','ordered','hot','miss') for workers in (1,8)
              if (size==131072 or name!='grouped' and order in ('random','ordered'))}
    assert set(cases)==expected
    for case,arms in cases.items():
        assert set(arms)=={'join','duck'} and all(set(v)==set(range(8)) for v in arms.values())
    return cases
for grouped in (False,True):
    runs=[timings('grouped')] if grouped else [timings('scale'),timings('repeat')]
    prefix='grouped-' if grouped else ''
    memory=[{r['case']:r for r in records(prefix+n)} for n in ('memory','duck-memory')]
    assert all(set(m)==set(runs[0]) for m in memory)
    print('## Grouped by dimension attribute' if grouped else '## Global aggregate')
    print('\n| Order, keys, workers | ZeroLang ms | DuckDB ms | Paired speedup | ZeroLang PSS MiB | DuckDB PSS MiB |')
    print('|---|---:|---:|---:|---:|---:|')
    for case in runs[0]:
        z,d=[[run[case][engine][i] for run in runs for i in range(1,8)] for engine in ['join','duck']]
        p,q=[int(m[case]['peak_total_pss_kib'])/1024 for m in memory]
        assert p and q
        print(f'| {case} | {median(z):.2f} | {median(d):.2f} | {median(a/b for a,b in zip(d,z)):.2f}× | {p:.1f} | {q:.1f} |')
    print()
print('## CPU samples on the parent process\n')
print('| Case | Samples | Worker merge | Final join reduction |')
print('|---|---:|---:|---:|')
counts={}
for line in (root/'profile.pc').read_text().splitlines():
    if '-' in line:
        cur=counts[line]=Counter()
    else:
        offset=int(line)-0x400078
        assert 0<=offset<4910*4 and offset%4==0
        cur[offset//4]+=1
assert len(counts)==12
for case,hist in counts.items():
    n=sum(hist.values())
    def share(a,b):
        return sum(v for i,v in hist.items() if a<=i<=b)*100/n
    print(f'| {case} | {n} | {share(3001,3083):.1f}% | {share(4804,4854):.1f}% |')
