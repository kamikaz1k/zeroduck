"""Model a conservative K+1 proof for exact composite frequencies.

Only the first qualifying PLAIN row per 22-bit bucket can be dropped.
Keep every other row exact. A failed proof discards the entire attempt.
"""
from argparse import ArgumentParser
from pathlib import Path
import csv
import sys

import numpy as np
from hash_widths import bucket
from topk_bounds import read, digest, SETS, ROOT, ORDERS
from paired_lists import TRACES, alternate_oracle

SAMPLES={**SETS,'Separate':(15,26,37,48)}
SHAPES=(('OriginalURL','SearchEngineID'),('SearchPhrase','SearchEngineID'),
        ('Title','OS'),('BrowserCountry','OS'),('URL','SearchEngineID'),('Referer','OS'))
# Four cache lines as the primary minimum. Smaller and larger values
# test whether the conclusion depends narrowly on the minimum.
MINIMA=(64,128,256,512)
LIMITS=(1,10,32,63)
NAMES=('sample field column order minimum k rows selected keys groups arena eligible '
       'omitted singles skipped_bytes touched kth next long outcome saved second_pass digest').split()


def prove(leading,lengths,k,minimum,changed):
    """No winner may be short one, even a tie on the boundary requires retry."""
    assert k>=1 and len(leading)==len(lengths)<=k+1
    assert all(a>=b for a,b in zip(leading,leading[1:]))
    assert all(value>0 for value in leading)
    if not changed:
        return 'ordinary'
    if len(leading)<k or leading[k-1]<2:
        return 'low'
    if len(leading)>k and leading[k]+1>=leading[k-1]:
        return 'tie'
    if any(n>=minimum for n in lengths[:k]):
        return 'long'
    return 'proven'


def ordered(c):
    top=np.flatnonzero(c)
    return top[np.argsort(c[top],kind='stable')[::-1]]


def evaluate(events,hashes,reverse,minimum,ks=LIMITS):
    stream=events.first[reverse]
    first=stream[events.length[events.key_ids[stream]]>=minimum]
    ids,indices=np.unique(hashes[events.key_ids[first]],return_index=True)
    assert len(ids)==0 or (ids[0]>=0 and ids[-1]<1<<22)
    suppressed=first[indices]
    held=events.key_ids[suppressed]
    assert len(held)==len(np.unique(held))
    singles=held[events.freq[held]==1]
    avoided=int(events.size[singles].sum())
    pages=len(np.unique(np.append(ids.astype(np.int64)+1,0)//4096)) if len(ids) else 0
    keep=np.ones(len(events.groups),dtype=bool)
    keep[suppressed]=False
    counts=np.bincount(events.groups[keep],minlength=len(events.totals))
    order=ordered(counts)
    assert np.all((events.totals-counts<=1)&(counts<=events.totals))
    assert int((events.totals-counts).sum())==len(held)
    total=int(events.size.sum())
    for k in ks:
        leaders=order[:k+1]
        values=counts[leaders].tolist()
        lengths=events.length[events.group_keys[leaders]].tolist()
        outcome=prove(values,lengths,k,minimum,len(held)>0)
        retry=outcome not in ('ordinary','proven')
        if not retry:
            # Exact count and membership for the entire tie at K, checked
            # separately from the algorithm that chooses whether to retry.
            boundary=values[k-1] if len(values)>=k else 1
            actual=np.flatnonzero(counts>=boundary)
            truth=np.flatnonzero(events.totals>=boundary)
            assert np.array_equal(actual,truth)
            assert np.array_equal(events.totals[truth],counts[actual])
        yield dict(order=reverse,minimum=minimum,k=k,rows=events.rows,selected=len(keep),
                   keys=len(events.keys),groups=len(events.totals),arena=total,
                   eligible=len(first),omitted=len(ids),singles=len(singles),skipped_bytes=avoided,
                   touched=pages*4096,kth=values[k-1] if len(values)>=k else 0,
                   next=values[k] if len(values)>k else 0,
                   long=sum(n>=minimum for n in lengths[:k]),outcome=outcome,
                   saved=avoided-pages*4096-int(retry)*total,
                   second_pass=sum(p[2] for p in events.directory) if retry else 0)


def oracle(paths,field,measure):
    import duckdb
    assert duckdb.__version__=='2.0.1' and (field,measure) in SHAPES
    with duckdb.connect(config={'threads':2,'memory_limit':'1800MB'}) as db:
        return db.execute(f"""SELECT {field} AS k,{measure} AS m,count(*) AS n
            FROM read_parquet(?) WHERE {field}<>''::BLOB
            GROUP BY 1,2 ORDER BY n DESC,k,m NULLS LAST LIMIT 64""",
            [[str(p) for p in paths]]).fetchall()


def collect():
    writer=csv.DictWriter(sys.stdout,fieldnames=NAMES,lineterminator='\n')
    writer.writeheader()
    for sample,ids in SAMPLES.items():
        paths=[ROOT/f'{i}.parquet' for i in ids]
        for field,column in SHAPES:
            answer=oracle(paths,field,column)
            if sample=='Last eight' and field=='OriginalURL':
                assert digest(answer[:10],True)==alternate_oracle(TRACES/'alternate47.log')['check-pages']
            stream=read(paths,field,column).prepare()
            assert stream.rank(stream.totals,64)==answer
            hashes=np.fromiter((bucket(key,'v47') if len(key)>=min(MINIMA) else 0 for key in stream.keys),
                               count=len(stream.keys),dtype=np.int32)
            for direction in ORDERS:
                for minimum in MINIMA:
                    for result in evaluate(stream,hashes,direction,minimum):
                        writer.writerow(dict(sample=sample,field=field,column=column,
                                             digest=digest(answer[:result['k']],True),**result))
            sys.stdout.flush()
            print(sample,field,column,len(stream.keys),digest(answer,True),file=sys.stderr,flush=True)
            del stream,hashes


def report(path):
    rows={}
    with path.open() as f:
        reader=csv.DictReader(f)
        assert reader.fieldnames==NAMES
        for r in reader:
            numbers={k:int(r[k]) for k in NAMES[4:-1] if k!='outcome'}
            ident=(r['sample'],r['field'],r['column'],r['order'],numbers['minimum'],numbers['k'])
            assert ident not in rows
            d=dict(numbers,outcome=r['outcome'],digest=r['digest'])
            rows[ident]=d
            assert d['selected']<=d['rows'] and d['selected']>=d['groups']>=d['keys']>=d['eligible']
            assert 0<=d['singles']<=d['omitted']<=min(d['eligible'],1<<22)
            assert 0<=d['skipped_bytes']<=d['arena'] and 0<=d['touched']<=4096+(4<<20)
            expected=('ordinary' if not d['omitted'] else 'low' if d['kth']<2 else 'tie'
                      if d['kth']<=d['next']+1 else 'long' if d['long'] else 'proven')
            assert d['outcome']==expected
            again=expected not in ('ordinary','proven')
            assert again==(d['second_pass']>0)
            assert d['saved']==d['skipped_bytes']-d['touched']-int(again)*d['arena']
            assert len(d['digest'])==64
    assert len(rows)==len(SAMPLES)*len(SHAPES)*len(ORDERS)*len(MINIMA)*len(LIMITS)
    print('# Can a top K be certified without a page locator?\n')
    print('Offline estimates on six nonempty byte and integer composite rankings. '
          'The reference ranks by descending count and breaks ties by byte key and '
          'signed measure. All 18 sets of 64 winners match DuckDB 2.0.1. Each sample '
          'uses both row orders. Separate shares no shards with the other samples.\n')
    print('Only the first qualifying PLAIN row per low 22-bit v47 hash bucket is '
          'omitted. Count every admitted row exactly, including collisions. '
          'If nothing was omitted, use the usual result. Otherwise keep one extra '
          'contender and require at least K counts above one, no potentially '
          'affected winner and a gap of at least two to the next group. '
          'Every hidden-only group has count one. Any other group can increase by '
          'at most one. These checks preserve all boundary ties. On failure '
          'charge the full retry including the ordinary records and page payloads.\n')
    print('Saved MiB counts avoided records less touched pages in the marker array '
          'and the cost of rebuilding on retry. It omits metadata, cache effects, '
          'slot pages and the extra process. Retry MiB counts the extra compressed '
          'page payloads to decode, even on a cache hit. No elapsed times are inferred.\n')
    print(f'[Raw rows]({path.name}) · [Model](../../vm/rank_proof.py) · [Tests](../../../tests/check_rank_proof.py)\n')
    for sample,ids in SAMPLES.items():
        print(f"## {sample} · shards "+', '.join(map(str,ids))+'\n')
        print('Top ten by minimum key length. Each pair is forward / reverse.\n')
        print('| Key and measure | Minimum | Tenth | Eleventh | Outcome | Saved MiB | Retry MiB |')
        print('|---|---:|---:|---:|---|---:|---:|')
        for field,column in SHAPES:
            for minimum in MINIMA:
                records=[rows[sample,field,column,order,minimum,10] for order in ORDERS]
                assert records[0]['digest']==records[1]['digest']
                def pair(name):
                    return ' / '.join(f"{r[name]/2**20:+.2f}" if name=='saved' else f"{r[name]/2**20:.2f}"
                       if name=='second_pass' else str(r[name]) for r in records)
                print(f"| {field} and {column} | {minimum} | {pair('kth')} | {pair('next')} | "
                      f"{pair('outcome')} | {pair('saved')} | {pair('second_pass')} |")
        print()
    print('## Behavior outside K = 10\n')
    print('| K | Minimum | Ordinary | Proven | Retry | Extra compressed MiB |')
    print('|---:|---:|---:|---:|---:|---:|')
    for k in LIMITS:
        for minimum in MINIMA:
            subset=[r for r in rows.values() if r['k']==k and r['minimum']==minimum]
            ordinary=sum(r['outcome']=='ordinary' for r in subset)
            proven=sum(r['outcome']=='proven' for r in subset)
            print(f"| {k} | {minimum} | {ordinary} | {proven} | {len(subset)-ordinary-proven} | "
                  f"{sum(r['second_pass'] for r in subset)/2**20:,.2f} |")


if __name__=='__main__':
    assert __debug__
    parser=ArgumentParser()
    parser.add_argument('--report',type=Path)
    args=parser.parse_args()
    if args.report:
        report(args.report)
    else:
        collect()
