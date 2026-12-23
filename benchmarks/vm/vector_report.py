"""Test placement for every eligible byte position on the structured key panel."""
import csv
from pathlib import Path
import sys
import numpy as np

from fold_report import LENGTHS
from vector_data import MUL,reference


def vector(keys, separate=False):
    n,size=keys.shape
    assert size>=32
    a=np.full((n,4),size,dtype='<u4')
    b=np.full((n,4),MUL,dtype='<u4')
    for start in (*range(0,size-32,32),size-32):
        x=keys[:,start:start+32].copy().view('<u4')
        a=(a^x[:,:4])*np.uint32(MUL)
        b=(b+x[:,4:])*np.uint32(MUL)
        a=np.roll(a.view('u1'),-7,axis=1).view('<u4')
        b=np.roll(b.view('u1'),-11,axis=1).view('<u4')
    h=np.full(n,size,dtype='<u8')
    for block in ((a,b) if separate else (a^b,)):
        low,high=block.view('<u8').T
        h=((low+h)^((high>>23)|(high<<41)))*np.uint64(MUL)
        h^=h>>29
    h^=h>>8
    for i in (0,1,n//2,n-1):
        assert int(h[i])==reference(keys[i].tobytes(),separate)
    return h


def cases(n=4096,separate=False):
    for length in LENGTHS:
        if length<32:
            continue
        fixed=(np.arange(length,dtype='<u8')*139+7).astype('u1')
        keys=np.broadcast_to(fixed,(n,length)).copy()
        parts=np.arange(n,dtype='<u2').view('u1').reshape(n,2)
        for width,lanes in ((2,[0,1]),(4,[0,1,0,1]),(8,[0,1,1,0,1,0,0,1])):
            for pos in range(length-width+1):
                for order in ('little','big'):
                    keys[:,pos:pos+width]=parts[:,lanes if order=='little' else lanes[::-1]]
                    h=vector(keys,separate)
                    counts=np.unique(h&0x3fffff,return_counts=True)[1]
                    yield dict(length=length,width=width,order=order,offset=pos,
                               reader='twin-wide' if separate else 'vector-wide',keys=n,buckets=len(counts),
                               peak=int(counts.max()),tags=len(np.unique(h&0x7ffffff)),
                               hashes=len(np.unique(h)))
                keys[:,pos:pos+width]=fixed[pos:pos+width]
            assert np.all(keys==fixed)


def report(dest,scalar,hardware):
    trial=list(cases())
    data={'vector-wide':trial}
    def ids(rows):
        return [(int(r['length']),int(r['width']),r['order'],int(r['offset']),int(r['keys'])) for r in rows]
    for name,path in [('v47',scalar),('stripe-dual',hardware)]:
        with path.open() as f:
            rows=[r for r in csv.DictReader(f) if r['reader']==name and int(r['length'])>=32]
        assert ids(rows)==ids(trial)
        data[name]=rows
    with dest.open('w') as f:
        tab=csv.DictWriter(f,trial[0].keys(),lineterminator='\n')
        tab.writeheader()
        tab.writerows(trial)
    print('# First slots with two vector accumulators\n')
    print('Every eligible byte position varies across 4,096 keys. Each row below '
          'summarizes the worst positions and orders across three mutation widths. '
          'A full comparison still follows a matching slot tag. This study checks '
          'distribution independently of query time.\n')
    print('| Starting length | Reader | Tests | Fewest slots | Peak | Above four |')
    print('|---:|---|---:|---:|---:|---:|')
    for length in (32,64,128):
        for name in ('v47','stripe-dual','vector-wide'):
            rows=[r for r in data[name] if int(r['length'])>=length]
            print(f"| {length} | {name} | {len(rows):,} | {min(int(r['buckets']) for r in rows):,} | "
                  f"{max(int(r['peak']) for r in rows)} | {sum(int(r['peak'])>4 for r in rows):,} |")
    print(f"\nAcross {len(trial):,} inputs, {sum(r['tags']!=r['keys'] for r in trial):,} "
          "had a repeated vector slot and tag pair. "
          f"{sum(r['hashes']!=r['keys'] for r in trial):,} had a duplicate full vector hash.\n")
    print(f'[{dest.name}]({dest.name}) · [Independent oracle](../../vm/vector_data.py) · '
          '[Distribution test](../../vm/vector_report.py)')


if __name__=='__main__':
    report(*(Path(s) for s in sys.argv[1:]))
