"""Static bounds on the direct byte dictionary reference experiment."""
import sys

from packed_image import Image

_, source, refs, full, *traps = sys.argv
base = Image(source, 12155)
v = Image(refs, 12312, base)
assert v.diff(base) == {11939}
v.targets({11935:11981, 11937:11981, 11939:12155, 11981:763,
           12159:12170, 12162:12170, 12164:12170, 12165:12170,
           12167:12170, 12169:12171, 12170:11981, 12172:12170,
           12174:12170, 12177:12170, 12183:12191, 12190:12182,
           12191:12198, 12197:12192, 12205:12239, 12206:76, 12208:12238,
           12209:12242, 12211:12238, 12215:12238, 12221:12214, 12223:12238,
           12228:12233, 12232:12229, 12233:12205, 12236:12234, 12237:12205,
           12238:73, 12240:12238, 12241:9115, 12245:12238, 12252:12292,
           12255:12292, 12258:12264, 12263:12266, 12278:12238,
           12287:12267, 12290:12251, 12291:12310, 12295:12301, 12300:12294,
           12303:12238, 12309:12294, 12311:12205})
v.expect({11936:'ldr x4, [sp, #0x648]', 11938:'ldr x4, [sp, #0x608]',
          12155:'add x4, x4, #0x10', 12156:'dup v3.2d, x4',
          12157:'ldr x5, [sp, #0x780]', 12158:'cmp x5, #0xc',
          12160:'ldr x5, [sp, #0x70]', 12161:'cmp x5, x24',
          12163:'cmp x9, #0x10', 12166:'cmp x24, x11, lsl #1',
          12168:'cmp x11, #0x10, lsl #12', 12171:'ldr x5, [sp, #0x640]',
          12173:'ldr x5, [sp, #0x78]', 12175:'ldr x5, [sp, #0xc0]',
          12179:'mov x10, x12', 12182:'cmp x5, #4',
          12184:'ldp q0, q1, [x1], #0x20', 12185:'uqsub v0.2d, v0.2d, v3.2d',
          12186:'uqsub v1.2d, v1.2d, v3.2d', 12187:'uzp1 v0.4s, v0.4s, v1.4s',
          12188:'str q0, [x2], #0x10', 12193:'subs x3, x3, x4',
          12194:'csel x3, x3, xzr, hs', 12195:'str w3, [x2], #4',
          12210:'cmp x15, x13', 12222:'cmp x16, x11', 12224:'sub x13, x13, x15',
          12225:'ldr w16, [x10, x16, lsl #2]', 12226:'dup v0.4s, w16',
          12229:'stp q0, q0, [x12], #0x20', 12234:'str w16, [x12], #4',
          12239:'cmp x0, x6', 12242:'mul x16, x15, x9', 12244:'cmp x16, x4',
          12249:'csel x15, x15, x13, ls', 12250:'sub x13, x13, x15',
          12251:'cmp x15, #8', 12254:'cmp x5, #8', 12256:'ldr x16, [x0]',
          12257:'cmp x9, #8', 12259:'add x5, x0, x9', 12260:'ldur x5, [x5, #-8]',
          12261:'neg x4, x9, lsl #2', 12262:'lsr x5, x5, x4',
          12264:'lsl x4, x9, #2', 12265:'lsr x5, x16, x4',
          12283:'stp w1, w2, [x12], #8', 12284:'stp w3, w4, [x12], #8',
          12302:'cmp x4, x11', 12304:'ldr w4, [x10, x4, lsl #2]',
          12305:'str w4, [x12], #4', 12310:'mov x0, x17'})
for pc, name in {11939:'cbnz', 12162:'b.ne',12164:'b.hi',12167:'b.lo',
                 12169:'b.ls',12211:'b.hi',12215:'b.hs',12223:'b.hs',
                 12240:'b.ne',12245:'b.hi',12252:'b.lo',12255:'b.lo',
                 12258:'b.lo',12278:'b.hs',12303:'b.hs'}.items():
    assert v.op(pc).mnemonic == name
for i in range(7):
    assert v.op(12198+i).bytes == base.op(11991+i).bytes
for i in range(11):
    assert v.op(12267+i).bytes == base.op(4463+i).bytes
for i in range(4):
    v.expect({12279+i:f'ldr w{i+1}, [x10, x{i+1}, lsl #2]'})
for i in range(12155,12312):
    assert 'd27' not in v.op(i).op_str and 'v27.' not in v.op(i).op_str
assert (65536 * 4) <= 32<<20
# Varint header uses at most 56 bits. Multiplying the group count by
# 16, or by eight for padded row positions, must never wrap.
assert ((1<<55)-1)*16 < 1<<64
# Every individual bit is either recovered in the correct lane or
# beyond the last lane. A short block can take only the scalar path.
for width in range(1,17):
    for bit in range(max(8,width)*8):
        data = (1<<bit).to_bytes(max(8,width), 'little')
        lo = int.from_bytes(data[:8],'little')
        hi = (int.from_bytes(data[width-8:width],'little') >> ((-4*width)&63)
              if width>=8 else lo >> (4*width))
        outputs = [(word>>(width*i)) & ((1<<width)-1) for word in (lo,hi) for i in range(4)]
        assert sum(x<<(i*width) for i,x in enumerate(outputs)) == (1<<bit) % (1<<(8*width))
large = Image(full,12312,v)
assert large.diff(v) == {12167} and large.op(12167).mnemonic == 'nop'
assert len(traps) == 4
for name, pc in zip(traps,(12178,12225,12279,12304)):
    detector = Image(name,12312,v)
    assert detector.diff(v) == {pc}
    detector.targets({pc:12238})
print('Verified compact byte dictionaries, bounded RLE and packed gathers at widths 1–16')
