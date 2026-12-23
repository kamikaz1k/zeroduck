"""Verify the lifetime of a byte record's temporary first measure."""
import sys
from packed_image import Image

_, ref, first, checked, zero, claim, duplicate, small, counted = sys.argv
base=Image(ref,12155)
v=Image(first,12180,base)
assert v.diff(base)=={6139,11104}
# The record pointer is initialized before publication. The producer
# dispatch first excludes the ordinary integer and nonpartitioned loops.
v.targets({5451:5448,5577:5439,6119:5971,6123:5975,5975:11069,11070:11758,
           11072:11104,11104:12155,11106:5976,11333:11105,
           12158:11105,12160:11105,12163:11105,12166:12174,12168:12164,
           12172:12169,12173:11413,12175:11105,12176:11413,11413:2088,
           6139:12177,12179:6140,5600:11261,11711:11261,11262:6136})
v.expect({
    5450:'stlxr w5, w14, [x13]',5574:'add x5, x15, #0x10',5575:'str x5, [x15]',
    6118:'ldr x14, [sp, #0x608]',6120:'add x2, x14, x15',
    11069:'ldr x4, [x1, #0x80]',11071:'ldr x4, [sp, #0x608]',
    12155:'add x14, x2, #8',12156:'sub x5, x2, x4',12157:'lsr x5, x5, #0x1b',
    12159:'ldr x10, [sp, #0x788]',12161:'add x5, x2, #0x10',12162:'cmp x16, x5',
    12164:'ldxr x10, [x2]',12165:'cmp x10, x5',12167:'stxr w12, x16, [x2]',
    12169:'ldxr x5, [x14]',12170:'add x5, x5, #2',12171:'stxr w10, x5, [x14]',
    12174:'cmp x10, x16',12177:'add x5, x2, #0x10',12178:'stp x5, x3, [x2]',
    12146:'ldxr x2, [x10]',12149:'stxr w14, x2, [x10]',6138:'lsr x3, x3, #1',
})
for pc,m in {12158:'cbz',12160:'cbnz',12163:'b.eq',12166:'b.ne',12168:'cbnz',
             12172:'cbnz',12175:'b.ne',11070:'cbz',11072:'cbnz'}.items():
    assert v.op(pc).mnemonic==m
for pc in range(12155,12177):
    op=v.op(pc)
    # Capstone flags CMP's first source as written. The subtraction
    # actually targets XZR. All three comparisons are checked above.
    if op.mnemonic=='cmp':
        assert pc in {12162,12165,12174}
        continue
    assert not set(map(op.reg_name,op.regs_access()[1])) & {
        f'{p}{r}' for p in 'xw' for r in (0,1,2,3,11,13,16,17,30)}
fast=Image(checked,12185,v)
assert fast.diff(v)=={12164}
fast.targets({12164:12180,12182:12174,12184:12165})
fast.expect({12180:'ldr x10, [x2]',12181:'cmp x10, x5',12183:'ldxr x10, [x2]'})
assert fast.op(12182).mnemonic=='b.ne'
sentinel=Image(zero,12184,v)
assert sentinel.diff(v)=={12162}
sentinel.targets({12162:12180,12183:12163})
sentinel.expect({12180:'cmp x16, #0',12181:'csel x16, x5, x16, eq',12182:'cmp x16, x5'})
for path,pc in ((claim,12169),(duplicate,12176)):
    trap=Image(path,12180,v)
    assert trap.diff(v)=={pc}
    trap.targets({pc:73})
short=Image(small,12180,v)
assert short.diff(v)=={11120,11156}
short.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
trace=Image(counted,12217,v)
assert trace.diff(v)=={10249,11104,11130,12173,12176}
trace.targets({11104:12180,12185:12155,12173:12186,12191:11413,
               12176:12192,12197:11413,11130:12198,12204:11131,
               10249:12205,12214:12206,12216:10250})
for i in range(4):
    p=12180+6*i
    addr,counter=('x5','x10') if i<3 else ('x12','x4')
    at=f'[{addr}, #{0x340+8*i:#x}]'
    trace.expect({p:f'ldr {addr}, [sp, #0x3a8]',p+2:f'ldr {counter}, {at}',
                  p+3:f'add {counter}, {counter}, #1',p+4:f'str {counter}, {at}'})
    assert trace.op(p+1).mnemonic=='cbz'
    trace.targets({p+1:p+5})
trace.expect({12205:'mov x9, #0',12206:'add x1, x19, x9, lsl #12',
              12207:'add x1, x1, #0x340',12208:'mov x2, #0x20',
              12209:'mov x0, #2',12210:'mov x8, #0x40',12211:'svc #0',
              12212:'add x9, x9, #1',12213:'cmp x9, x20'})
for p,q in ((12203,11130),(12215,10249)):
    assert trace.op(p).bytes==base.op(q).bytes
print('Verified first distinct slots, sentinel, fallback, NULL counters and output pointers')
