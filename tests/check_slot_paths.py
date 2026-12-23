"""Compare the probe stop addresses and overflow targets in archived trials."""
import sys
from packed_image import Image

base = Image(sys.argv[1],12065)
limit = Image(sys.argv[2],12065,base)
wrap = Image(sys.argv[3],12065,base)
changed = {5404,5405,5406,5423,5424,5425,5427,5428,6173}
assert limit.diff(base)==changed|set(range(6157,6163))|set(range(6164,6172))
assert wrap.diff(limit)=={6167}
wrap.targets({6167:4886})
limit.targets({5425:5407,5426:6164,6162:5407,6167:6171,6173:5404,
               10553:6157,11477:6157,11502:6157})
assert wrap.op(6167).op_str.startswith('w13, #0x1b, ')
assert limit.op(6167).op_str.startswith('w13, #0x1b, ')
assert wrap.op(6167).mnemonic==limit.op(6167).mnemonic=='tbnz'
limit.expect({
    5404:'add x5, x14, x5',5405:'str x5, [sp, #0x618]',5406:'add x13, x13, x14',
    5407:'ldar w15, [x13]',5422:'add x13, x13, #4',5423:'ldr x5, [sp, #0x618]',
    5424:'cmp x13, x5',6157:'ldr x14, [sp, #0x630]',
    6158:'add x14, x14, #0x400, lsl #12',6159:'add x13, x14, x13, lsl #2',
    6160:'add x5, x13, #0x10',6161:'str x5, [sp, #0x618]',
    6166:'sub x13, x13, x14',6168:'sub x13, x13, #0x10',
    6169:'sub x13, x13, x13, lsl #3',6170:'sub x13, x13, #4',
    6171:'mov x5, #0x8000000',6172:'and x13, x13, #0x7ffffff'})
for pc in (6164,6165):
    assert limit.op(pc).bytes==limit.op(pc-7).bytes
# In both cases the final slot is followed by zero. The four initial
# probes cannot reach the end of the index. No key has a special case.
for image,bits,factor,op in [(sys.argv[4],23,3,'sub x13, x13, x13, lsl #2'),
                             (sys.argv[5],24,1,'neg x13, x13')]:
    wide=Image(image,12065,base)
    assert wide.diff(limit)=={10532,6169}
    wide.expect({10532:f'and x13, x13, #{(1<<bits)-1:#x}',6169:op})
    assert (1<<bits)+3 < 1<<25
    assert (1<<25)-factor*(1<<bits)==1<<bits
for image,probes,factor,op in [(sys.argv[6],4,3,'add x13, x13, x13, lsl #1'),
                               (sys.argv[7],4,2,'add x13, x13, x13'),
                               (sys.argv[8],2,2,'add x13, x13, x13')]:
    near=Image(image,12065,base)
    assert near.diff(base)==({6168,6169} if probes==4 else {6157,6167,6168,6169})
    offset='0x10' if probes==4 else '8'
    near.expect({6157:f'add x5, x13, #{probes}',6167:f'sub x13, x13, #{offset}',
                 6168:op,6169:'mov x5, #0x1000000',6170:'add x13, x13, x5',
                 6171:'str xzr, [sp, #0x618]',6172:'and x13, x13, #0x7ffffff'})
    assert (1<<22)+((1<<22)-1)*factor < 1<<25
print('Checked initial probes, boundary trap and six byte-index variants')
