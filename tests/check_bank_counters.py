"""Check untimed per-worker observations of the three immutable probe ranges."""
import sys
from packed_image import Image

base=Image(sys.argv[1],12155)
v=Image(sys.argv[2],12231,base)
hooks={5407:12155,5429:12166,5430:12176,8992:12187,5451:12197,5452:12208,10249:12219}
assert v.diff(base)==set(hooks)
v.targets(hooks)
for k,entry in enumerate((12155,12166,12176,12187,12198,12208)):
    off=0x340+8*k
    v.expect({entry:'ldr x5, [sp, #0x3a8]',
              entry+2:'ldr x14, [sp, #0x618]',
              entry+3:'sub x14, x14, #0x10',
              entry+4:'ubfx x14, x14, #0x18, #2',
              entry+5:'add x5, x5, x14, lsl #6',
              entry+6:f'ldr x14, [x5, #{off:#x}]',
              entry+7:'add x14, x14, #1',
              entry+8:f'str x14, [x5, #{off:#x}]'})
    v.targets({entry+1:entry+9})
    assert v.op(entry+1).mnemonic=='cbz' and v.op(entry+1).op_str.startswith('x5, ')
    for pc in range(entry,entry+9):
        op=v.op(pc)
        assert {op.reg_name(x) for x in op.regs_access()[1]}<={'x5','x14'}

# Each index specifier below is the exclusive end of a four-slot run.
# First start in [0, 16 MiB), second in [16 MiB, 48 MiB). The final
# run clears its switch and the subtraction underflows to select 3.
for i in (0,(1<<21)-1,1<<21,(1<<22)-1):
    for limit,bank in ((4*(i+4),0),(4*((1<<22)+2*i+4),1+(i>>21)),(0,3)):
        assert ((limit-16)>>24)&3 == bank
v.expect({6159:'add x5, x13, #4',6160:'lsl x5, x5, #2',6161:'str x5, [sp, #0x618]',
          6171:'str xzr, [sp, #0x618]',12070:'add x5, x13, #0x10',
          12071:'str x5, [sp, #0x618]',12164:'ldar w15, [x13]',
          5448:'ldaxr w2, [x13]',5450:'stlxr w5, w14, [x13]',
          12219:'mov x9, #0',12220:'add x1, x19, x9, lsl #12',
          12221:'add x1, x1, #0x340',12222:'mov x2, #0x100',
          12223:'mov x0, #2',12224:'mov x8, #0x40',12225:'svc #0',
          12226:'add x9, x9, #1',12227:'cmp x9, x20'})
v.targets({12165:5408,12175:5644,12186:5431,12196:5704,12197:5448,
           12207:5452,12218:5453,12228:12220,12230:10250})
assert v.op(12197).mnemonic=='cbnz' and v.op(12197).op_str.startswith('w5, ')
for pc,orig in [(12164,5407),(12185,5430),(12217,5452),(12229,10249)]:
    assert v.op(pc).bytes==base.op(orig).bytes
assert 784+8<=0x340<=0x440<=4096
print('Verified six events, all bank bounds, unmodified retry and producer trace range')
