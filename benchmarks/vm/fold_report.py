"""Compare first probe locations on structured binary keys in three packed readers."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

from hash_widths import MASK, MUL, bucket

READERS = ('v47','fold-long','fold-wide')
LENGTHS = (16,17,23,24,29,31,32,33,47,48,49,63,64,65,95,96,97,128,257)


def scalar(key, mid, final):
    # A separate implementation, including the overlapping final block.
    end=len(key)
    h=end
    i=0
    while True:
        a=int.from_bytes(key[i:i+8],'little')
        b=int.from_bytes(key[i+8:i+16],'little')
        h=(((h+a)^((b>>23)|(b<<41)))*MUL)&MASK
        h^=h>>mid
        if i+16==end:
            return (h^(h>>final))&0x3fffff
        i=min(end-16,i+16)


def indexes(keys):
    n,size=keys.shape
    assert size>=16
    a=np.full(n,size,dtype='<u8')
    b=a.copy()
    for offset in (*range(0,size-16,16),size-16):
        lo,hi=keys[:,offset:offset+16].copy().view('<u8').T
        rotated=(hi>>23)|(hi<<41)
        a=((a+lo)^rotated)*np.uint64(MUL)
        b=((b+lo)^rotated)*np.uint64(MUL)
        a^=a>>29
        b^=b>>32
    results=[(h^(h>>shift))&0x3fffff for h,shift in ((a,8),(a,16),(b,16))]
    for idx in (0,1,n//2,n-1):
        key=keys[idx].tobytes()
        assert results[0][idx]==bucket(key,'gate-narrow')==scalar(key,29,8)
        assert results[1][idx]==scalar(key,29,16)
        assert results[2][idx]==scalar(key,32,16)
    return results


def collect(lengths=LENGTHS,n=4096):
    for length in lengths:
        base=(np.arange(length,dtype='<u8')*139+7).astype('u1')
        keys=np.broadcast_to(base,(n,length)).copy()
        for width in (2,4,8):
            values=np.arange(n,dtype=f'<u{width}').view('u1').reshape(n,width)
            # Include sequences, high-bit changes and repeated byte patterns.
            if width==4:
                values=values[:,[0,1,0,1]]
            if width==8:
                values=values[:,[0,1,1,0,1,0,0,1]]
            assert not np.array_equal(values,values[:,::-1])
            for offset in range(length-width+1):
                for order in ('little','big'):
                    keys[:,offset:offset+width]=values if order=='little' else values[:,::-1]
                    for reader,ix in zip(READERS,indexes(keys),strict=True):
                        counts=np.unique(ix,return_counts=True)[1]
                        yield dict(length=length,width=width,order=order,offset=offset,
                                    reader=reader,keys=n,buckets=len(counts),peak=int(counts.max()))
                keys[:,offset:offset+width]=base[offset:offset+width]
            assert np.all(keys==base)


def report(dest,previous):
    rows=list(collect())
    # Exact agreement with the earlier independent sweep at every common position.
    v47={(r['length'],r['order'],r['offset']):(r['buckets'],r['peak'])
         for r in rows if r['reader']=='v47' and r['width']==2}
    with previous.open() as f:
        checked=0
        for r in csv.DictReader(f):
            if r['reader']=='v47':
                assert v47[int(r['length']),r['order'],int(r['offset'])]==(
                    int(r['buckets']),int(r['peak']))
                checked+=1
    assert checked==2244
    with dest.open('w') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    print('# Initial byte-key probe positions\n')
    print('Each case places 4,096 distinct two-byte counters in an otherwise common '
          'key. The four-byte test repeats the counter. The eight-byte test combines '
          'both orders twice. Every fitting position at 19 lengths from 16 through '
          '257 bytes is included in both byte orders. A bucket is the first slot a '
          'key would check. The readers still compare complete values.\n')
    print('The long-key branch control has the same result as v47. The next reader '
          'changes the final shift from 8 to 16. The last also changes the block '
          'shift from 29 to 32. The two-byte baseline agrees with the '
          f'[previous study](lanes48-buckets.md) in all {checked:,} shared cases.\n')
    print('| Bytes | Reader | Cases | Minimum occupied | Peak per slot | Cases over four in a slot |')
    print('|---:|---|---:|---:|---:|---:|')
    for width in (2,4,8):
        for name in READERS:
            group=[r for r in rows if r['width']==width and r['reader']==name]
            print(f"| {width} | {name} | {len(group):,} | {min(r['buckets'] for r in group):,} | "
                  f"{max(r['peak'] for r in group):,} | {sum(r['peak']>4 for r in group):,} |")
    print('\n## All two-byte positions by key size\n')
    print('| Key bytes | Minimum v47 | Minimum long | Minimum wide | Peak v47 | Peak long | Peak wide |')
    print('|---:|---:|---:|---:|---:|---:|---:|')
    stats=Counter()
    for length in LENGTHS:
        groups=[[r for r in rows if r['width']==2 and r['length']==length and r['reader']==name]
                for name in READERS]
        assert all(len(group)==(length-1)*2 for group in groups)
        for group in groups:
            stats[group[0]['reader']]+=len(group)
        print(f'| {length} | '+' | '.join(
            [str(min(r['buckets'] for r in group)) for group in groups]+
            [str(max(r['peak'] for r in group)) for group in groups])+' |')
    assert len(set(stats.values()))==1
    print(f'\n[All measurements]({dest.name}) · [Independent calculation](../../vm/fold_report.py) '
          '· [Instruction checks](../../../tests/check_fold.py)')


if __name__=='__main__':
    report(Path(sys.argv[1]),Path(sys.argv[2]))
