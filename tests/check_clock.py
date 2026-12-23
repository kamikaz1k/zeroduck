"""Audit the separate Linux ARM64 time source used by both engines."""
import sys
from packed_image import Image,cs

v = Image(sys.argv[1],38)
assert len(list(cs.disasm(v.body,0))) == 38
v.targets({6:36,8:35,13:35,27:22,34:1})
v.expect({0:'sub sp, sp, #0x40',2:'mov x1, sp',3:'mov x2, #1',4:'mov x8, #0x3f',
          9:'mov x0, #1',10:'mov x1, sp',11:'mov x8, #0x71',14:'ldp x0, x1, [sp]',
          15:'mov x2, #0x3e8',16:'udiv x1, x1, x2',17:'mul x0, x0, x2',
          18:'madd x0, x0, x2, x1',19:'add x1, sp, #0x40',20:'mov x3, #0xa',
          22:'udiv x4, x0, x3',23:'msub x5, x4, x3, x0',24:'add x5, x5, #0x30',
          29:'sub x2, x2, x1',30:'mov x0, #1',31:'mov x8, #0x40',33:'cmp x0, x2',
          35:'mov x0, #2',36:'mov x8, #0x5d'})
assert [i for i in range(38) if v.op(i).mnemonic=='svc']==[5,12,32,37]
assert len(str(2**64-1))+1<=64-16
print('Verified monotonic timer syscalls and microsecond conversion')
