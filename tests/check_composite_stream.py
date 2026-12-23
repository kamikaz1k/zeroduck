"""Verify the #c loop's non-null guard, offset conversion and probe bounds."""
import sys
from packed_image import Image

_, base, direct, offsets, prefetch, single = sys.argv
base=Image(base,12080)
fast=Image(direct,12103,base)
packed=Image(offsets,12134,fast)
look=Image(prefetch,12140,packed)
assert fast.diff(base)=={7836,11301,11411}
assert packed.diff(fast)=={6092,11263,11264}
assert look.diff(packed)=={12089}
only=Image(single,12134,packed)
assert only.diff(packed)=={7836,11301,11411}
assert only.diff(base)=={6092,11263,11264}
only.targets({7836:2088,11301:2088,11411:7300})
fast.targets({11044:11050,11070:11758,11108:6180,11407:7300,11409:7300,
              11411:12080,11412:11416,7836:12082,11301:12082,12081:12085,
              12082:2088,12084:2090,12088:12093,12092:11246,12094:12083,
              12097:12083,12102:12093})
fast.expect({11043:'ldr x10, [sp, #0x788]',
             11408:'ldr x1, [sp, #0x648]',11410:'ldr x5, [sp, #0x788]',
             12080:'mov x15, #0',12083:'subs x11, x11, #1',12085:'ldr w2, [x3], #4',
             12086:'add x13, x13, #1',12087:'ldr x16, [x0], #8',
             12089:'ldr x14, [sp, #0x608]',12090:'add x14, x14, x2',
             12091:'add x14, x14, #0x10',12093:'cmp x11, #5',
             12095:'ldp x4, x5, [x3]',12096:'orr x4, x4, x5',
             12098:'add x0, x0, #0x20',12099:'add x3, x3, #0x10',
             12100:'add x13, x13, #4',12101:'sub x11, x11, #4'})
for pc,op,reg in ((11044,'cbnz','x10'),(11070,'cbz','x4'),(11108,'cbz','x10'),
                  (11407,'cbnz','x17'),(11411,'cbnz','x5'),(12082,'cbnz','x17'),
                  (12088,'cbz','x2'),(12097,'cbnz','x4')):
    assert fast.op(pc).mnemonic==op and fast.op(pc).op_str.startswith(reg+', ')
assert fast.op(12094).mnemonic=='b.lo'
# The only def of the partition-active flag is bypassed by #c at 11044.
# X15 is zero throughout this fast path and X1 holds the pair table.
seen=set()
todo=[11246]
while todo:
    pc=todo.pop()
    if pc in seen: continue
    seen.add(pc)
    if pc in (12082,4886): continue
    op=fast.op(pc)
    if op.mnemonic not in ('cmp','tst','ccmp'):
        assert not {op.reg_name(r) for r in op.regs_access()[1]} & {
            'x1','w1','x15','w15','x17','w17','x0','w0','x3','w3','x11','w11'}, pc
    assert op.mnemonic not in ('bl','br','blr','ret','svc')
    # Both hits and insertions read the unchanged nonzero #c mode.
    if pc in (7826,7829):
        fast.expect({pc-1:'ldr x12, [sp, #0x788]'})
        assert op.mnemonic=='cbz' and op.op_str.startswith('x12, ')
    elif op.mnemonic in ('b','tbz','tbnz','cbz','cbnz') or op.mnemonic.startswith('b.'):
        todo.append(op.operands[-1].imm//4)
    if op.mnemonic!='b' and pc not in (11070,11108):
        todo.append(pc+1)
assert {12082,4886,7836,11301,6006,6018,11252}<=seen
packed.targets({6092:12103,11262:6136,11263:5614,12105:6093,12107:12122,
                12110:12122,12121:12109,12122:525,12124:12127,
                12126:12130,12132:12123,12133:525})
packed.expect({12103:'csel x12, x12, xzr, ne',12104:'ldr x3, [sp, #0x788]',
               12106:'add x14, x5, #0x10',12108:'dup v3.2d, x14',
               12109:'cmp x11, #4',12111:'ldp q0, q1, [x0], #0x20',
               12112:'cmhi v2.2d, v0.2d, v3.2d',12113:'cmhi v4.2d, v1.2d, v3.2d',
               12114:'sub v0.2d, v0.2d, v3.2d',12115:'sub v1.2d, v1.2d, v3.2d',
               12116:'and v0.16b, v0.16b, v2.16b',12117:'and v1.16b, v1.16b, v4.16b',
               12118:'uzp1 v0.4s, v0.4s, v1.4s',12119:'str q0, [x2], #0x10',
               12120:'sub x11, x11, #4',12123:'mov x4, #0',
               12125:'ldrb w3, [x12], #1',12127:'ldr x3, [x0], #8',
               12128:'subs x4, x3, x14',12129:'csel x4, x4, xzr, hs',
               12130:'str w4, [x2], #4',12131:'subs x11, x11, #1'})
assert packed.op(12110).mnemonic=='b.lo'
look.targets({12089:12134,12136:12090,12139:12090})
look.expect({12134:'ldr x14, [sp, #0x608]',12135:'cmp x11, #0x11',
             12137:'ldr w4, [x3, #0x3c]',12138:'prfm pstl1keep, [x14, x4]'})
assert look.op(12136).mnemonic=='b.lo'
print('Verified composite dispatch, register lifetimes, vector bounds and prefetch distance')
