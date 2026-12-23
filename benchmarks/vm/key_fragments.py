"""Bound storage savings for earlier, distinct byte keys using fixed fragments."""
from collections import Counter
import csv
from pathlib import Path
import sys

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

from adjacent_keys import ROOT

SHARDS=(0,50,92,99)
FIELDS=('SearchPhrase','OriginalURL','Title','URL','Referer')
WIDTHS=(8,16,32,64,128,256)
SIDE=('prefix','suffix')
COLUMNS='eligible adjacent earlier adjacent_bytes earlier_bytes'.split()


def stride(n):
    return (max(12,n)+27)&~7


def sizes(keys):
    n=pc.max_element_wise(pc.binary_length(keys),pa.scalar(12,type=pa.int32()))
    return pc.sum(pc.bit_wise_and(pc.add(n,27),-8)).as_py() or 0


def amount(mask):
    return pc.sum(mask).as_py() or 0


def fragments(keys):
    # Every duplicate fragment beyond the first could in principle use
    # a reference. The previous-key bound tests actual neighbors in the
    # distinct stream, retaining short keys between two longer values.
    assert keys.null_count==0
    lengths=pc.binary_length(keys)
    for width in WIDTHS:
        live=pc.greater_equal(lengths,width)
        n=amount(live)
        for edge in SIDE:
            if n:
                part=(pc.binary_slice(keys,start=0,stop=width) if edge=='prefix'
                      else pc.binary_slice(keys,start=-width))
                unique=pc.count_distinct(pc.filter(part,live)).as_py()
                adjacent=amount(pc.and_(pc.equal(part.slice(1),part.slice(0,len(part)-1)),
                                        live.slice(1)))
                del part
            else:
                unique=adjacent=0
            earlier=n-unique
            assert 0<=adjacent<=earlier<=n
            cost=width-8
            yield dict(width=width,edge=edge,eligible=n,adjacent=adjacent,earlier=earlier,
                       adjacent_bytes=cost*adjacent,earlier_bytes=cost*earlier)


def verify():
    for w in WIDTHS:
        # Adding multiples of eight preserves alignment. Once n is
        # at least w, the minimum stride gives the same difference.
        for n in [*range(w,w+48),65535,65536,1048576]:
            assert stride(n)-stride(n-w+8)==w-8
    both=b'\0\xff'*128
    for values in [[],[b''],[b'a'],
                   [both,both+b'1',b'x',both+b'2',b'3'+both,b'4'+both],
                   [b'w'*n for n in range(1,272)],
                   [(b'a' if i%2 else b'\xff')*32+i.to_bytes(2,'little')+b'c'*63 for i in range(71)]]:
        keys=pa.array(values,type=pa.binary())
        assert sizes(keys)==sum(map(stride,map(len,values)))
        for row in fragments(keys):
            w=row['width']
            seen=set()
            prev=None
            test=Counter()
            for k in values:
                if len(k)<w:
                    prev=None
                    continue
                part=k[:w] if row['edge']=='prefix' else k[-w:]
                test['eligible']+=1
                for name,use in (('adjacent',part==prev),('earlier',part in seen)):
                    if use:
                        test[name]+=1
                        test[name+'_bytes']+=stride(len(k))-stride(len(k)-w+8)
                seen.add(part)
                prev=part
            assert all(row[name]==test[name] for name in COLUMNS)


def study():
    for shard in SHARDS:
        source=pq.ParquetFile(ROOT/f'{shard}.parquet')
        for field in FIELDS:
            data=source.read(columns=[field],use_threads=False)[field]
            assert len(data)==source.metadata.num_rows
            keys=pc.unique(pc.cast(data,pa.binary()))
            del data
            keys=pc.filter(keys,pc.not_equal(keys,b''))
            assert keys.null_count==0 and len(keys)>0
            arena=sizes(keys)
            assert arena>=32*len(keys)
            for row in fragments(keys):
                yield dict(field=field,shard=shard,rows=source.metadata.num_rows,
                           distinct=len(keys),arena=arena,**row)
            del keys
            pa.default_memory_pool().release_unused()


def table(rows):
    print('# Sharing a fragment of a distinct byte key\n')
    print('Separate scans of ClickBench shards 0, 50, 92 and 99. Each scan takes '
          'distinct, nonempty, non-null byte keys in first-occurrence order. The '
          'current stride is the larger of 32 and the header plus payload rounded up '
          'to eight bytes. A reference costs eight bytes inside that stride. No cost '
          'is charged for finding a match, tracking shared fragments, following a '
          'reference or comparing a key. Savings are optimistic storage estimates, '
          'not measured query speeds. The comparison excludes the fixed index, '
          'unfilled allocation tails and the rest of the query.\n')
    print('Each row uses one fragment size on one side of the key. A preceding key '
          'can supply a match only if it directly precedes this key in the distinct '
          'stream. Any earlier key assumes free access to all previous keys in '
          'the same shard. Multiworker insertion order can change adjacency. '
          'The flexible estimate uses the largest matching width per key on that '
          'side, with no extra tag cost. Matching sets are nested, so only the '
          'incremental savings at each larger width are added.\n')
    print('| Field | Side | Distinct keys | Arena MiB | Best fixed previous | Best fixed earlier | Flexible previous | Flexible earlier |')
    print('|---|---|---:|---:|---:|---:|---:|---:|')
    for field in FIELDS:
        for edge in SIDE:
            sums=[]
            for w in WIDTHS:
                group=[r for r in rows if (r['field'],r['edge'],r['width'])==(field,edge,w)]
                assert tuple(r['shard'] for r in group)==SHARDS
                sums.append({k:sum(r[k] for r in group) for k in ('distinct','arena',*COLUMNS)})
            arena=sums[0]['arena']
            fields=[]
            flexible=[]
            for op in ('adjacent','earlier'):
                gain,w=max((s[op+'_bytes'],-width) for s,width in zip(sums,WIDTHS,strict=True))
                fields.append(f'{gain/arena:.2%} at {-w} B')
                assert all(a[op]>=b[op] for a,b in zip(sums,sums[1:]))
                total=sum(s[op]*(width-prev) for s,width,prev in
                          zip(sums[1:],WIDTHS[1:],WIDTHS[:-1],strict=True))
                assert gain<=total<arena
                flexible.append(f'{total/arena:.2%}')
            print(f"| {field} | {edge} | {sums[0]['distinct']:,} | {arena/2**20:.1f} | "
                  +' | '.join(fields+flexible)+' |')
    print('\n[Per-shard data](fragments48.csv) · [Method and scalar checks](../../vm/key_fragments.py)')


if __name__=='__main__':
    assert __debug__
    verify()
    if sys.argv[1:]!=['--check']:
        rows=list(study())
        assert len(rows)==len(FIELDS)*len(SHARDS)*len(SIDE)*len(WIDTHS)
        with Path(sys.argv[1]).open('w') as f:
            out=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
            out.writeheader()
            out.writerows(rows)
        table(rows)
