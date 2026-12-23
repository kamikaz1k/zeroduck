"""Audit the scratch snapshot and bound coverage of fixed-size reusable slices."""
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import mean
import sys

from goal_report import EXPANDED,load
from paired_lists import ALTERNATE,alternate_oracle
from workload_sweep import BIN, DUCK, REFERENCE, TIMER, TRACES, V47

RANGES = (0, 16, 32, 160, 288, 416, 544, 592, 656)
DISPLAY = ('0–16', '16–32', '32–160', '160–288', '288–416', '416–544', '544–592', '592–656')
QUERIES = {**EXPANDED, **ALTERNATE}


def collect(path, repeats, keys):
    _,ref,sign=load(REFERENCE,'table',True)
    assert sign==(V47,DUCK,V47,TIMER)
    ref={**ref, **alternate_oracle(TRACES/'alternate47.log')}
    with path.with_suffix('.err').open() as handle:
        log=[line.split() for line in handle]
    assert len(log)==2+len(keys)
    assert log[0][0]==sha256((BIN/'channel-areas').read_bytes()).hexdigest()
    assert Path(log[0][1]).name=='channel-areas' and log[1]==[DUCK,'./duckdb']
    assert log[2:]==[[key,ref[key],'-'] for key in keys]
    with path.open() as handle:
        records=csv.DictReader(handle)
        assert records.fieldnames=='case trial mapping offset_mib pages high_page'.split()
        return verified(records, repeats, keys)


def verified(rows,repeats,keys):
    runs={}
    seen=None
    last=(0,0)
    for row in rows:
        pair=(row['case'],int(row['trial']))
        ix,offset,n,high=[int(row[k]) for k in ('mapping','offset_mib','pages','high_page')]
        if ix==0:
            assert pair not in runs and offset==high==0 and 0<=n<=32768
            runs[pair]=[{} for i in range(n)]
            seen=pair
            last=(0,0)
            continue
        assert pair==seen and 0<ix<=len(runs[pair]) and 0<=offset<656
        assert (ix,offset)>last and 1<=n<=high<=256
        runs[pair][ix-1][offset]=n
        last=(ix,offset)
    assert list(runs)==[(q,r) for q in keys for r in range(1,repeats+1)]
    assert any(runs.values())
    return {q:[runs[q,r] for r in range(1,repeats+1)] for q in keys}


def pages(record,lo=0,hi=656):
    return sum(v for worker in record for i,v in worker.items() if lo<=i<hi)


def cover(data,keys,bases,width):
    # Worker numbers are in reverse registration order, not stable core IDs.
    # Reverse the list to compare the first eight reservations on successive queries.
    totals=[]
    for r in range(len(data[keys[0]])):
        previous={}
        retained=possible=0
        for name in keys:
            workers=data[name][r][::-1][:8]
            current={(w,i):n for w,bins in enumerate(workers) for i,n in bins.items()
                     if any(begin<=i<begin+width for begin in bases)}
            retained+=sum(current.values())
            possible+=sum(min(n,previous.get(loc,0)) for loc,n in current.items())
            previous=current
        totals.append((retained/256,possible/256))
    return tuple(map(mean,zip(*totals,strict=True)))


def report(path,repeats,queries=QUERIES):
    data=collect(path,repeats,list(queries))
    print('# Worker scratch at the end of a successful request\n')
    print(f'Run separately from timing, {repeats} times per query. Results are compared '
          'to the corresponding DuckDB answers. Each cell is the mean resident MiB '
          'in the indicated region across all surviving worker mappings at that point. '
          'A zero can mean that a separate worker process has already exited. '
          'Each request has a new address space. Only the 656 MiB worker mappings '
          'remaining in the coordinator are included. Helpers with their own guarded '
          'mapping and the shared key and pair records are excluded. These are '
          'snapshots of page residency. They do not measure execution time, writes '
          'or page faults. [Linux mincore](https://man7.org/linux/man-pages/man2/mincore.2.html) · '
          f'[One MiB bins]({path.name}) · [Result checks]({path.stem}.err)\n')
    print('| Query | Maps | Total | '+' | '.join(DISPLAY)+' |')
    print('|---|'+'---:|'*(2+len(DISPLAY)))
    sums={}
    for query,label in queries.items():
        records=data[query]
        totals=[mean(pages(v,a,b) for v in records)/256 for a,b in zip(RANGES,RANGES[1:])]
        sums[query]=sum(totals)
        assert sums[query]==mean(map(pages,records))/256
        print(f'| {label} | {mean(map(len,records)):.1f} | {sums[query]:.2f} | '+
              ' | '.join(f'{n:.2f}' for n in totals)+' |')
    print('\n## Potential reuse between consecutive requests\n')
    print('Each candidate keeps the first N MiB at each listed offset for up to '
          'eight private workers. The resident total includes every query once. '
          'Coverage counts all resident pages in those ranges. Possible overlap '
          'uses the lesser of the two resident counts in each MiB for the same '
          'allocation ordinal across neighboring queries. This upper bound assumes '
          'those pages coincide. The first request starts fresh. The totals have '
          'no wraparound from last to first. They do not establish that any '
          'retained byte can safely be reused.\n')
    print('| Workload | Offsets in MiB | N | Budget MiB | Resident MiB | Covered MiB | Possible overlap MiB | Fraction |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for title,suite in [('Expanded 18',EXPANDED),('Other 14',ALTERNATE)]:
        if not set(suite)<=set(data):
            continue
        keys=list(suite)
        total=sum(sums[k] for k in keys)
        for bases in ((160,), (32,160,288), (32,160,288,416,592), (0,16,32,160,288,416,592)):
            for width in (1,4,8):
                all_ranges,overlap=cover(data,keys,bases,width)
                assert 0<=overlap<=all_ranges<=total
                print(f'| {title} | {", ".join(map(str,bases))} | {width} | {8*len(bases)*width} | '
                      f'{total:.2f} | {all_ranges:.2f} | {overlap:.2f} | {overlap/total:.1%} |')


if __name__=='__main__':
    assert __debug__
    report(TRACES/(sys.argv[1]+'.csv'),int(sys.argv[2]),
           {k:QUERIES[k] for k in sys.argv[3:]} if sys.argv[3:] else QUERIES)
