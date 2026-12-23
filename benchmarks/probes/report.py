"""One rusage record and one probe record per child, from separate runs.

Only totals are comparable. Workers can finish in different orders.
The last histogram bin accumulates every visit past slot 15.
"""
from collections import defaultdict
import csv
import sys

groups=defaultdict(list)
with open(sys.argv[1]) as f:
    for row in csv.reader(f):
        assert len(row)==103
        groups[tuple(row[:3])].append(list(map(int,row[3:])))
print('| Query | Rows | User CPU ms | System CPU ms | Minor faults | Major faults | Set | Lookups | Slots/lookup | >4 slots | >8 slots | Reservations | Block refills |')
print('|---|---|---:|---:|---:|---:|---|---:|---:|---:|---:|---:|---:|')
for (query,scale,mode),rows in groups.items():
    assert len(rows)==8
    t=list(map(sum,zip(*rows)))
    user,system=[t[i]*1000+t[i+1]/1000 for i in (0,2)]
    for i,kind in enumerate(('integer','bytes','pairs')):
        h=t[34+i*16:50+i*16]
        if not h[0]: continue
        assert all(a>=b for a,b in zip(h[:14],h[1:15]))
        n=h[0]
        alloc,blocks=(f'{v:,}' for v in t[17+2*i:19+2*i]) if i else ('—','—')
        print(f'| {query} | {scale}M | {user:.0f} | {system:.0f} | {t[8]:,} | {t[9]:,} '
              f'| {kind} | {n:,} | {sum(h)/n:.2f} | {100*h[4]/n:.2f}% '
              f'| {100*h[8]/n:.2f}% | {alloc} | {blocks} |')
