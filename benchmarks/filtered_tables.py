"""Summarize all runs of a workload, excluding only the first pair per session."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

def report(paths):
    data=defaultdict(list)
    expected=None
    for path in paths:
        runs=defaultdict(dict)
        with path.open() as f:
            for row in csv.DictReader(f):
                group=runs[row['case']]
                key=(int(row['run']),row['engine'])
                assert key not in group
                group[key]=float(row['ms'])
        if expected is None:
            expected=set(runs)
        assert runs and set(runs)==expected
        for case,group in runs.items():
            assert len(group)==24
            for i in range(1,8):
                data[case].append([group[i,e] for e in ('join','baseline','duck')])
    print('| Case | Pairs | Reader ms | v29 ms | DuckDB ms | v29 / reader | DuckDB / reader |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for name,pairs in data.items():
        rt,control,duck=map(median,zip(*pairs))
        def ratio(i):
            return median(p[i]/p[0] for p in pairs)
        print(f'| {name} | {len(pairs)} | {rt:.2f} | {control:.2f} | {duck:.2f} | {ratio(1):.2f}× | {ratio(2):.2f}× |')

if __name__=='__main__':
    dirs=[Path(p) for p in sys.argv[1:]]
    for label,names in [('ClickBench page views',['release','repeat','third']),
                        ('Row-group scheduling',['alternate']),
                        ('Filtered controls',['matched']),('Grouped distinct controls',['unmasked'])]:
        print('## '+label+'\n')
        report([d/(n+'.csv') for d in dirs for n in names])
        print()
