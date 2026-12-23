"""Summarize archived standalone and resident DuckDB comparisons."""
from collections import defaultdict
import argparse
import csv
from decimal import Decimal
from pathlib import Path
from statistics import median

root = Path(__file__).parent / 'results'
parser = argparse.ArgumentParser()
choice = parser.add_mutually_exclusive_group()
choice.add_argument('--baseline', action='store_true', help='show the original fixed-layout runs')
choice.add_argument('--run', choices=['footer','sorted','dynamic','orders','orders_initial','orders_nullable','orders_control'], default='footer')
args = parser.parse_args()
if not args.baseline:
    root /= args.run
samples = defaultdict(list)
for name in ('first.csv', 'repeat.csv'):
    if not (root / name).exists():
        continue
    with (root / name).open() as stream:
        for row in csv.DictReader(stream):
            if int(row['run']):
                elapsed = Decimal(row['end']) - Decimal(row['start'])
                samples[int(row['rows']), row['engine']].append(float(elapsed)*1000)
for line in (root / 'resident.log').read_text().splitlines():
    if line.startswith('resident rows='):
        _, rows, threads = line.split()
        key = int(rows.split('=')[1]), 'resident ' + threads
        warm = True
    elif line.startswith('Run Time'):
        if not warm:
            samples[key].append(float(line.split()[4])*1000)
        warm = False
if not args.baseline and args.run in ('orders_nullable', 'orders_control'):
    for rows in (10_000_000, 100_000_000):
        for engine in ('zero', 'duckdb', 'resident threads=1', 'resident threads=default'):
            if len(samples[rows, engine]) != 9:
                raise SystemExit(f'Incomplete run for {rows} rows, {engine}')
for key, times in sorted(samples.items()):
    print(*key, len(times), 'trials, median %.2f ms, range %.2f–%.2f ms' %
          (median(times), min(times), max(times)))
