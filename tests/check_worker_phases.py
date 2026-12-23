"""Untimed counter reads and bounds of the per-worker phase records."""
import sys

from packed_image import Image

base = Image(sys.argv[1],12155)
v = Image(sys.argv[2],12216,base)
hooks = {1573:12186,2477:12155,2513:12158,6786:12195,8887:12162,
         8897:12166,10270:12170,10292:12174,10347:12182}
assert v.diff(base) == set(hooks)
v.targets(hooks)
v.targets({12157:4638,12161:11572,12165:8888,12169:74,12173:10271,
           12181:10293,12185:10348,12188:12194,12194:1574,12211:12203,
           12215:7310,10253:6786,11052:6786,11001:6786,1575:1581})
for pc,src in ((12162,8887),(12170,10270),(12174,10292),(12184,10347),(12186,1573)):
    assert v.op(pc).bytes==base.op(src).bytes
v.expect({1944:'str xzr, [sp, #0x3a8]',12155:'mrs x20, cntvct_el0',
          12156:'str x20, [x19, #0x340]',4638:'mov x20, #0',
          12158:'add x9, x19, x20, lsl #12',12159:'mrs x12, cntvct_el0',
          12160:'str x12, [x9, #0x348]',11572:'add x9, x19, #0x2a0',
          11573:'mov x12, #0x40',12163:'mrs x10, cntvct_el0',
          12164:'str x10, [x9, #0x350]',8888:'add x10, x19, #0x180',
          12166:'mrs x9, cntvct_el0',12167:'ldr x10, [sp, #0x3a8]',
          12168:'str x9, [x10, #0x358]',12171:'mrs x25, cntvct_el0',
          12172:'str x25, [x27, #0x360]',10271:'ldr x25, [sp, #0x640]',
          12175:'ldr x0, [x27, #0x368]',12176:'add x0, x0, x12',
          12177:'str x0, [x27, #0x368]',12178:'ldr x0, [x27, #0x370]',
          12179:'add x0, x0, #1',12180:'str x0, [x27, #0x370]',
          11150:'ldr x0, [sp, #0x640]',12182:'mrs x0, cntvct_el0',
          12183:'str x0, [x27, #0x378]',12187:'ldr x2, [sp, #0x3a8]',
          12189:'mrs x0, cntvct_el0',12190:'str x0, [x2, #0x390]',
          12191:'ldr x0, [x2, #0x398]',12193:'str x0, [x2, #0x398]',
          1581:'mov x0, #-0x64',1582:'mov x2, #0',
          12195:'stp x0, x1, [sp, #-0x30]!',12198:'mrs x0, cntvct_el0',
          12199:'mrs x1, cntfrq_el0',12200:'add x9, x19, #0x380',
          12201:'stp x0, x1, [x9]',12203:'add x1, x19, x9, lsl #12',
          12204:'add x1, x1, #0x340',12205:'mov x2, #0x60',12206:'mov x0, #2',
          12207:'mov x8, #0x40',12208:'svc #0',12210:'cmp x9, x20',
          12214:'ldp x0, x1, [sp], #0x30'})
assert 784+8 <= 0x340 and 0x340+12*8 == 0x3a0 < 4096
assert v.op(12188).mnemonic=='cbz' and v.op(12188).op_str.startswith('x2, ')
assert v.op(12211).mnemonic=='b.lo'
for pc in range(12155,12195):
    op=v.op(pc)
    assert op.mnemonic not in ('svc','bl','br','blr')
    assert 'nzcv' not in {op.reg_name(x) for x in op.regs_access()[1]}
print('Verified nine timing hooks and 96-byte private records, parent-only diagnostics')
