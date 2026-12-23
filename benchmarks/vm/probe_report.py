"""Summarize independent, untimed producer counters for the pair lookup."""
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
from statistics import median

bins = Path('.build/runtime-bin')
results = Path('benchmarks/results/goal')
readers = {'count-base':'64 original', 'count-small':'32 original',
           'count-mixed':'32 mixed', 'count-both':'64 mixed'}
print('## Composite lookup counters\n')
print('Medians across repeated eight-producer queries, separate from latency tests. '
      'The layouts vary minimum byte record size and the mixing of the record address with the integer. '
      'An overflow means that the first four probe slots did not resolve the key. '
      'Collisions still require exact comparison of both fields.\n')
print('| Case | Layout | Runs | Lookups | Probes | Probes per lookup | Overflow | Tag hits |')
print('|---|---|---:|---:|---:|---:|---:|---:|')
for stem in ('mix-counts', 'mix-holdout'):
    trace = (results/(stem+'.err')).read_text()
    for reader in readers:
        assert hashlib.sha256((bins/reader).read_bytes()).hexdigest() in trace
    with (results/(stem+'.csv')).open() as f:
        data = defaultdict(lambda:defaultdict(dict))
        for r in csv.DictReader(f):
            runs = data[r['case']][r['engine']]
            idx = int(r['repeat'])
            assert idx not in runs
            runs[idx] = tuple(int(r[k]) for k in ('lookups','probes','overflows','tag_hits'))
    for name, trials in data.items():
        assert readers.keys() == trials.keys() and name+' ' in trace
        reference = trials['count-base']
        for k,label in readers.items():
            runs = trials[k]
            assert runs.keys() == set(range(1, len(reference)+1)) and len(runs) >= 3
            lookups,probes,overflow,hits = map(median,zip(*runs.values()))
            print(f'| {name} | {label} | {len(runs)} | {lookups:,.0f} | {probes:,.0f} | '
                  f'{probes/lookups:.3f} | {overflow:,.0f} | {hits:,.0f} |')
print('\n[Original controls](mix-counts.csv) · [New distributions](mix-holdout.csv) · '
      '[Timings in forward order](keys-mix64-varied.md) · [Reverse order](keys-mix64-variedB.md)')
