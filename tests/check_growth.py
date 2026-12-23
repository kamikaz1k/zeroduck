"""Check collision routing on immutable slots, including late first occupants."""
import sys

from packed_image import Image
from check_fingerprint import check_path


def verify(v,variant):
    # A published slot never changes. A different tag is enough to move on,
    # never enough to establish equality. CAS loss must retry that same slot.
    check_path(v,(12090,) if variant=='hash' else ())
    v.expect({5407:'ldar w15, [x13]',5409:'eor w5, w15, w10',5410:'tst w5, #0x1f',
              5434:'lsl w14, w14, #2',5435:'bfxil w14, w10, #0, #5',
              5448:'ldaxr w2, [x13]',5450:'stlxr w5, w14, [x13]',
              6157:'eor x10, x9, x13, lsr #22',6158:'and x13, x13, #0x3fffff',
              6159:'add x5, x13, #4',6160:'lsl x5, x5, #2',6161:'str x5, [sp, #0x618]',
              6171:'str xzr, [sp, #0x618]',6172:'and x13, x13, #0x7ffffff',
              12067:'add x13, x13, x13',12068:'mov x5, #0x1000000',
              12069:'add x13, x13, x5',12070:'add x5, x13, #0x10',
              12071:'str x5, [sp, #0x618]',
              12080:'lsr w5, w15, #0x18',12081:'cmp w5, #0x31',
              12083:'ldr x5, [sp, #0x618]',12084:'sub x14, x5, #0x10',
              12085:'lsr x5, x14, #0x18',12087:'mov x13, x14',
              12088:'ldr x14, [sp, #0x630]',12089:'add x14, x14, #0x400, lsl #12'})
    v.targets({5408:5429,5411:12080,5412:5430,5449:5407,5451:5448,
               12082:5422,12086:5422})
    for pc,op in ((5411,'b.ne'), (12082,'b.lo'), (12086,'cbnz')):
        assert v.op(pc).mnemonic==op
    if variant=='hash':
        v.expect({12090:'eor x5, x10, x9',12091:'bfi w13, w5, #0x18, #3',
                  12092:'str xzr, [sp, #0x618]'})
        v.targets({12093:5427})
    else:
        v.targets({12090:12067 if variant=='near' else 12077})


if __name__=='__main__':
    _,origin,*names=sys.argv
    assert len(names)==7
    src=Image(origin,12080)
    for j,(variant,size) in enumerate([('near',12091),('wide',12091),('hash',12094)]):
        normal=Image(names[j],size,src)
        assert normal.diff(src)=={5411}
        verify(normal,variant)
        always=Image(names[j+3],size,normal)
        assert always.diff(normal)=={12081}
        always.expect({12081:'cmp w5, #0'})
    detector=Image(names[6],12094,normal)
    assert detector.diff(normal)=={12087}
    detector.targets({12087:4886})

    # Check threshold and arithmetic wrap at both ends. In every secondary
    # or final run, including a full-table wrap, routing must be disabled.
    for start in [0,4,8,2**24-16,2**24-8,2**24-4]:
        for limit,can_switch in [(start+16,True),(2**24+2*start+16,False),(0,False)]:
            diff=(limit-16)%(1<<64)
            assert (diff>>24==0)==can_switch
            if can_switch:
                assert diff==start
                for extra in range(8):
                    index=(diff|(extra<<24))
                    assert index%4==0 and index+4 <= 1<<27
        assert (2*start+(1<<24))+16 < 1<<27
        assert 0 <= (-5*start-4)%(1<<27) < 1<<27
    for mb in (132,195,196,1023):
        for tag in range(32):
            for tail in (0,(1<<20)-8):
                offset=(mb<<20)+tail
                encoded=(offset<<2)|tag
                assert encoded>>5<<3==offset
                assert (encoded>>24>=49)==(mb>=196)
    print('Verified immutable growth decisions, range boundaries, tag recovery and wraparound')
