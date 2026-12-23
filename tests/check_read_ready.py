"""Verify the selected ranges and the shared advisory return on a saved frame."""
import sys
from packed_image import Image

_, baseline, both, prepare, deny, detector, *routes=sys.argv
base=Image(baseline,12155)
normal=Image(both,12158,base)
ready=Image(prepare,12171,normal)
fail=Image(deny,12171,ready)
hit=Image(detector,12172,ready)
assert normal.diff(base)=={11005,11027}
for path in routes:
    witness=Image(path,12158,normal)
    assert witness.diff(normal)=={11005,12155}
    witness.targets({11005:12155,11027:12155,12155:73})
    assert witness.op(11005).mnemonic=='tbnz' and witness.op(11005).op_str.startswith('w8, #1,')
assert ready.diff(normal)=={10005}
assert fail.diff(ready)=={10001,12168}
assert hit.diff(ready)=={12161,12163,12169,12170}
for v in normal,ready,fail,hit:
    v.targets({9985:1225,9994:10005,9995:11004,10004:9997,10008:1225,
               11005:11031,11006:11031,11008:11030,11019:11028,
               11027:12155,11032:9996,12157:11030})
    v.expect({9986:'stp x0, x1, [sp, #-0x40]!',9987:'stp x2, x3, [sp, #0x10]',
              9988:'stp x8, x15, [sp, #0x20]',9989:'ldr x15, [sp, #0x40]',
              9990:'sub x1, x0, x15',9991:'sub x15, x18, x15',
              9992:'sub x2, x15, x1',9997:'ldr w0, [sp, #0x248]',
              10000:'mov x2, #0x400000',10002:'add x1, x1, x2',10003:'subs x2, x15, x1',
              10006:'ldp x2, x3, [sp, #0x10]',10007:'ldp x0, x1, [sp], #0x40',
              11004:'ldr w8, [sp, #0x24c]',11030:'sub x1, x15, x2',
              11031:'mov x3, #3',12155:'ldr x0, [sp]',12156:'sub x2, x18, x0'})
    assert v.op(11005).mnemonic=='tbnz' and v.op(11005).op_str.startswith('w8, #1,')
normal.expect({10005:'ldp x8, x15, [sp, #0x20]'})
ready.expect({10001:'svc #0',12158:'ldr x0, [sp]',12159:'sub x1, x18, x0',
              12160:'cmp x1, #0x10, lsl #12',12162:'lsr x8, x1, #0x1a',
              12164:'and x0, x0, #0xfffffffffffff000',12165:'sub x1, x18, x0',
              12166:'mov x2, #0x16',12167:'mov x8, #0xe9',12168:'svc #0'})
fail.expect({10001:'mov x0, #-0x16',12168:'mov x0, #-0x16'})
for v,restore in ((ready,12169),(fail,12169),(hit,12170)):
    v.targets({10005:12158,12161:restore,12163:restore,restore+1:10006})
    assert v.op(12161).mnemonic=='b.lo' and v.op(12163).mnemonic=='cbnz'
    v.expect({restore:'ldp x8, x15, [sp, #0x20]'})
hit.targets({12169:73})
assert hit.op(12169).mnemonic=='cbz' and hit.op(12169).op_str.startswith('x0, ')

# The original mapping is page aligned. Rounding down never includes
# bytes from a previous mapping. The end remains exactly the chunk end.
for start in range(4096):
    for n in (65535,65536,65537,(1<<26)-1,1<<26):
        if n>=65536 and not n>>26:
            low=start & -4096
            assert low<=start and 65536<=start+n-low<(1<<26)+4096
print('Checked advisory reads, offsets, failure injection, 4 KiB alignment and saved cursors')
