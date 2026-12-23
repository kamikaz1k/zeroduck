"""Explain sensitivity of a fixed two-engine panel without excluding any calls."""
from argparse import ArgumentParser
from collections import defaultdict
import csv
from hashlib import sha256
from pathlib import Path
from statistics import median, quantiles

from goal_audit import read_panel
from goal_io import usage
from goal_report import EXPANDED, SUITE


def section(stem, reader, bindir):
    paths=[stem.with_name(stem.name+'-'+letter+'.csv') for letter in 'ab']
    host=stem.with_name(stem.name+'-load.csv')
    with host.open() as f:
        trace=list(csv.DictReader(f))
    assert trace and {item['order'] for item in trace}=={'a','b'}
    seen=None
    outputs={}
    samples=defaultdict(list)
    for reverse,path in enumerate(paths):
        cases,width,rounds,values,digests,hashes=read_panel(path,reader,reverse)
        assert width==2 and tuple(cases) in (tuple(EXPANDED),tuple(SUITE))
        assert seen is None or seen==(cases,rounds,digests,hashes)
        seen=cases,rounds,digests,hashes
        assert hashes[0]==hashes[2]
        for i,key in ((0,reader),(1,'duckdb'),(3,'monotonic')):
            assert hashes[i]==sha256((bindir/key).read_bytes()).hexdigest()
        outputs.update(digests)
        calls=defaultdict(dict)
        for row in usage(path):
            pair=calls[row['case'],int(row['round'])]
            assert row['engine'] not in pair
            pair[row['engine']]={k:int(row[k]) for k in
                ('us','cpu_us','position','read_bytes','major','throttled_us')}
        for case in cases:
            for index,(ms,duck,_) in enumerate(values[case],1):
                record=calls[case,index]
                z,d=record['table'],record['duck']
                assert z['us']/1000==ms and d['us']/1000==duck and min(ms,duck)>0
                assert {z['position'],d['position']}=={0,1}
                assert min(z['read_bytes'],d['read_bytes'])>=0
                samples[case].append((z,d))

    def speed(rows):
        if not rows:
            return '—'
        return f"{median(d['us']/z['us'] for z,d in rows):.2f}×"

    def quartile(rows,index):
        series=[r[index]['us']/1000 for r in rows]
        lo,mid,hi=quantiles(series,method='inclusive')
        return f'{mid:,.1f} ({lo:,.1f}–{hi:,.1f})'

    def counts(rows):
        return [sum(int(z['read_bytes']>0)*2+int(d['read_bytes']>0)==i
                    for z,d in rows) for i in range(4)]

    print('### '+stem.name+'\n')
    for order in 'ab':
        block=[r for r in trace if r['order']==order]
        assert block[0]['point']=='start' and block[-1]['point']=='finish'
        vals=[float(r['load_1m']) for r in block]
        print(f"* Order {order.upper()} · {rounds} measured pairs per case · "
              f"one-minute host load {min(vals):.1f}–{max(vals):.1f}")
    print('\n| Case | All pairs | Neither read | DuckDB read | ZeroLang read | Both read | Neither read, ratio | At least one read, ratio |')
    print('|---|---:|---:|---:|---:|---:|---:|---:|')
    for case,rows in samples.items():
        assert len(rows)==2*rounds
        none,db,zero,both=counts(rows)
        quiet=[(z,d) for z,d in rows if not z['read_bytes'] and not d['read_bytes']]
        reads=[(z,d) for z,d in rows if z['read_bytes'] or d['read_bytes']]
        assert none==len(quiet) and db+zero+both==len(reads)
        print(f'| {EXPANDED[case]} | {speed(rows)} | {none} | {db} | {zero} | {both} | '
              f'{speed(quiet)} | {speed(reads)} |')
    print('\n| Case | ZeroLang median (middle half) | DuckDB median (middle half) | '
          'ZeroLang first | DuckDB first | Order A | Order B |')
    print('|---|---:|---:|---:|---:|---:|---:|')
    for case,rows in samples.items():
        slices=[[r for r in rows if r[i]['position']==0] for i in range(2)]
        assert all(len(s)==rounds for s in slices)
        print(f'| {EXPANDED[case]} | {quartile(rows,0)} | {quartile(rows,1)} | '
              f'{speed(slices[0])} | {speed(slices[1])} | '
              f'{speed(rows[:rounds])} | {speed(rows[rounds:])} |')
    print('\n'+' · '.join(f'[{p.stem}]({p.name})' for p in
          (host,*paths,*(p.with_name(p.stem+'-stats.csv') for p in paths)))+'\n')
    return outputs


def report(reader, stems, bindir=Path('.build/runtime-bin')):
    assert __debug__ and len(set(stems))==len(stems)
    assert len({s.resolve().parent for s in stems})==1
    print(f'## Variation across paired {reader} and DuckDB runs\n')
    print('All pairs remain in each published result. This diagnostic shows how measured '
          'speedups vary with guest I/O, position in a pair and query order. Each ratio is '
          'the median paired DuckDB time divided by ZeroLang time. Times are in milliseconds. '
          'The ranges are inclusive quartiles.\n')
    print('The four count columns split pairs by positive changes in guest cgroup read bytes. '
          'The engine columns count reads by that engine alone. Host paging and caching are '
          'outside these counters. A run with no recorded guest read may still stall. '
          'The subsets can be very small and are observational. They cannot isolate the '
          'effect of a disk read. A dash means the subset is empty.\n')
    seen={}
    for stem in stems:
        for k,v in section(stem,reader,bindir).items():
            assert seen.setdefault(k,v)==v


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('reader')
    parser.add_argument('stems',nargs='+',type=Path)
    args=parser.parse_args()
    report(args.reader,args.stems)
