"""Verify post-v32 shared byte pages, compact slots, direct IDs and diagnostics."""
import sys
from packed_image import Image, cs

v32 = Image(sys.argv[1],8784)
v33 = Image(sys.argv[2],9394,v32)
rank = Image(sys.argv[3],8856,v32)
pages = Image(sys.argv[4],8900,v32)
sampler = Image(sys.argv[5],9439,v33)
assert sampler.diff(v33) == {2477,2513,8860}
sampler.targets({2477:9437,2513:9432,8860:9434,9398:9426,9409:73,
                 9432:9394,9433:4435,9434:9394,9436:8861,9437:9394,9438:4638})
sampler.expect({9394:'stp x0, x1, [sp, #-0x60]!',9397:'stp x10, x30, [sp, #0x30]',
                9400:'movk x10, #0x1000, lsl #16',9402:'stp xzr, xzr, [sp, #0x50]',
                9411:'stp xzr, x9, [sp, #0x40]',9412:'stp xzr, x9, [sp, #0x50]',
                9419:'ldp x10, x30, [sp, #0x30]',9421:'ldp x0, x1, [sp], #0x60',
                9427:'add x1, x2, #0x1b8',9428:'mov x2, #8',9435:'mov x4, #-1'})

# The rank routine has already been compared to v32. Capture extra registers
# inside the 144-byte rusage record, after the system call, before writing.
hooks = {40:8870,46:8865,1351:8856,1371:8860,1423:8874,1442:8884,2792:8879,8847:8889}
assert pages.diff(rank)==hooks.keys()
pages.targets(hooks | {8859:7402,8864:1372,8869:47,8873:846,8878:1424,8883:2793,8888:1443,8899:8848})
for pc in (8858,8862,8867,8872,8876,8881,8886):
    pages.expect({pc-2:'str x30, [sp, #-0x10]!',pc:'ldr x30, [sp], #0x10'})
    assert pages.op(pc-1).mnemonic=='bl'
    pages.targets({pc-1:8832})
pages.expect({8889:'ldr x0, [sp, #0xd0]',8890:'stp x0, x6, [sp, #0x60]',
              8891:'stp x11, x22, [sp, #0x70]',8892:'stp x19, x20, [sp, #0x90]',
              8893:'stp x9, x18, [sp, #0xa0]',8894:'stp x7, x24, [sp, #0xb0]',
              8895:'ldr x0, [sp, #0x1d0]',8896:'ldr x1, [sp, #0x150]',
              8897:'stp x0, x1, [sp, #0xc0]'})
assert 0xc0+16 == 208 and 0x110+0xc0==0x1d0 and 0x110+0x40==0x150

hooks = {45:8907,73:8993,745:8971,762:9004,1238:8884,1363:8784,2588:8891,
         2803:8957,2984:8887,5411:5422,5431:8987,7420:8898}
assert v33.diff(v32)==hooks.keys() | {5406,5407,5409,5410,5422,5430,5434,5435,
                                      5448,5450,6158,6167,6169,6172}
v33.targets(hooks)
assert all(v33.op(p).mnemonic=='b' for p in hooks if p!=5411)
after = list(cs.disasm(v33.body[8784*4:9392*4],8784*4))
assert len(after)==9392-8784
exits = {73,74,76,525,746,763,1214,1239,1364,1376,2422,2804,2985,5422,5704,6784,8411}
seen = set()
for op in after:
    if op.mnemonic in ('b','bl','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
        target = op.operands[-1].imm//4
        if target<8784:
            seen.add(target)
        assert target in exits or 8784<=target<9392, (op.address//4,target)
assert exits==seen

# The arena still starts records at 132 MiB. All reservations are multiples
# of eight, occupy less than 1 GiB and cannot encode the empty-slot marker.
v33.expect({5406:'add x13, x14, x13, lsl #2',5407:'ldar w15, [x13]',
            5409:'eor w5, w15, w9',5410:'tst w5, #0x1f',5422:'add x13, x13, #4',
            5430:'lsr w15, w15, #5',5434:'lsl w14, w14, #2',5435:'bfxil w14, w9, #0, #5',
            5448:'ldaxr w2, [x13]',5450:'stlxr w5, w14, [x13]',
            6156:'and x13, x13, #0x3fffff',6157:'add x5, x13, #4',6158:'lsl x5, x5, #2',
            6167:'sub x13, x13, #0x10',6168:'add x13, x13, x13, lsl #1',
            6169:'mov x5, #0x1000000',6172:'and x13, x13, #0x3ffffff',
            8988:'add x15, x14, x15, lsl #3',8989:'ldr w5, [x15]',8990:'cmp w5, w9'})
v33.targets({8991:5422,8992:5704})
for off in (132<<20, (132<<20)+8, (1<<30)-8):
    for length in (0,1,31,32,33,65535,1<<20):
        slot = (off<<2)|(length&31)
        assert 0<slot<1<<32 and 8*(slot>>5)==off and (slot^length)&31==0
assert (1<<22)+3*((1<<22)-1) < 1<<24
assert (4<<20)+4*(1<<24) <= 132<<20

# One counter per cohort at byte 384, then one claim cursor and pointer
# per 4096-byte worker. Restart both private allocation cursors in a child.
assert 0x128+8<=0x180 and 0x180+128<=0x200 and 0x208+8<=4096
v33.expect({8798:'cmp x22, x11',8800:'mov x4, #0x8000000',8806:'cmp x4, #8',
            8808:'ldr x4, [x13], #8',8812:'ldrb w4, [x13], #1',
            8816:'cmp x1, x9',8818:'sub x22, x22, x11',8819:'str x14, [sp, #0x30]',
            8837:'cmp x5, #0x100, lsl #12',8840:'ldxr x12, [x5]',8843:'stxr w13, x12, [x5]',
            8848:'mov x0, #0x11',8853:'mov x8, #0xdc',8861:'str xzr, [sp, #0x638]',
            8862:'str xzr, [sp, #0x610]',8876:'add x5, x5, #0x200',
            8877:'ldxr x4, [x5]',8878:'cmp x22, x4',8880:'sub x12, x22, x11',
            8881:'stxr w4, x12, [x5]',8884:'str xzr, [sp, #0x7f8]',
            8888:'add x10, x19, #0x180',8889:'str x10, [x9, #0x208]',
            8893:'ldxr x4, [x5]',8895:'stxr w12, x4, [x5]',
            8914:'mov x8, #0x104',8916:'ldr w1, [sp, #8]',8928:'cmp x4, #3',
            8967:'neg x0, x6',8973:'neg x6, x4',8975:'mov x2, #0x12000000',
            8977:'mov x2, #0x1a000000',8983:'sub x0, x6, x25',
            8997:'mov x8, #0x104',9000:'cmn x0, #4',9002:'mov x0, #2'})
v33.targets({8796:8822,8799:8822,8802:8822,8807:8811,8815:76,8817:8824,8821:1376,
             8828:8822,8830:8822,8835:8822,8838:8822,8844:8840,8858:8866,8859:8942,
             8871:8868,8879:8815,8882:8877,8896:8893,8909:6784,8918:8926,8919:8926,
             8927:8875,8929:8875,8951:8945,8969:8411,8980:8411,8999:8993,9001:8993,9003:74})

# Histogram and lookup are mutually exclusive and both fit the first 2 KiB
# of the decoded region. The fallback retains the complete old ID parser.
v33.expect({9023:'cmp x9, #8',9025:'cmp x11, #0x100',9028:'cmp x4, x24',
            9035:'str xzr, [x12, x4, lsl #3]',9047:'cmp x4, x11',9050:'add x5, x5, x15',
            9059:'csel x15, x15, x13, ls',9070:'cmp x4, x11',9085:'cmp x0, x6',
            9111:'add x7, x7, x16',9141:'cmp x3, #0x20, lsl #12',9149:'add x2, x2, x16',
            9162:'cmp x9, #8',9164:'cmp x11, #0x100',9168:'cmp x4, x24',
            9222:'strb w4, [x13], #1',9245:'ldp q8, q9, [x12]',9252:'ldp q22, q23, [x12, #0xe0]',
            9263:'cmp x4, x11',9297:'csel x15, x15, x24, ls',9299:'cmp x15, #8',
            9301:'sub x4, x17, x0',9302:'cmp x4, #8',9304:'ldr d1, [x0]',
            9306:'tbl v3.16b, {v1.16b}, v0.16b',9307:'ushl v3.8h, v3.8h, v2.8h',
            9310:'umax v6.8b, v6.8b, v3.8b',9327:'str d1, [x13], #8',
            9342:'cmp x4, x11',9357:'mov x0, x17',9360:'cmp x0, x6',
            9362:'umaxv b6, v6.8b',9364:'cmp x4, x11',9370:'sub x22, x22, x4'})
v33.targets({9006:9155,9024:9032,9026:9032,9029:9032,9032:763,9048:9084,9055:9084,
             9071:9084,9086:9084,9142:9120,9163:9179,9165:9179,9169:9179,9264:9359,
             9293:9359,9300:9333,9303:9333,9332:9357,9343:9359,9361:9359,9365:9359})
assert v33.op(9227).operands[1].imm==9392*4
assert v33.body[9392*4:]==bytes(range(8))
for width in range(1,9):
    for lane in range(8):
        start=lane*width
        assert start//8<8 and start%8+width<=16 and start+width<=8*width
        for bit in range(64):
            low = ((1<<bit)>>(8*(start//8))) & 65535
            assert (low>>(start%8))&((1<<width)-1) == ((1<<bit)>>start)&((1<<width)-1)
print('Verified v32 page instrumentation and v33 page ownership, compact slots, count histograms and 64 lane positions')
