"""Pool three complete sessions. Drop only the warmup in each session."""
import csv
from pathlib import Path
from statistics import median
import sys

def summarize(directory):
    samples={}
    for name in ('release','repeat','third'):
        with (directory/(name+'.csv')).open() as f:
            for row in csv.DictReader(f):
                key=(row['case'],row['engine'],name,int(row['run']))
                assert key not in samples
                samples[key]=float(row['ms'])
    assert len(samples)==3*2*2*8
    print('| Query | ZeroLang ms | DuckDB ms | Median paired DuckDB / ZeroLang |')
    print('|---|---:|---:|---:|')
    for query in ('Q37','Q38'):
        def times(engine):
            return [samples[query+'-100m-8',engine,n,r]
                    for n in ('release','repeat','third') for r in range(1,8)]
        zero,duck=times('join'),times('duck')
        speed=median(d/z for d,z in zip(duck,zero))
        print(f'| {query} | {median(zero):.2f} | {median(duck):.2f} | {speed:.2f}× |')

if __name__=='__main__':
    summarize(Path(sys.argv[1]))
