"""Verify the packed compact byte records, independent rank capacity and cache."""
import sys

from packed_image import Image

base = Image(sys.argv[1], 11824)
v = Image(sys.argv[2], 11830, base)
changed = {5313,5607,5659,5666,5667,5730,6168,6169,6172,8430,8445,8450,
           8455,8460,10095,11747}
assert v.diff(base)==changed
mib = 1<<20
start, end = 132*mib, 1024*mib
primary, slots, ranks = 1<<22, 1<<25, 1<<24
assert 4*mib + 4*slots == start
assert ranks < (end-start)//32 < slots
assert ranks*8 == 128*mib
assert 1024*mib+2*ranks*8 == 1280*mib
assert (end-8)<<2 < 1<<32
# All paths use round_up(max(length,12)+20, 8), including local ranking.
v.targets({5646:8445,8449:5647,5654:5668,5656:8450,8464:6624,
           8454:5657,8459:5604,7859:8455,6623:8460,5662:8008,5665:11624,
           11629:5666,11753:11720})
v.expect({
    5392:'cmp x9, #0x100, lsl #12',5434:'lsl w14, w14, #2',
    5435:'bfxil w14, w9, #0, #5',5430:'lsr w15, w15, #5',
    8988:'add x15, x14, x15, lsl #3',
    8445:'mov x2, #0xc',8450:'mov x2, #0xc',8455:'mov x5, #0xc',
    8460:'mov x6, #0xc',11747:'mov x5, #0xc',
    5653:'cmp x5, #0x40',5659:'add x2, x2, #0x18, lsl #12',
    5660:'mov x5, #0x40000000',5661:'cmp x2, x5',
    5666:'sub x2, x2, #0x18, lsl #12',5667:'mov x5, #0x18000',
    5669:'sub x5, x5, #0x14',5671:'str w5, [x2, #0x10]',
    11624:'lsr x5, x15, #0x10',11627:'str w15, [x5]'})
for a,b,n in [(8445,8450,4),(8455,11747,4),(5604,11751,2)]:
    assert v.body[4*a:4*(a+n)]==v.body[4*b:4*(b+n)]
def stride(length):
    return (max(length,12)+27)&~7
for size in [*range(72),mib-1,mib]:
    assert stride(size)%8==0 and stride(size)>=max(32,size+20)
reserve = 96*1024
# A record can consume a gap only if at least 64 bytes remain.
for gap in range(64,reserve+1,8):
    assert 0 < gap-20 <= mib and stride(gap-20)==gap
assert reserve+stride(0)>65536
# Consecutive probes advance by four bytes. The first four use the original
# slots, then the first overflow is counted down from the final aligned slot.
v.targets({5426:6164,6166:6172,6173:5427})
v.expect({
    10532:'and x13, x13, #0x3fffff',6157:'add x5, x13, #4',
    6158:'lsl x5, x5, #2',5422:'add x13, x13, #4',
    6167:'sub x13, x13, #0x10',6168:'sub x13, x13, x13, lsl #3',
    6169:'mov x5, #-4',6170:'add x13, x13, x5',
    6171:'str xzr, [sp, #0x618]',6172:'and x13, x13, #0x7ffffff'})
for i in [0,1,primary//2,primary-2,primary-1]:
    restart = (-4 - 7*(4*i)) & (4*slots-1)
    assert restart==4*(slots-1-7*i)
    assert 4*primary <= restart <= 4*slots-4
v.expect({pc:'ubfx x14, x15, #5, #0xd' for pc in [5730,8430,10095]})
assert len({((i*reserve)>>5)&8191 for i in range(8)})==8
# Full ranking, including the NULL append, is bounded independently.
# The small-K insertion loop writes at most 64 pointers.
v.targets({5313:11827,5607:11824,5613:5607,6141:5607,
           11824:4886,11826:5601,11827:4886,11829:5314})
for pc,append in [(11824,5607),(11827,5313)]:
    op = v.op(pc)
    assert op.mnemonic=='tbnz' and op.op_str.startswith('w20, #0x18, ')
    assert v.op(pc+1).bytes==base.op(append).bytes
if len(sys.argv)==4:
    guard = Image(sys.argv[3],11830,v)
    assert guard.diff(v)=={11824,11827}
    guard.targets({11824:4886,11827:4886})
    for pc,bit in [(11824,5),(11827,3)]:
        assert guard.op(pc).mnemonic=='tbnz'
        assert guard.op(pc).op_str.startswith(f'w20, #{bit}, ')
print('Verified record stride, reservation geometry, overflow index, page cache and both rank limits')
