"""Check first-bucket occupancy on structured byte group keys."""
from pathlib import Path
import csv
import sys

import numpy as np
from hash_widths import bucket

FACTOR = np.uint64(0x9e3779b1)


def rotate(x):
    return (x >> 23) | (x << 41)


def step(h, block):
    pair = block.copy().view('<u8')
    h = ((h + pair[:,0]) ^ rotate(pair[:,1])) * FACTOR
    return h ^ (h >> 29)


def starts(keys):
    n, size = keys.shape
    assert size>=16
    original = np.full(n,size,dtype='<u8')
    odd = original.copy()
    even = np.zeros_like(original)
    slots = list(range(0,size-16,16))
    for i,off in enumerate(slots):
        block = keys[:,off:off+16]
        original = step(original,block)
        if (len(slots)-i)%2:
            odd = step(odd,block)
        else:
            even = step(even,block)
    dual = odd ^ rotate(even)
    result = []
    for stream in (original,dual):
        h = step(stream,keys[:,-16:])
        result.append((h ^ (h>>8)) & 0x3fffff)
    if size<=32:
        assert np.array_equal(*result)
    for i in (0,1,n//2,n-1):
        assert result[0][i] == bucket(bytes(keys[i]),'gate-narrow')
    return result


def collect():
    n = 4096
    x = np.arange(n,dtype='<u2').view('u1').reshape((n,2))
    for length in (16,17,31,32,33,47,48,49,63,64,65,95,96,97,128,257):
        base = np.arange(length,dtype='u1') * 139 + 7
        mat = np.broadcast_to(base,(n,length)).copy()
        for offset in range(length-1):
            for order in ('little','big'):
                mat[:,offset:offset+2] = x if order == 'little' else x[:,::-1]
                for reader, indexes in zip(('v47','lanes-pair'),starts(mat),strict=True):
                    counts = np.unique(indexes,return_counts=True)[1]
                    yield dict(length=length,offset=offset,order=order,reader=reader,keys=n,
                               buckets=len(counts),peak=int(np.max(counts)))
            mat[:,offset:offset+2] = base[offset:offset+2]
        assert np.all(mat == base)


def report(dest):
    rows = list(collect())
    with dest.open('w') as f:
        w = csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader()
        w.writerows(rows)
    print('# Byte key distribution at the first index\n')
    print('At each length, replace two neighboring bytes at every legal position '
          'with 4,096 sequential values. Repeat in both byte orders. The rest is a '
          'deterministic sequence common to the keys. Each row summarizes the worst '
          'of those positions and orders. More occupied initial slots and a lower '
          'peak are favorable. The entire byte key still decides equality.\n')
    print('| Length | Cases | Fewest slots v47 | Fewest slots split | Highest peak v47 | Highest peak split |')
    print('|---:|---:|---:|---:|---:|---:|')
    for size in sorted({row['length'] for row in rows}):
        a,b = [[row for row in rows if row['length']==size and row['reader']==name]
               for name in ('v47','lanes-pair')]
        assert len(a)==len(b)==(size-1)*2
        print(f"| {size} | {len(a)} | {min(x['buckets'] for x in a)} | {min(x['buckets'] for x in b)} |"
              f" {max(x['peak'] for x in a)} | {max(x['peak'] for x in b)} |")
    print(f'\n[All positions]({dest.name}) · [Calculation](../../vm/lanes_report.py) '
          '· [Packed reader checks](../../../tests/check_lanes.py)')


if __name__ == '__main__':
    report(Path(sys.argv[1]))
