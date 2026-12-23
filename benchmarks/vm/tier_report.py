"""Summarize observed probes independently of wall time and relative host speed."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean

ROOT = Path(__file__).resolve().parents[2]
results = ROOT/'benchmarks/results/goal'
cases = ('short-collisions-exact phrases8 phrases100 top100 report-Q14-100 '
         'report-Q15-100 exact-URL-8 large-8-exact large-12-exact large-17-exact large-27-exact').split()
log = (results/'tier46-count.err').read_text()
assert 'd889f0b27a8f601ec6a83b76806509de8269c0d9f07966cd6d9460ef07a07627' in log
spans = (4,16,32)
for p in spans:
    image = ROOT/'experiments'/f'count-tier{p}.hex'
    contents = b''.join(bytes.fromhex(row.partition(';')[0]) for row in image.read_text().splitlines())
    assert sha256(contents).hexdigest() in log
rows = defaultdict(dict)
with (results/'tier46-count.csv').open() as f:
    for r in csv.DictReader(f):
        case = r['case']
        width = int(r['engine'].removeprefix('count-tier'))
        outer = int(r['repeat'])
        assert width in spans and outer in (1,2) and case in cases
        lookups,probes,second,third = [int(r[k]) for k in ['lookups','probes','second','third']]
        assert lookups > 0 and 0<=third<=second<=lookups
        assert probes >= lookups + 4*second + width*third
        if case.startswith('large-'):
            assert lookups == int(case.split('-')[1]) * ((1<<20)+65)
        if case=='phrases100':
            assert lookups == 10690705
        series = rows[case,width]
        assert outer not in series
        series[outer] = lookups,probes,second,third
print("""## How often each lookup leaves its starting range

Four primary probes precede a second run of 4, 16 or 32 slots. If
those all miss, the final run can wrap around the entire table.
All candidates check complete bytes and lengths on a matching tag.

The ratios below divide total probes by total lookups. The final
three columns show how many lookups entered the third range, averaged
over two repetitions per cell. A retry after a lost insertion race
counts as another probe. Producers can see different insertion orders.
The grouped DISTINCT driver checks that the reduction barrier repeats
the producer totals unchanged. Instrumented programs are excluded
from speed comparisons. Every query matched DuckDB.

| Query | Lookups | Probes, 4 | Probes, 16 | Probes, 32 | Final, 4 | Final, 16 | Final, 32 |
|---|---:|---:|---:|---:|---:|---:|---:|""")
for case in cases:
    assert log.count('\n'+case+' ')==1
    assert all(len(rows[case,p])==2 for p in spans)
    counts = {x[0] for p in spans for x in rows[case,p].values()}
    assert len(counts)==1
    n = counts.pop()
    values = [mean(x[1] for x in rows[case,p].values())/n for p in spans]
    last = [mean(x[-1] for x in rows[case,p].values()) for p in spans]
    print(f'| {case} | {n:,} | '+' | '.join([*(f'{a:.2f}' for a in values),
                                              *(f'{a:,.0f}' for a in last)])+' |')
print("""
Large inputs contribute 1,048,576 new four-byte keys per file, plus
65 nonempty repeated rows. These sizes are independent of ClickBench.
The collision fixture forces 97 different keys down the same probe path.

[Counts](tier46-count.csv) · [Reader and output digests](tier46-count.err) · [Checks](../../../tests/check_tiered.py) · [Capacity log](tier46-limits.log) · [Wraparound](tier46-wrap.log) · [Fixture](../../vm/large_keys.py)
""")
