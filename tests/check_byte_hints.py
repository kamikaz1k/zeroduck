"""Bound the lookahead and require a full acquire before any payload use."""
import sys
from packed_image import Image
from check_fingerprint import check_path

_,source,tag,fetch,both=sys.argv
base=Image(source,12080)
late=Image(tag,12080,base)
ahead=Image(fetch,12098,base)
scout=Image(both,12098,ahead)
assert late.diff(base)==scout.diff(ahead)=={5407,5412,5437,5438}
assert ahead.diff(base)==scout.diff(late)=={10552,11501}
for v in (late,ahead,scout):
    check_path(v)
    v.expect({5448:'ldaxr w2, [x13]',5450:'stlxr w5, w14, [x13]',
              5409:'eor w5, w15, w10',5410:'tst w5, #0x1f',
              5430:'lsr w15, w15, #5',8989:'ldr w5, [x15]'})
    v.targets({5408:5429,5411:5422,5431:8987,5449:5407,5451:5448})
for v in (late,scout):
    v.expect({5407:'ldr w15, [x13]',5437:'ldar w15, [x13]'})
    v.targets({5412:5437,5438:5430})
    # Nonzero slots are immutable. An apparent empty slot still goes
    # through the same atomic check-and-publish sequence on collision.
    assert v.op(5408).mnemonic=='cbz' and v.op(5411).mnemonic=='b.ne'
    assert v.op(5412).mnemonic==v.op(5438).mnemonic=='b'
for v in (ahead,scout):
    v.targets({10552:12080,11501:12085,12083:6157,12084:12089,12088:6157,12097:6157})
    assert v.op(12083).mnemonic==v.op(12088).mnemonic=='b.hs'
    v.expect({10548:'fmov d26, x12',10550:'ldp x0, x13, [x12], #0x10',
              11485:'fmov d25, x15',11497:'ldp x0, x13, [x2], #0x10',
              11498:'ldr x1, [x2], #8',6157:'eor x10, x9, x13, lsr #22',
              12080:'fmov x14, d26',12081:'add x5, x12, #0x30',
              12082:'cmp x5, x14',12085:'fmov x14, d25',
              12086:'add x5, x2, #0x48',12087:'cmp x5, x14',
              12089:'ldr x15, [x5, #8]',12090:'ldr x14, [sp, #0x630]',
              12091:'add x5, x14, #0x400, lsl #12',12092:'and x15, x15, #0x3fffff',
              12093:'ldr w5, [x5, x15, lsl #2]',12094:'lsr w5, w5, #5',
              12095:'add x5, x14, x5, lsl #3',12096:'prfm pldl1keep, [x5]'})
    for stride in (16,24):
        for size in range(1,17):
            for current in range(size):
                predicted=(current+1)*stride+3*stride
                if predicted<size*stride:
                    assert predicted+16<=size*stride
    assert (0xffffffff>>5)*8+8 == 1<<30
    assert (4<<20) + (1<<22)*4 <= 132<<20
print('Verified exact publication and payload acquisition, queue spans and address limits')
