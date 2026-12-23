"""Validate the full run matrix and print median [min, max] milliseconds."""
import csv
from decimal import Decimal
from pathlib import Path
from statistics import median
import sys

path = Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).parent/'results/query'
times = {}
answers = {}
with (path/'runs.csv').open() as stream:
    for r in csv.DictReader(stream):
        n, codec = int(r['rows']), r['codec']
        key = n, codec, r['engine']
        samples = times.setdefault(key, [])
        assert int(r['run']) == len(samples), key
        samples.append(float(Decimal(r['end'])-Decimal(r['start']))*1000)
        result = ','.join(r[k] for k in ('matches','sum','defined'))
        assert answers.setdefault(n,result) == result, r
lines = iter((path/'runs.log').read_text().splitlines())
for line in lines:
    if line.startswith('resident '):
        _, n, codec, mode = line.split()
        threads = int(next(lines))
        assert threads == 1 or mode == 'default'
        key = int(n), codec, mode
        assert key not in times
        times[key] = []
        for _ in range(7):
            assert next(lines) == answers[int(n)]
            timer = next(lines)
            assert timer.startswith('Run Time (s): real ')
            times[key].append(float(timer.split()[4])*1000)
        print(n,codec,mode,threads,'threads')
print('rows codec | Zero | DuckDB CLI | DuckDB resident 1 | DuckDB resident default (ms)')
for n in (10_000_000,100_000_000):
    for codec in ('uncompressed','snappy'):
        row = [f'{n} {codec}']
        for engine in ('zero','duckdb','1','default'):
            samples = times[n,codec,engine]
            assert len(samples)==7 and min(samples)>0
            data = samples[1:]
            row.append(f'{median(data):.2f} [{min(data):.2f}, {max(data):.2f}]')
        print(' | '.join(row))
