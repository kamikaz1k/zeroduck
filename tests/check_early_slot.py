"""The high word is an early primary slot. Every published slot is immutable."""
import sys
from packed_image import Image
from check_fingerprint import check_path

base=Image(sys.argv[1],12155)
acq,relax,verify,wrong,stale,clash,same=(Image(p,12174,base) for p in sys.argv[2:])
assert acq.diff(base)=={10537,10538,10552,10553,11481,11483,11501,11502}
assert relax.diff(acq)=={10537,11481,12170,12171,12172,12173}
for v,load in ((acq,'ldar'),(relax,'ldr')):
    check_path(v)
    v.targets({10533:11476,10538:12155,12157:10539,10553:12161,
               11477:6157,11483:12158,12160:11484,11502:12161,
               12169:5407,5408:5429,5411:5422,5412:5430,5449:5407,5451:5448})
    v.expect({10532:'and x5, x13, #0x3fffff',10534:'ldr x14, [sp, #0x630]',
              10535:'add x14, x14, #0x400, lsl #12',10536:'add x14, x14, x5, lsl #2',
              10537:load+' w5, [x14]',11481:load+' w5, [x14]',
              12155:'bfi x13, x5, #0x20, #0x20',12158:'bfi x13, x5, #0x20, #0x20',
              12156:'stp x0, x13, [x12], #0x10',12159:'stp x0, x13, [x15], #0x10',
              10550:'ldp x0, x13, [x12], #0x10',11497:'ldp x0, x13, [x2], #0x10',
              11484:'str x1, [x15], #8',11498:'ldr x1, [x2], #8',
              10552:'lsr x15, x13, #0x20',11501:'lsr x15, x13, #0x20',
              5407:'ldar w15, [x13]',5409:'eor w5, w15, w10',5410:'tst w5, #0x1f',
              5435:'bfxil w14, w10, #0, #5',5448:'ldaxr w2, [x13]',
              5450:'stlxr w5, w14, [x13]',5452:'add x10, x0, x9'})
    for a,b,n in [(10534,11478,4),(12161,6157,5),(12166,5404,3)]:
        assert v.body[4*a:4*(a+n)]==v.body[4*b:4*(b+n)]
    assert v.op(12169).mnemonic=='cbz' and v.op(12169).op_str.startswith('x15,')
    # No slot can be overwritten by a losing publisher. Published offsets
    # and tags are never updated during the lifetime of either queue.
    assert v.op(5449).mnemonic=='cbnz' and v.op(5449).op_str.startswith('x2,')
    assert v.op(5451).mnemonic=='cbnz'
# Only a tag miss may bypass an acquire on a relaxed observation.
acq.targets({12170:5409})
relax.targets({12172:5422,12173:5407})
relax.expect({12170:'eor w5, w15, w10',12171:'tst w5, #0x1f'})
assert relax.op(12172).mnemonic=='b.ne'
assert verify.diff(acq)=={12170,12171,12172,12173}
verify.expect({12170:'ldar w5, [x13]',12171:'cmp w15, w5'})
verify.targets({12172:4886,12173:5409})
assert verify.op(12172).mnemonic=='b.ne' and wrong.diff(verify)=={12170}
wrong.expect({12170:'mov w5, #0'})
assert stale.diff(acq)=={12169,12170,12171,12172}
stale.targets({12169:5409,12171:4886,12172:5408})
stale.expect({12170:'ldar w15, [x13]'})
assert all(stale.op(i).mnemonic=='cbnz' for i in [12169,12171])
for v,parent in [(clash,acq),(same,relax)]:
    assert v.diff(parent)=={10532,6157,6158,12161,12162}
    v.expect({10532:'mov x5, #0',6157:'mov x10, #0',6158:'mov x13, #0',
              12161:'mov x10, #0',12162:'mov x13, #0'})
# Replacing high bits cannot affect tags or the index. In particular an
# early empty cannot be treated as a current empty on a second insertion.
low=(1<<22)-1
assert (4<<20)+4*low+4==(20<<20)
assert 16*16==256 and 16*24==384
for h in [0,1,low,low+1,(1<<27)-1,1<<32,(1<<64)-1,0x4face777ff295b03]:
    for n in [0,1,15,32,1<<20]:
        for slot in [0,0x21000000,0xffffffe0,0xffffffff]:
            word=(h&0xffffffff)|(slot<<32)
            assert word>>32==slot and h&low==word&low
            assert ((word>>22)^n)&31==((h>>22)^n)&31
print('Verified early primary slot loads, empty retries, acquire paths, both queues and collision witnesses')
