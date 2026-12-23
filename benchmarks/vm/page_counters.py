"""Reconcile page-cache event counts with per-invocation diagnostic time."""
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
from statistics import median

ROOT = Path(__file__).resolve().parents[2]
folder = ROOT/'benchmarks/results/goal'
layouts = {'slot-count-wide':'64 B / 64 KiB', 'slot-count64':'32 B / 64 KiB',
           'slot-count96':'32 B / 96 KiB'}
print("""# Shared counter updates

The first number in each layout is the minimum key record size. The
second is the amount each producer reserves beyond its first record.
Each worker can accumulate 8,192 counts in a private cache. When another
counter already occupies the same slot, it increments the shared counter
directly. A hit always checks the entire pointer.

The 32 B layout indexes by bits 5 through 17 of the counter address.
Ignoring the first record per reservation, a 64 KiB stride revisits the
same positions every four reservations. A 96 KiB stride visits eight
different starting positions. The actual overlap depends on which
workers get the first keys. Small pages bypass this cache.

The first set of five repeats caught no conflicts on the 1,024-key
control. A second set of 40 paired each count with the elapsed time of
that invocation. These diagnostic builds collect counters on every
lookup. Use the separate [uninstrumented timings](compact-rot-spacing.md)
for comparisons with DuckDB.

| Control | Record / reservation | Repeats | Attempts | Fills | Conflicts | Max conflicts | Runs with conflicts | Bypassed | Diagnostic ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|""")
seen = {}
for name,n in [('slot46-count',5), ('slot46-same',40)]:
    log = (folder/f'{name}.err').read_text()
    assert 'd889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627' in log
    if n == 40:
        assert '925ead931c4c2dab5dec8f7093ce171223e6786fb0d9a1eceba0ecd06d3b9bf0' in log
    for reader in layouts:
        source = ROOT/'experiments'/f'{reader}.hex'
        binary = b''.join(bytes.fromhex(x.partition(';')[0]) for x in source.read_text().splitlines())
        assert hashlib.sha256(binary).hexdigest() in log
    times = {}
    for row in csv.reader(log.splitlines()):
        if row[0]=='elapsed':
            key = tuple(row[1:4])
            assert key not in times and int(row[4])>0
            times[key] = int(row[4])/1000
    runs = defaultdict(lambda:defaultdict(dict))
    with (folder/f'{name}.csv').open() as src:
        for row in csv.DictReader(src):
            q,r,i = (row[k] for k in ('case','engine','repeat'))
            fields = tuple(int(row[k]) for k in ('attempts','fills','conflicts','direct'))
            assert min(fields)>=0 and fields[1]+fields[2]<=fields[0]
            assert i not in runs[q][r]
            assert seen.setdefault((q,'attempts'),(fields[0],fields[3]))==(fields[0],fields[3])
            runs[q][r][i] = fields+(times.pop((q,r,i)) if n==40 else None,)
    assert not times
    assert len(runs)==(5 if n==5 else 2)
    for q,data in runs.items():
        oracle, = [s.split()[1] for s in log.splitlines() if s.startswith(q+' ')]
        assert seen.setdefault((q,'output'),oracle)==oracle and len(oracle)==64
        assert data.keys()==layouts.keys()
        for r,label in layouts.items():
            assert set(map(int,data[r]))==set(range(1,n+1))
            attempts,fills,conflicts,direct,elapsed = zip(*data[r].values())
            ms = f'{median(elapsed):.2f}' if n==40 else '—'
            print(f'| {q} | {label} | {n} | {median(attempts):,.0f} | {median(fills):,.0f} | '
                  f'{median(conflicts):,.0f} | {max(conflicts):,} | {sum(x>0 for x in conflicts)} | '
                  f'{median(direct):,.0f} | {ms} |')
print("""
All event totals and diagnostic times are medians except where indicated.
The layouts had similar conflict counts on the high-cardinality control.
The change targets regular overlap between the first allocations. It
cannot prevent all conflicts on arbitrary key streams.

[Five repeats](slot46-count.csv) · [Digests](slot46-count.err) ·
[Forty repeats](slot46-same.csv) · [Digests and times](slot46-same.err)
""")
