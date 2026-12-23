"""Verify reducer ownership, complete waits and deterministic failure controls."""
import sys
from packed_image import Image, cs

prev = Image(sys.argv[1], 10972)
v = Image(sys.argv[2], 11004, prev)
assert v.diff(prev) == {9732,10257,10265,10273,10280,10296,10348}
assert len(list(cs.disasm(v.body[10972*4:],10972*4))) == 32
v.targets({9731:9698,9732:10972,10972:2487,10975:2489,
           2503:2511,2508:2497,2509:2511,2510:10249,10250:6786,10253:6786,
           10257:10976,10979:10987,10983:10987,10986:10259,10264:10270,10265:10987,
           10268:10257,10989:10270,10273:10990,10990:10282,10992:10274,10280:10993,
           10994:10282,10296:10995,10995:10341,10997:10297,10297:10341,
           10344:10247,10348:10998,10998:1512,11001:6786,11003:2497})
# Only after a successful shared clone may the parent save X1. A zero-initialized
# slot for a private child cannot point into that child's private address space.
v.expect({9730:'svc #0',9731:'tbnz x0, #0x3f, #0x9788',10973:'add x9, x19, x20, lsl #12',
          10974:'str x1, [x9, #0x298]',10976:'add x9, x19, x20, lsl #12',
          10977:'ldr x1, [x9, #0x298]',10978:'mov x26, #0',10980:'ldr x26, [x1, #0x240]',
          10981:'add x9, x20, #1',10982:'cmp x9, x22',10984:'mov x28, #0',
          10985:'mov x0, #0x111',10987:'mov x28, x22',10988:'mov x0, #0',
          10254:'str xzr, [x0, #0x80]',10255:'mov x22, x20',10256:'mov x20, #0',
          10259:'mov x2, #0',10260:'mov x3, #0',10261:'mov x4, #0',10262:'mov x8, #0xdc',
          10263:'svc #0',10266:'add x20, x20, #1',10270:'add x27, x19, x20, lsl #12',
          10271:'ldr x25, [sp, #0x640]',10272:'ldr x7, [x27]',10991:'mov x1, #0x1000000',
          10993:'mov x26, #0',10996:'ldr x1, [x25, #0x88]',10346:'str x7, [x27]',
          10999:'mov x27, x20',11000:'mov x20, x28',11002:'mov x26, #0',
          2498:'add x1, sp, #0x3a0',2504:'ldr w9, [sp, #0x3a0]',2506:'mov x26, #1',
          2507:'subs x27, x27, #1',106:'mov x1, #0x29000000',1968:'str x0, [sp, #0x240]'})
for pc, mnemonic, reg in [(10972,'cbz','x0'),(10979,'cbz','x1'),(10983,'b.hs',''),
                          (10265,'tbnz','x0, #0x3f'),(10280,'tbnz','x0, #0x3f'),
                          (10990,'cbnz','x26'),(10995,'cbz','x26'),(10998,'cbz','x28'),
                          (11001,'cbz','x27')]:
    op = v.op(pc)
    assert op.mnemonic==mnemonic and op.op_str.startswith(reg), pc
# No reducer or shared replay can clobber the number launched (X20), the
# result base (X19) or the coordinator's original producer count (X28).
for start,end in [(10270,10348),(10353,10356),(5832,5871),(5876,5882),
                  (6050,6058),(6536,6548),(9640,9673),(10990,10998)]:
    for pc in range(start,end):
        op = v.op(pc)
        writes = {op.reg_name(r) for r in op.regs_access()[1]}
        assert not writes.intersection({f'{p}{i}' for p in 'xw' for i in (19,20,28)}), pc
assert 0x290+8 <= 0x298 and 0x298+8 <= 0x300
assert 7*4096+0x298+8 <= 32768
assert 2**21 * 8 <= 16<<20 < 656<<20

none, part, empty, late, private = [
    Image(path,n,v) for path,n in zip(sys.argv[3:],[11004,11010,11004,11006,11004],strict=True)]
assert none.diff(v)=={10263}
none.expect({10263:'mov x0, #-0xc'})
assert part.diff(v)=={10263}
part.targets({10263:11004,11005:11008,11007:10264,11009:10264})
part.expect({11004:'cmp x20, #2',11006:'svc #0',11008:'mov x0, #-0xc'})
assert empty.diff(v)=={10977,10279}
empty.expect({10977:'mov x1, #0',10279:'mov x0, #-0xc'})
assert late.diff(v)=={10348}
late.targets({10348:11004,11004:73,11005:10998})
assert private.diff(v)=={9673}
private.targets({9673:9698})
print('Verified reducer stack ownership, scratch reuse, partial launches and all failure controls')
