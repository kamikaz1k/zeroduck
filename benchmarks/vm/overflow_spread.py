"""Offline starting positions for the early-overflow experiments."""
import csv
import sys

import pyarrow as pa
import pyarrow.compute as pc

from hash_widths import bucket, MUL

N=1<<20
FIRST=1<<22

def word(value):
    return pa.scalar(value,pa.uint64())


def low_bits(values,mask):
    return pc.bit_wise_and(values,word(mask))


def right(values,n):
    return pc.shift_right(values,word(n))


def left(values,n):
    return pc.shift_left(values,word(n))


def hashes(width,endian):
    values=pa.array(range(N),type=pa.uint64())
    perm=range(width) if endian=='little' else reversed(range(width))
    if width==3:
        a,b,c=[low_bits(right(values,8*j),255) for j in perm]
        h=pc.bit_wise_xor(pc.add(pc.add(left(a,8),b),left(c,16)),word(3<<18))
    else:
        assert 4<=width<=7
        h=word(width)
        for byte in perm:
            h=pc.bit_wise_xor(pc.multiply(h,word(MUL)),low_bits(right(values,8*byte),255))
    h=pc.bit_wise_xor(h,right(h,8))
    for i in [0,1,255,256,1023,65535,65536,N-1]:
        assert h[i].as_py()&(FIRST-1)==bucket(i.to_bytes(width,endian),'gate-narrow')
    return h


def positions(h):
    low=low_bits(h,FIRST-1)
    high=right(h,22)
    product=pc.multiply(high,word(7))
    yield 'primary',low
    yield 'grow-span',pc.add(word(FIRST),right(product,20))
    bank=pc.add(word(1),right(product,42))
    yield 'grow-seven',pc.add(low,left(bank,22))
    mixed=pc.bit_wise_xor(high,left(low,20))
    yield 'grow-blend',pc.add(word(FIRST),right(pc.multiply(mixed,word(7)),20))


def main():
    writer=csv.writer(sys.stdout,lineterminator='\n')
    writer.writerow('width endian start keys occupied largest_bucket occupied_4KiB_pages'.split())
    for width in range(3,8):
        for endian in ('little','big'):
            h=hashes(width,endian)
            for case,idx in positions(h):
                if case!='primary':
                    assert FIRST<=pc.min(idx).as_py() and pc.max(idx).as_py()<8*FIRST
                counts=pc.value_counts(idx).field('counts')
                pages=pc.count_distinct(right(idx,10)).as_py()
                writer.writerow([width,endian,case,N,len(counts),pc.max(counts).as_py(),pages])


if __name__=='__main__':
    main()
