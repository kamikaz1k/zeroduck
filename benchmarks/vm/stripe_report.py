"""Compare the first lookup and tag on exactly the same keys as fold_report."""
from collections import Counter
import csv
from pathlib import Path
import sys

import numpy as np

from fold_report import LENGTHS
from stripe_data import reference


def byte_table(polynomial):
    values=np.arange(256,dtype='<u4')
    for _ in range(8):
        values=(values>>1)^((values&1)*np.uint32(polynomial))
    return values


IEEE=byte_table(0xedb88320)
CASTAGNOLI=byte_table(0x82f63b78)


def slots(keys):
    # Rows of this array are byte positions. A column is one key.
    size,n=keys.shape
    a=np.full(n,size,dtype='<u4')
    b=np.full(n,0x9e3779b1,dtype='<u4')
    for i in (*range(0,size-16,16),size-16):
        for j in range(i,i+8):
            a=(a>>8)^IEEE[(a^keys[j])&255]
            b=(b>>8)^CASTAGNOLI[(b^keys[j+8])&255]
    for column in (0,1,17,n//2,n-1):
        expected=reference(keys[:,column].tobytes())
        assert (int(b[column])<<32)|int(a[column]^b[column])==expected
    return a^b


def cases(n=4096):
    for length in LENGTHS:
        fixed=(np.arange(length,dtype='<u8')*139+7).astype('u1')
        keys=np.repeat(fixed[:,None],n,axis=1)
        values=np.arange(n,dtype='<u2').view('u1').reshape(n,2).T
        for width,parts in ((2,[0,1]),(4,[0,1]*2),(8,[0,1,1,0,1,0,0,1])):
            for offset in range(length-width+1):
                for order in ('little','big'):
                    seq=parts if order=='little' else parts[::-1]
                    keys[offset:offset+width]=values[seq]
                    words=slots(keys)
                    loc=words&0x3fffff
                    tagged=words&0x7ffffff
                    counts=np.unique(loc,return_counts=True)[1]
                    yield dict(length=length,width=width,order=order,offset=offset,
                               reader='stripe-dual',keys=n,buckets=len(counts),
                               peak=int(counts.max()),tags=len(np.unique(tagged)))
                keys[offset:offset+width]=fixed[offset:offset+width,None]
            assert np.all(keys==fixed[:,None])


def run(path,previous):
    rows=list(cases())
    def index(r):
        return int(r['length']),int(r['width']),r['order'],int(r['offset']),int(r['keys'])
    with previous.open() as f:
        before=[r for r in csv.DictReader(f) if r['reader'] in ('v47','fold-long')]
    assert len(before)==2*len(rows)==13732
    assert Counter(map(index,before))==Counter({index(r):2 for r in rows})
    with path.open('w') as f:
        out=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        out.writeheader()
        out.writerows(rows)
    print('# First slot after two checksum lanes\n')
    print('For each set of 4,096 different byte keys the hardware path takes the '
          'first eight bytes in every block through CRC32 and the second through '
          'CRC32C. The low 22 bits of their XOR choose a starting slot. Five '
          'further bits and the length supply a tag. These checks use structured '
          'counters and repeated blocks in both byte orders across 19 lengths. '
          'Both proposed loop schedules have identical output. See the '
          '[original test](fold48-buckets.md) for the two scalar controls.\n')
    print('| Changed bytes | Reader | Cases | Fewest slots in use | Largest load in one slot | Cases above four |')
    print('|---:|---|---:|---:|---:|---:|')
    for width in (2,4,8):
        for reader in ('v47','fold-long','stripe-dual'):
            group=[r for r in rows+before if int(r['width'])==width and r['reader']==reader]
            print(f"| {width} | {reader} | {len(group):,} | {min(int(r['buckets']) for r in group):,} | "
                  f"{max(int(r['peak']) for r in group):,} | {sum(int(r['peak'])>4 for r in group):,} |")
    print(f"\nAfter including the tag, {sum(r['tags']<r['keys'] for r in rows):,} of "
          f"{len(rows):,} checksum cases still have at least one duplicate "
          "slot and tag combination. A match always requires complete byte "
          "equality. This distribution test does not measure elapsed time.\n")
    print(f'[All positions]({path.name}) · [Independent calculations](../../vm/stripe_report.py) '
          '· [Packed checks](../../../tests/check_stripe.py)')


if __name__=='__main__':
    assert __debug__
    run(*map(Path,sys.argv[1:]))
