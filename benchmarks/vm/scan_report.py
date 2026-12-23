"""Paired medians for v31, the byte-array decoder and stock DuckDB."""
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median
import sys

root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'results/arm-scan'
reference={}
def load(tag, rounds, cases, engines):
    data=defaultdict(dict)
    with (root/(tag+'.csv')).open() as f:
        for row in csv.DictReader(f):
            name,r,k,e,us=row.values()
            r,k,us=int(r),int(k),int(us)
            assert 0<=r<=rounds and 0<=k<len(engines) and engines[(r+k)%len(engines)]==e
            assert us>0 and (r,e) not in data[name]
            data[name][r,e]=us/1000
    assert len(data)==cases and all(len(rows)==len(engines)*(rounds+1) for rows in data.values()),tag
    logs=(root/(tag+'.log')).read_text().splitlines()
    assert len(logs)==cases+len(engines)
    for line in logs[:len(engines)]:
        digest,path=line.split()
        e=Path(path).name
        if e=='duckdb': e='duck'
        assert e in engines and len(digest)==64 and reference.setdefault(e,digest)==digest
    for n,line in zip(data,logs[len(engines):]):
        name,h,_=line.split()
        assert n==name and reference.setdefault(n,h)==h
    return {n:[{e:rows[r,e] for e in engines} for r in range(1,rounds+1)] for n,rows in data.items()}

def render(title, data, candidate):
    print(f'\n## {title}\n')
    print('| Workload | v31 | Trial | DuckDB | v31 / trial | DuckDB / trial | Faster than v31 |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for n,runs in data.items():
        ms=[median(row[e] for row in runs) for e in ('table',candidate,'duck')]
        ratios=[median(row[e]/row[candidate] for row in runs) for e in ('table','duck')]
        wins=sum(row['table']>row[candidate] for row in runs)
        print(f'| {n} | '+ ' | '.join(f'{v:.2f}' for v in ms+ratios)+f' | {wins}/{len(runs)} |')

print('# String scan and grouping trials\n')
print('Times are warm median milliseconds. Ratios are the medians of within-round ratios. '
      'Values above 1 favor the trial. Each block excludes its own round zero. '
      'Only the first two tables use the selected v32 decoder.')
engines=['table','duck','snappy-bytes']
apple=load('apple-bytes',9,18,engines)
reverse=load('apple-reverse',9,18,engines)
docker=load('control-bytes',9,18,engines)
assert list(apple)==list(reversed(reverse))==list(docker)
assert (root/'apple-holdout.sha256').read_bytes()==(root/'control-holdout.sha256').read_bytes()
assert (root/'groups.csv').read_bytes()==(Path(__file__).resolve().parents[1]/'results/writers/reports-full.csv').read_bytes()
render('Apple local, both orders', {n:v+reverse[n] for n,v in apple.items()},engines[-1])
render('Docker local except host-mounted originals',docker,engines[-1])
if len(sys.argv)==1:
    for tag,n,r,variants in [('tail',20,6,['key-tail']),('lookup',10,8,['key-equal','key-populate']),
            ('tags',11,6,['snappy-tags']),('docker-tags',13,6,['snappy-tags']),
            ('advance',11,8,['snappy-tags','snappy-advance']),('docker-advance',13,9,['snappy-advance']),
            ('apple-holdout',14,9,['snappy-advance']),('control-holdout',14,9,['snappy-advance'])]:
        data=load(tag,r,n,['table','duck']+variants)
        for variant in variants:
            render(f'{tag} · {variant}',data,variant)
