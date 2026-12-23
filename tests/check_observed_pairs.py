"""No counters in the timed reader. Test the packed diagnostic hook sites."""
import sys
from packed_image import Image

paths=sys.argv[1:]
assert len(paths)==6
starts=[12193,12200,12206,12212,12218,12224,12230,12237]
hooks={11109:12193,12170:12200,12165:12206,11112:12212,11132:12218,
       11136:12224,11125:12230,12171:12237,10249:12244}
body=None
for n,path,trace in zip((12183,12191,12193),paths[:3],paths[3:]):
    base=Image(path,n)
    v=Image(trace,12263,base)
    assert v.diff(base)==set(hooks)
    assert all(v.op(pc).mnemonic=='nop' for pc in range(n,12193))
    v.targets(hooks)
    v.targets({12199:11110,12205:11413,12211:11113,12217:11113,12223:11413,
               12229:6180,12236:11126,12243:12172,12253:12245,12255:12261,
               12262:10250})
    if body is None:
        body=v.body[12193*4:]
    assert body==v.body[12193*4:]
    for k,entry in enumerate(starts):
        off=0x340+8*k
        v.expect({entry:'ldr x12, [sp, #0x3a8]',entry+2:f'ldr x2, [x12, #{off:#x}]',
                  entry+3:'add x2, x2, #1',entry+4:f'str x2, [x12, #{off:#x}]'})
        v.targets({entry+1:entry+5})
        assert v.op(entry+1).mnemonic=='cbz' and v.op(entry+1).op_str.startswith('x12, ')
        for pc in range(entry,entry+5):
            op=v.op(pc)
            assert {op.reg_name(x) for x in op.regs_access()[1]}<={'x12','x2'}
    # No logging inside the exclusive sequence. X12 and X2 are
    # scratch before reservation and dead at the worker return.
    for pc in range(11119,11125):
        assert v.op(pc).bytes==base.op(pc).bytes
    for here,there in ((12198,11109),(12235,11125),(12242,12171),(12261,10249)):
        assert v.op(here).bytes==base.op(there).bytes
    v.expect({11126:'ldr x12, [x1, #0x98]',11130:'stp x14, x16, [x10], #0x10',
              11131:'str x10, [x5]',12172:'ldr w12, [x10, #0x200]',
              12244:'mov x9, #0',12245:'add x1, x19, x9, lsl #12',
              12246:'add x1, x1, #0x340',12247:'mov x2, #0x40',
              12248:'mov x0, #2',12249:'mov x8, #0x40',12250:'svc #0',
              12251:'add x9, x9, #1',12252:'cmp x9, x20',
              12254:'ldr x1, [sp, #0x648]',12256:'add x1, x1, #1, lsl #12',
              12257:'mov x2, #0x200',12258:'mov x0, #2',12259:'mov x8, #0x40',
              12260:'svc #0'})
    assert 784+8<=0x340<0x340+64<4096
    assert 64*8==512 and 4096+512<4<<20
print('Verified eight per-worker pair events, exclusive sequence and 64 partition lengths')
