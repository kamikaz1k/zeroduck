"""Verify pointer limits, both overflow layouts and the wraparound control."""
import sys
from packed_image import Image

_, eight, absolute, split, combined, detector=sys.argv
base=Image(eight,12080)
alt=Image(split,12080,base)
end=Image(absolute,12080,base)
both=Image(combined,12080,base)
trap=Image(detector,12080,both)
assert end.diff(base)==both.diff(alt)=={
    5404,5405,5406,5423,5424,5425,5427,5428,5437,5438,6159,6160,6161,
    *range(6164,6174),12071,12072,12079}
assert alt.diff(base)==both.diff(end)=={12067,12076}
assert trap.diff(both)=={6167,6174,6175}
trap.targets({6167:6174,6174:4886,6175:5437})
assert trap.op(6174).mnemonic=='tbnz' and trap.op(6174).op_str.startswith('w13, #0x1b, ')
for v in (alt,both):
    v.expect({12067:'bfi w13, w10, #0x18, #1',12076:'and x13, x13, #0xffffff'})
for v in (end,both):
    v.targets({5425:5407,5426:6164,5428:6168,5438:12065,6162:5404,6167:5437,
               6173:5407,12066:12073,12071:6170,12079:5427})
    assert v.op(5425).mnemonic=='b.ne'
    assert v.op(6167).mnemonic=='tbz' and v.op(6167).op_str.startswith('w13, #0x1b, ')
    v.expect({5404:'add x5, x13, #0x10',5405:'str x5, [sp, #0x618]',
              5422:'add x13, x13, #4',5423:'ldr x5, [sp, #0x618]',5424:'cmp x13, x5',
              5427:'sub x13, x13, #4',5437:'sub x13, x13, #0x10',
              6159:'ldr x14, [sp, #0x630]',6160:'add x14, x14, #0x400, lsl #12',
              6161:'add x13, x14, x13, lsl #2',6164:'ldr x14, [sp, #0x630]',
              6165:'add x14, x14, #0x400, lsl #12',6166:'sub x13, x13, x14',
              6168:'and x13, x13, #0x7ffffff',6169:'mov x5, #0x8000000',
              6170:'add x5, x14, x5',6171:'str x5, [sp, #0x618]',
              6172:'add x13, x13, x14',12070:'add x5, x13, #0x20',
              12075:'sub x13, x13, #0x10',12078:'neg x13, x13'})
# Derive each transition at both interval boundaries, on both sides of
# the low 32-bit address wrap. No launch or page has to agree on X14.
primary=1<<22
width=1<<27
for address in (0x20000000,0xff000000,0x12345fff0000):
    for i in (0,1,primary//2,primary-2,primary-1):
        origin=i*4
        a=address+origin+16
        assert (a-address-16)>>24==0 and a<address+width
        for flag in (0,1,None):
            offset=2*origin if flag is None else origin|(flag<<24)
            b=address+4*primary+offset+32
            assert (b-address-16)>>24 and b<address+width
            raw=b-address-16-4*primary-16
            restored=raw>>1 if flag is None else raw&0xffffff
            assert restored==origin
            c=address+((-5*restored-4)&(width-1))
            assert address+3*4*primary<=c<address+width
            assert ((address+width-address)&(width-1))==0
print('Verified two secondary layouts, full-width thresholds, address wraparound and detector')
