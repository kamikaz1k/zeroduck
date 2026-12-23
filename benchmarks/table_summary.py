"""Audit raw query answers and print warm medians for each shard layout."""
import csv
from decimal import Decimal
from pathlib import Path
from statistics import median
import sys

path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'results/table'
times, answers, memory = {}, {}, {}
with (path/'runs.csv').open() as stream:
    for r in csv.DictReader(stream):
        key = int(r['rows']), r['codec'], int(r['shards'])
        samples = times.setdefault((*key,r['engine']), [])
        assert int(r['round']) == len(samples), key
        samples.append(float(Decimal(r['end'])-Decimal(r['start']))*1000)
        answer = ','.join(r[k] for k in ('matches','sum','defined'))
        assert answers.setdefault(key[0], answer)==answer
lines = iter((path/'runs.log').read_text().splitlines())
for line in lines:
    if line.startswith('memory '):
        _, n,c,k,*sizes=line.split()
        memory[int(n),c,int(k)]=[int(x)/1024 for x in sizes]
    if line.startswith('resident '):
        _, n,c,k,mode=line.split()
        threads=int(next(lines))
        assert mode=='default' or threads==1
        samples=times[int(n),c,int(k),mode]=[]
        for _ in range(7):
            assert next(lines)==answers[int(n)]
            samples.append(float(next(lines).split()[4])*1000)
print('Rows | codec | shards | Zero ms | DuckDB 1 | DuckDB default | old ELF | peak MiB | anon | file')
for n in (10_000_000,100_000_000):
    for c in ('uncompressed','snappy'):
        for k in (1,8,64):
            row=[f'{n//1000000}M',c,str(k)]
            for engine in ['table','1','default','query']:
                if engine=='query' and k>1:
                    row.append('–')
                    continue
                data=times[n,c,k,engine]
                assert len(data)==7 and min(data)>0
                row.append(f'{median(data[1:]):.2f}')
            print(' | '.join(row+[f'{x:.1f}' for x in memory[n,c,k]]))
