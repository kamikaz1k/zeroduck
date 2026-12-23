"""Compare passes following DuckDB and following another reader without changing scores."""
from collections import defaultdict
import csv
from pathlib import Path
from statistics import median
import sys

from hint_effect import sets
from matched_effects import verified
from paired_lists import EXPANDED, TRACES
from reach_report import collect


def batches(tag):
    reader,keys,passes=verified(tag)
    assert keys==list(EXPANDED)
    n=len(passes)//2
    assert n%6==0 and 2*n==len(passes)
    labels={'table':'v47',reader:'Trial','duck':'DuckDB'}
    seen=defaultdict(list)
    for side_idx,side in enumerate('ab'):
        with (TRACES/f'{tag}-{side}.csv').open() as f:
            rows=list(csv.DictReader(f))
        assert len(rows)==(n+1)*3*len(keys)
        previous=None
        blocks=defaultdict(list)
        for index in range((n+1)*3):
            group=rows[index*len(keys):(index+1)*len(keys)]
            engine=group[0]['engine']
            number,seat=divmod(index,3)
            assert [r['case'] for r in group]==keys[::1-2*side_idx]
            assert all((int(r['round']),int(r['position']),r['engine'])==(number,seat,engine)
                       for r in group)
            if number:
                values=passes[side_idx*n+number-1]
                for r in group:
                    assert values[engine,r['case']][0]==int(r['us'])
                transition=labels[engine],labels[previous]
                assert previous!=engine
                blocks[(number-1)//6].append(transition)
                seen[transition].append({k:values[engine,k] for k in keys})
            previous=engine
        assert len(blocks)==n//6
        for seq in blocks.values():
            assert len(seq)==18 and len(set(seq))==6 and all(seq.count(e)==3 for e in seq)
    assert len(seen)==6 and all(len(runs)==n for runs in seen.values())
    return reader,seen


def group_stats(rows,keys):
    values=[[sum(r[k][i] for k in keys) for r in rows] for i in range(3)]
    assert all(x>0 for x in values[0])
    ms,cpu,io=map(median,values)
    return ms/1000,cpu/1000,io/2**20


def report(tags):
    paths=sets(collect('paths48',True))
    print('# Which engine ran immediately before a full list?\n')
    print('Every six-round block contains three of each ordered transition between '
          'different readers. This includes transitions between rounds, starting with '
          'the end of warmup. Medians below use the full measured pass or the '
          'indicated subset from it. Each engine reads all 18 filesets in sequence. '
          'The preceding engine refers to the whole list, including for the subsets.\n')
    print('The two columns on each side summarize disjoint observations. The ratio '
          'divides the two median elapsed times. It is a diagnostic for carryover. '
          'It does not adjust any score. Guest counters include other guest activity '
          'and may reflect cached reads on the host. Exposure uses the '
          '[untimed route checks](paths48.md) for the combined reader. The same '
          'six changed and twelve unchanged queries are used for the copy.\n')
    combined=defaultdict(lambda:defaultdict(list))
    for tag in tags:
        reader,seen=batches(tag)
        for key,series in seen.items():
            combined[reader][key].extend(series)
        print(f'[{tag}]({tag}.md) · {reader} · {len(next(iter(seen.values())))} per transition  ')
    print()
    for reader,seen in combined.items():
        n=len(next(iter(seen.values())))
        print(f'## {reader} · {n} lists per transition\n')
        print('| Queries | Engine | Previous A / B | Wall ms A / B | CPU ms A / B | Guest MiB A / B | Wall A / B |')
        print('|---|---|---|---:|---:|---:|---:|')
        for label,queries in [('All',paths['All']),('Changed',paths['Changed']),
                              ('Unchanged',paths['Untouched']),('Q21',['google100']),
                              ('Q9',['report-Q9-100']),('Q6',['phrases100']),('Q13',['top100'])]:
            for engine,left,right in (('v47','DuckDB','Trial'),('Trial','DuckDB','v47'),
                                      ('DuckDB','v47','Trial')):
                x=group_stats(seen[engine,left],queries)
                y=group_stats(seen[engine,right],queries)
                entries=' | '.join(f'{a:,.1f} / {b:,.1f}' for a,b in zip(x,y,strict=True))
                print(f'| {label} | {engine} | {left} / {right} | {entries} | {x[0]/y[0]:.3f}× |')
        print()
        print('### Same preceding engine or same type of reader\n')
        print('These are ratios of group medians. Rows include equal numbers of both transitions. '
              'The final column compares v47 after the trial with the trial after v47.\n')
        print('| Queries | v47 / trial after DuckDB | v47 / trial after the other reader |')
        print('|---|---:|---:|')
        for label,queries in list(paths.items())[:3]+[('Q21',['google100']),('Q9',['report-Q9-100']),
                                                     ('Q6',['phrases100']),('Q13',['top100'])]:
            def wall(key,prior):
                return group_stats(seen[key,prior],queries)[0]
            a=wall('v47','DuckDB')/wall('Trial','DuckDB')
            b=wall('v47','Trial')/wall('Trial','v47')
            print(f'| {label} | {a:.3f}× | {b:.3f}× |')
        print()


if __name__=='__main__':
    tags=sys.argv[1:]
    assert __debug__ and tags and len(set(tags))==len(tags)
    report(tags)
