"""Relate checks of occupied pair slots to the number of distant accesses."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median
import sys


LAYOUTS={'four':'4M × 4','two':'2M × 4','room':'4M × 8','near':'2M × 8','middle':'2M × 4 twice'}


def report(path):
    log=path.with_suffix('.err').read_text()
    for reader in ['duckdb',*('tally-'+tag for tag in LAYOUTS)]:
        digest=sha256((Path('.build/runtime-bin')/reader).read_bytes()).hexdigest()
        assert any(line.startswith(digest+' ') and line.endswith('/'+reader) for line in log.splitlines())
    results=defaultdict(lambda:defaultdict(dict))
    with path.open() as f:
        for row in csv.DictReader(f):
            name=row['case']
            assert name+' ' in log
            tag=row['engine'].removeprefix('tally-')
            assert tag in LAYOUTS
            runs=results[name][tag]
            rep=int(row['repeat'])
            assert rep not in runs
            values=[int(row[key]) for key in ('lookups','probes','overflows','tag_hits')]
            keys,probes,far,hits=values
            assert keys>=far>=0 and probes>=hits>=0
            assert keys+(4 if tag in ('four','two') else 8)*far<=probes
            runs[rep]=values
    assert results
    print('## How often does the pair table leave the initial ranges?\n')
    print('Medians over successful instrumented calls with eight producers. '
          'Each layout uses four bytes per slot. A distant start happens once '
          'per lookup when the bounded ranges are exhausted. The two-stage '
          'layout gives each hash four adjacent attempts in each of two '
          'ranges before that jump. Tag hits require an exact key comparison. '
          'These counts include retries and come from separate calls to the '
          'ones measuring elapsed time.\n')
    print('| Case | Layout | Runs | Lookups | Probes | Probes per lookup | Distant starts | Share | Tag hits |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|')
    for name,readers in results.items():
        assert readers.keys()==LAYOUTS.keys()
        first=readers['four']
        assert set(first)==set(range(1,len(first)+1)) and len(first)>=3
        for tag,label in LAYOUTS.items():
            runs=readers[tag]
            assert runs.keys()==first.keys()
            keys,probes,far,hits=map(median,zip(*runs.values(),strict=True))
            assert keys>0
            print(f'| {name} | {label} | {len(runs)} | {keys:,.0f} | {probes:,.0f} | '
                  f'{probes/keys:.3f} | {far:,.0f} | {100*far/keys:.3f}% | {hits:,.0f} |')
    print(f'\n[Probe counts]({path.name}) · [Checksums]({path.stem}.err) · [Audit](../../../tests/check_slot_ranges.py)')


if __name__=='__main__':
    report(Path(sys.argv[1]))
