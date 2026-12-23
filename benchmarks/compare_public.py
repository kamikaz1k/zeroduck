"""Report the 2x target separately for each engine and level of parallelism."""
from pathlib import Path
from statistics import median
import csv
from collections import defaultdict

base=Path(__file__).parent/'results'
def collect(folder):
    data=defaultdict(dict)
    with (base/folder/'runs.csv').open() as f:
        for row in csv.DictReader(f):
            key=(row['case'],row['engine'])
            n=int(row['run'])
            if n in data[key]: raise ValueError((folder,key,n))
            data[key][n]=float(row['ms'])
    for key,series in data.items():
        if set(series)!=set(range(8)): raise ValueError((folder,key))
    return {key:median(series[i] for i in range(1,8)) for key,series in data.items()}
previous=collect('public')
latest=collect('real') | collect('click100')
print('| Query | Zero 1 | Duck 1 | Speedup | Zero ≤8 | Duck 8 | Speedup | Prior Zero ≤8 / current |')
print('|---|---:|---:|---:|---:|---:|---:|---:|')
for case,label in [('fhv_scan','FHV zone'),('fhv_group','FHV grouped'),
                   ('fhv_time','FHV timestamp'),('fhv_null','FHV NULL'),
                   ('taxi_scan','Yellow passengers'),('taxi_group','Yellow grouped'),
                   ('click_scan','ClickBench 100'),('click_group','ClickBench 100 grouped'),
                   ('original_scan','ClickBench 8'),('original_group','ClickBench 8 grouped'),
                   ('yellow_scan','Projected yellow fares'),('yellow_group','Projected yellow grouped'),
                   ('hits_scan','Projected ClickBench 8'),('hits_group','Projected ClickBench 8 grouped'),
                   ('yellow_one','Projected yellow one file'),('hits_one','Projected ClickBench one file')]:
    z,d,p,q=(latest[case,k] for k in ('zero1','duck1','zero8','duck8'))
    old=previous.get((case,'zero8'))
    gain=f'{old/p:.2f}×' if old else '—'
    print(f'| {label} | {z:.2f} | {d:.2f} | {d/z:.2f}× | {p:.2f} | {q:.2f} | {q/p:.2f}× | {gain} |')
