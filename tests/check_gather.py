"""Selected-row queue, scratch limits and guarded detectors for composite counts."""
import sys
from packed_image import Image

base=Image(sys.argv[1],12155)
v=Image(sys.argv[2],12191,base)
p16,plain,any_pair,partial,empty=(Image(x,12191,v) for x in sys.argv[3:8])
full=Image(sys.argv[8],12193,v)
guard=Image(sys.argv[9],12218,v)
shift=Image(sys.argv[10],12221,guard)
past=Image(sys.argv[11],12220,guard)
over=Image(sys.argv[12],12218,guard)

# Trigger only with an all-defined page and a composite table. Keep the
# nullable path through 2088. Drain both claim and non-inline returns.
assert v.diff(base)=={12081,12082,12084,12092}
v.targets({1194:11407,11407:7300,11409:7300,11411:12080,12081:12155,
           12082:12177,12084:12186,12088:12093,12092:12162,12094:12083,
           12097:12083,12102:12093,12161:12085,12170:12083,12176:11246,
           11247:5975,11256:5975,11258:7832,7832:11289,7836:12082,11301:12082,
           12177:2088,12181:12171,12182:2090,12185:12083,12189:12171,12190:2090,
           2090:11304,11321:537})
v.expect({11408:'ldr x1, [sp, #0x648]',11410:'ldr x5, [sp, #0x788]',
          12080:'mov x15, #0',12083:'subs x11, x11, #1',12085:'ldr w2, [x3], #4',
          12086:'add x13, x13, #1',12087:'ldr x16, [x0], #8',12089:'ldr x14, [sp, #0x608]',
          12090:'add x14, x14, x2',12091:'add x14, x14, #0x10',
          12155:'ldr x2, [sp, #0x10]',12156:'mov x5, #0x24d00000',
          12157:'add x2, x2, x5',12158:'add x2, x2, #0x200',
          12159:'fmov d24, x2',12160:'fmov d25, x2',
          12162:'sub x4, x14, #0x10',12163:'prfm pldl1keep, [x4]',
          12164:'fmov x5, d25',12165:'stp x14, x16, [x5], #0x10',
          12166:'fmov d25, x5',12167:'fmov x2, d24',12168:'sub x4, x5, x2',
          12169:'cmp x4, #0x80',12171:'ldp x14, x16, [x2], #0x10',
          12172:'fmov d26, x2',12173:'ldr x2, [sp, #0x608]',
          12174:'sub x2, x14, x2',12175:'sub x2, x2, #0x10',
          12178:'fmov x2, d26',12179:'fmov x4, d25',12180:'cmp x2, x4',
          12183:'fmov x4, d24',12184:'fmov d25, x4',
          12186:'fmov x2, d24',12187:'fmov x4, d25',12188:'cmp x2, x4'})
for pc,prefix in {11407:'cbnz x17,',11409:'cbz x1,',11411:'cbnz x5,',
                  12084:'b.eq ',12088:'cbz x2,',12170:'b.lo ',12177:'cbnz x17,',
                  12181:'b.lo ',12182:'cbz x11,',12189:'b.lo '}.items():
    op=v.op(pc)
    assert (op.mnemonic+' '+op.op_str).startswith(prefix)

mib=1<<20
assert (544+44)*mib+16384 <= 589*mib
assert 589*mib+16*24 <= 0x24d00000+512 < 0x24d00000+512+16*16 < (544+48)*mib
# The byte producer uses the same floating registers earlier. Nothing in
# the claim, counter cache, composite insertion or collision retry touches them.
for a,b in ((5975,6021),(5904,5915),(6180,6194),(11069,11109),(11758,11765),
            (11245,11259),(11289,11304),(7825,7837),(12080,12103)):
    for i in range(a,b):
        op=v.op(i)
        assert all(v.op(i).reg_name(reg) not in {f'{p}{k}' for p in 'qdv' for k in (24,25,26)}
                   for reg in op.regs_access()[1]),i

assert p16.diff(v)=={12169} and plain.diff(v)=={12163}
p16.expect({12169:'cmp x4, #0x100'})
assert plain.op(12163).mnemonic=='nop'
for img,pc in ((any_pair,12162),(partial,12189),(empty,12190)):
    assert img.diff(v)=={pc}
    img.targets({pc:4886})
assert partial.op(12189).mnemonic=='b.lo'
assert full.diff(v)=={12170}
full.targets({12170:12191,12191:12083,12192:4886})
assert full.op(12191).mnemonic=='b.lo'
assert guard.diff(v)=={12165,12171}
guard.targets({12165:12191,12171:12205,12204:12166,12217:12172})
guard.expect({12191:'ldr x12, [sp, #0x10]',12192:'mov x10, #0x24d00000',
              12193:'add x12, x12, x10',12194:'add x12, x12, #0x200',
              12195:'fmov x4, d24',12196:'cmp x12, x4',12198:'sub x10, x5, x12',
              12199:'cmp x10, #0x80',12201:'tst x10, #0xf',
              12205:'fmov x4, d24',12206:'fmov x5, d25',12207:'sub x12, x5, x4',
              12208:'cmp x12, #0x80',12210:'cmp x2, x4',12212:'cmp x2, x5',
              12214:'tst x2, #0xf'})
for pc,cond in ((12197,'ne'),(12200,'hs'),(12202,'ne'),(12209,'hi'),(12211,'lo'),
                (12213,'hs'),(12215,'ne')):
    assert guard.op(pc).mnemonic=='b.'+cond
    guard.targets({pc:4886})
for src,dst in ((12165,12203),(12171,12216)):
    assert guard.op(dst).bytes==v.op(src).bytes
assert shift.diff(guard)=={12164} and past.diff(guard)=={12171}
shift.targets({12164:12218,12220:12165})
shift.expect({12218:'fmov x5, d25',12219:'add x5, x5, #8'})
past.targets({12171:12218,12219:12205})
past.expect({12218:'fmov x2, d25'})
assert over.diff(guard)=={12169}
over.expect({12169:'cmp x4, #0x100'})
print('Verified composite claim and overflow returns, queue bounds and forced cursor errors')
