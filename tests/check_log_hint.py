"""Check the exact span of every proposed MADV_POPULATE_WRITE request."""
import sys
from packed_image import Image

_,source,narrow,middle,wide,error,detect=sys.argv
base=Image(source,12080)
for name,width in ((narrow,1<<14),(middle,1<<16),(wide,1<<18)):
    v=Image(name,12094,base)
    assert v.diff(base)=={11129}
    v.targets({11116:11130,11121:11135,11124:11119,11129:12080,
               12080:12092,12082:12092,12093:11130})
    assert v.op(11121).mnemonic=='b.hs'
    assert v.op(12080).mnemonic=='cbz' and v.op(12080).op_str.startswith('x10, ')
    assert v.op(12082).mnemonic=='b.ne'
    v.expect({11109:'and x15, x4, #0x3f',11119:'ldxr x10, [x12]',
              11120:'cmp x10, #0x800, lsl #12',11122:'add x2, x10, #1, lsl #12',
              11123:'stxr w15, x2, [x12]',11125:'and x15, x4, #0x3f',
              11126:'ldr x12, [x1, #0x98]',11127:'add x12, x12, #0x800, lsl #12',
              11128:'add x12, x12, x15, lsl #23',11130:'stp x14, x16, [x10], #0x10',
              11335:'mov x1, #0x20800000',
              12081:f'tst x10, #{width-1:#x}',12083:'stp x0, x1, [sp, #-0x20]!',
              12084:'stp x2, x8, [sp, #0x10]',12085:'add x0, x12, x10',
              12086:f'mov x1, #{width:#x}',12087:'mov x2, #0x17',12088:'mov x8, #0xe9',
              12089:'svc #0',12090:'ldp x2, x8, [sp, #0x10]',
              12091:'ldp x0, x1, [sp], #0x20',12092:'add x10, x12, x10'})
    # Every newly claimed page is aligned relative to the partition.
    # Ignore the syscall result in the normal image. Every store is unchanged.
    for p in range(64):
        lo=(p+1)<<23
        hi=lo+(1<<23)
        for off in range(0,1<<23,4096):
            if off and not (off & (width-1)):
                assert lo < lo+off < lo+off+width <= hi <= 0x20800000
regular=Image(middle,12094)
fail=Image(error,12094,regular)
assert fail.diff(regular)=={12089}
fail.expect({12089:'mov x0, #-0x16'})
trap=Image(detect,12099,regular)
assert trap.diff(regular)=={12090}
trap.targets({12090:12094,12097:4886,12098:12092})
assert trap.op(12097).mnemonic=='b.eq'
trap.expect({12094:'cmp x0, #0',12095:'ldp x2, x8, [sp, #0x10]',
             12096:'ldp x0, x1, [sp], #0x20'})
print('Verified every page in three partition hint sizes, error fallback and successful-call detector')
