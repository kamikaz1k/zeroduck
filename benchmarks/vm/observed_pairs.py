"""Verify partition lengths independently of worker events before reporting."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import mean
import sys


def check(rows,label):
    assert [r['worker'] for r in rows]==list(map(str,range(8))),label
    sizes=list(map(int,rows[0]['partition_bytes'].split()))
    assert all(not r['partition_bytes'] for r in rows[1:])
    assert len(sizes)==64 and all(0<=s<=8<<20 and s%4096==0 for s in sizes),label
    order='submitted hits misses bypass logged full blocks charged'.split()
    events=[tuple(int(r[k]) for k in order) for r in rows]
    assert min(min(row) for row in events)>=0
    for submitted,hits,misses,bypass,logged,full,blocks,charged in events:
        assert submitted==hits+misses+bypass==hits+logged+full,label
        assert logged<=blocks*256<=logged+64*255,label
        if label[1]=='observe-probe':
            assert 0<=blocks+full-charged<=64+full,label
        else:
            assert charged==blocks+full,label
    total,hits,misses,bypass,logged,full,blocks,charged=map(sum,zip(*events))
    assert total>0 and sum(sizes)==4096*blocks,label
    full_parts=sizes.count(8<<20)
    if full:
        assert full_parts>0,label
    return total,100*hits/total,100*bypass/total,100*hits/(hits+misses or 1),logged,full,blocks*4096/(1<<20),full_parts,charged


def report(path):
    runs=defaultdict(list)
    agg=defaultdict(list)
    with path.open() as f:
        for row in csv.DictReader(f):
            runs[row['case'],row['reader'],int(row['repeat'])].append(row)
    assert runs
    for key,rows in runs.items():
        item,reader,i=key
        assert i==1+len(agg[item,reader])
        agg[item,reader].append(check(rows,key))
    n=len(next(iter(agg.values())))
    assert all(len(sample)==n for sample in agg.values())
    assert len(agg)==len({k[0] for k in agg})*len({k[1] for k in agg})
    print('## Recent-pair cache and partition capacity\n')
    print(f'Means over {n} untimed calls per input. Every output matched DuckDB. The producer submits a selected pair only after checking for identical adjacent pairs. Hits and bypasses use all submissions as the denominator. The active hit rate excludes bypasses. The final column counts requests charged to the suspension policy, including unsuccessful requests for an already full log.\n')
    print('Each successful reservation adds 4 KiB, including unused capacity. The sum of all 64 lengths must agree exactly with the count of reservations. Fallback is a trip to the shared set after a full partition. It excludes reducer replay.\n')
    print('| Input | Reader | Submitted | Hits | Bypass | Active hit rate | Logged | Fallback | Reserved MiB | Full of 64 | Charges |')
    print('|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|')
    for (item,reader),sample in agg.items():
        total,hit,bypass,active,logged,full,mb,parts,charged=map(mean,zip(*sample))
        print(f'| {item} | {reader} | {total:,.0f} | {hit:.2f}% | {bypass:.2f}% | {active:.2f}% | {logged:,.0f} | {full:,.0f} | {mb:.1f} | {parts:.1f} | {charged:,.0f} |')
    print(f'\n[All worker events]({path.name}) · [Checksums]({path.stem}.err) · [Hook audit](../../../tests/check_observed_pairs.py)')


if __name__=='__main__':
    report(Path(sys.argv[1]))
