"""Validate the new argument reader against the audited fixed-argument process."""
from pathlib import Path
import sys

from packed_image import Image

assert __debug__
root=Path(sys.argv[1])
base=Image(root/'session-keys',12401)
keys=Image(root/'channel-keys',12441,base)
fresh=Image(root/'channel-fresh',12441,keys)
whole=Image(root/'channel-all',12441,keys)
small=Image(root/'channel-small',12444,whole)
edge=Image(root/'channel-edge',12444,small)
assert keys.diff(base)=={12199,12289,*range(12316,12321),*range(12322,12339)}
assert fresh.diff(keys)=={11553}
assert whole.diff(keys)=={12367,12369}
assert small.diff(whole)=={12180,12186}
assert edge.diff(small)=={6157,6158}
fresh.targets({11553:12284})
whole.targets({12369:12179})
whole.expect({12367:'mov x1, #0x400000'})
small.expect({12180:'mov x2, #0x1400000',12441:'mov x0, x1',
              12442:'mov x1, #0x7000000'})
small.targets({12186:12441,12443:12205})
edge.expect({6157:'mov x10, x9',6158:'mov x13, #0x3fffff'})
assert 0x400000+4*(1<<22)==0x1400000
assert 0x1400000+0x7000000==0x8400000
# The initially untouched coordinator state, request stack, vector and
# data buffer remain disjoint. Clear everything above the guard each time.
keys.expect({12198:'add x0, x19, #0x110, lsl #12',12199:'mov x1, #0x4f0000',
             12289:'mov x1, #0x600000',12316:'ldr x24, [sp, #8]',
             12321:'add x20, x19, #0x300, lsl #12',
             12322:'add x1, x19, #8',12323:'mov x2, #8',12325:'mov x9, #0',
             12326:'mov x10, #8',12327:'ldrb w11, [x19, x10]',
             12328:'sub w11, w11, #0x30',12329:'cmp w11, #9',
             12331:'add x9, x9, x9, lsl #2',12332:'add x9, x11, x9, lsl #1',
             12333:'add x10, x10, #1',12334:'cmp x10, #0x10',
             12337:'cmp x9, #0x100, lsl #12',
             12401:'mov x0, #0',12402:'mov x8, #0x3f',12403:'svc #0',
             12404:'cmn x0, #4',12406:'cmp x0, #0',12409:'add x1, x1, x0',
             12410:'subs x2, x2, x0',12412:'ret ',12413:'add x0, x19, #8',
             12414:'cmp x1, x0',12418:'add x21, x19, #0x400, lsl #12',
             12419:'mov x1, x21',12420:'mov x2, x9',12422:'str x24, [x20, #8]',
             12423:'mov x9, #2',12424:'mov x10, #0xffff',12425:'cmp x9, x10',
             12427:'str x21, [x20, x9, lsl #3]',12428:'add x9, x9, #1',
             12429:'ldrb w11, [x21], #1',12430:'cmp x21, x1',
             12435:'str xzr, [x20, x9, lsl #3]',12436:'sub x9, x9, #1',
             12437:'cmp x9, #5',12439:'str x9, [x20]'})
for pc in range(12317,12321):
    assert keys.op(pc).mnemonic=='nop'
edges={12324:('bl',12401),12330:('b.hi',12210),12335:('b.lo',12327),
       12336:('cbz',12210),12338:('b',12417),12383:('b',12322),
       12405:('b.eq',12401),12407:('b.lt',12210),12408:('b.eq',12413),
       12411:('b.ne',12401),12415:('b.eq',12211),12416:('b',12210),
       12417:('b.hi',12210),12421:('bl',12401),12426:('b.hi',12210),
       12431:('b.eq',12434),12432:('cbnz',12429),12433:('b',12425),
       12434:('cbnz',12210),12438:('b.lo',12210),12440:('b',12339)}
keys.targets({pc:dest for pc,(_,dest) in edges.items()})
for pc,(op,_) in edges.items():
    assert keys.op(pc).mnemonic==op
for pc,register in ((12336,'x9'),(12432,'w11'),(12434,'w11')):
    assert keys.op(pc).op_str.startswith(register+', ')
assert 0x110000+0x4f0000==0x600000
assert 0x300000+8*(65535+2)<0x400000
assert 0x400000+(256<<12)==0x500000<0x600000
assert 10**8<1<<32
for x in range(256):
    assert (((x-48) & 0xffffffff)<=9)==(48<=x<=57)
print('Checked request lengths, short reads, terminal errors, argv bounds, data cleanup and slot prefix')
