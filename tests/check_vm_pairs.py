"""Inspect publication and use of private pair mappings in the packed images."""
import sys
from packed_image import Image


base = Image(sys.argv[1], 12155)
v = Image(sys.argv[2], 12217, base)
require, mixed, timeout, noalloc, nolog, small, part, parent = (
    Image(p, 12217, v) for p in sys.argv[3:])
hooks = {11523:12155, 11544:12162, 11555:12176, 11564:12195, 11594:12206}
assert v.diff(base)==set(hooks)
v.targets(hooks)
v.targets({11515:9700, 11517:9700, 11519:9700, 11521:11620, 11622:9700,
           11623:11522, 11525:9700, 11528:9700, 11532:9700,
           9698:11533, 11536:2481, 11538:11569, 11542:2496,
           11546:11548, 11554:11569, 11557:11560,
           11561:2496, 11563:11560, 11566:11610, 11571:2496,
           11575:11599, 11577:11594, 11590:11574, 11592:11588,
           11593:11599, 11596:11615, 12156:9700, 12158:9700,
           12160:11529, 12161:9700, 12164:11545, 12171:12174,
           12175:11548, 12177:12193, 12180:12183, 12186:12192,
           12192:11560, 12194:11556, 12196:12204, 12198:12201,
           12200:2496, 12205:11565, 12207:12215, 12209:12212,
           12211:11599, 12216:11595})
v.expect({5937:'str xzr, [sp, #0x648]', 5951:'mov x1, #0x40000000',
          5959:'str x0, [sp, #0x648]', 5960:'mov x1, #0x10400000',
          11048:'str x10, [x9, #0x80]', 11049:'str x10, [x9, #0x90]',
          11335:'mov x1, #0x20800000', 11343:'str x0, [x9, #0x98]',
          11522:'ldr x9, [sp, #0x3c8]', 11531:'stlr x10, [x9]',
          11534:'stlr xzr, [x9]', 11540:'ldar x10, [x9]',
          11545:'ldr x10, [sp, #0x640]', 11549:'mov x3, #0x22',
          11553:'svc #0', 11560:'ldaxr x11, [x9]', 11562:'stlxr w12, x0, [x9]',
          11570:'stlr xzr, [x9]', 11574:'ldar x11, [x9]',
          11588:'ldaxr x11, [x9]', 11591:'stlxr w10, xzr, [x9]',
          12155:'ldr x9, [sp, #0x608]', 12157:'ldr x9, [sp, #0x648]',
          12159:'ldr x10, [x9, #0x80]', 12162:'mov x1, #0x50400000',
          12163:'ldr x12, [sp, #0x648]', 12165:'ldr x13, [sp, #0x608]',
          12166:'cmp x13, #0', 12167:'csel x1, xzr, x1, eq',
          12168:'mov x10, #0x40000000', 12169:'add x1, x1, x10',
          12170:'ldr x10, [x12, #0x80]', 12172:'mov x10, #0x20800000',
          12173:'add x1, x1, x10', 12174:'mov x10, #0',
          12176:'ldr x12, [sp, #0x648]', 12178:'ldr x13, [sp, #0x608]',
          12179:'mov x14, x0', 12181:'mov x14, #0x50400000',
          12182:'add x14, x0, x14', 12183:'mov x1, #0x10400000',
          12184:'str x1, [x14]', 12185:'ldr x1, [x12, #0x80]',
          12187:'str x1, [x14, #0x80]', 12188:'str x1, [x14, #0x90]',
          12189:'mov x1, #0x40000000', 12190:'add x1, x1, x14',
          12191:'str x1, [x14, #0x98]', 12193:'mov x1, #0x8400000',
          12195:'ldr x11, [sp, #0x648]', 12197:'ldr x12, [sp, #0x608]',
          12199:'str x0, [sp, #0x648]', 12201:'mov x11, #0x50400000',
          12202:'add x11, x0, x11', 12203:'str x11, [sp, #0x648]',
          12204:'str x0, [sp, #0x630]', 12206:'ldr x9, [sp, #0x648]',
          12208:'ldr x12, [sp, #0x608]', 12210:'str x11, [sp, #0x648]',
          12212:'mov x9, #0x50400000', 12213:'add x9, x11, x9',
          12214:'str x9, [sp, #0x648]', 12215:'str x11, [sp, #0x630]'})

for pc,reg in {11523:9,12156:9,12158:9,12160:10,12164:12,12171:10,12177:12,
               12180:13,12186:1,12192:13,12196:11,12198:12,12207:9,12209:12}.items():
    assert v.op(pc).mnemonic==('cbnz' if pc in (12156,12160,12198,12209) else 'cbz')
    assert v.op(pc).op_str.startswith(f'x{reg}, ')
for pc in range(12162,12195):
    op=v.op(pc)
    assert not {op.reg_name(r) for r in op.regs_access()[1]} & {'w0','x0','w9','x9','sp'}
# Reducers use CLONE_VM, including the old producer's relocated stack.
# Missing slots and launch failures go to the coordinator in that same VM.
v.targets({10979:10987,10983:10987,10986:10259,10265:10987,10989:10270,
           11054:11056,11052:6786})
v.expect({10977:'ldr x1, [x9, #0x298]',10985:'mov x0, #0x111',
          11055:'ldr x25, [sp, #0x648]',11058:'ldr x4, [sp, #0x648]'})
for byte_size in (0,0x50400000):
    for log_size in (0,0x20800000):
        size=byte_size+0x40000000+log_size
        assert 0x1000+64*8<=0x10400000<0x40000000
        assert size<=2828<<20 and size%4096==0
        if log_size:
            assert byte_size+0x40000000+(8<<20)+64*(8<<20)==size

assert require.diff(v)=={11542,11554,11561,11573}
require.targets({11542:11537,11554:11537,11561:11537})
require.expect({11573:'mov x12, #0x1000'})
for pc in (11542,11554,11561):
    assert v.op(pc).mnemonic==require.op(pc).mnemonic
    assert v.op(pc).op_str.rsplit('#',1)[0]==require.op(pc).op_str.rsplit('#',1)[0]
assert mixed.diff(v)=={11515}
mixed.targets({11515:9698})
assert mixed.op(11515).mnemonic=='cbnz' and mixed.op(11515).op_str.startswith('x20, ')
for trial,pc,op in [(timeout,11573,'mov x12, #1'),(noalloc,11553,'mov x0, #-1'),
                    (nolog,11341,'mov x0, #-1'),(part,10982,'cmp x9, #3'),
                    (parent,10977,'mov x1, #0')]:
    assert trial.diff(v)=={pc}
    trial.expect({pc:op})
assert small.diff(v)=={11120,11156}
small.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
print('Verified pair mapping bounds, stack aliases, publication, cancellation and eight controls')
