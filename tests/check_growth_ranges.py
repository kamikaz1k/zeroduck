"""Early overflow must reach every bank and never restart at the primary."""
import sys
from packed_image import Image
from check_fingerprint import check_path

_,base,seven,span,*forced=sys.argv
ref=Image(base,12094)
seven,span=[Image(n,12098,ref) for n in (seven,span)]
assert seven.diff(ref)==set(range(12088,12094))
assert span.diff(seven)=={12091,12092,12093}
assert len(forced) in (2,4)
for v,always in zip((seven,span),forced):
    v.targets({5411:12080,12082:5422,12086:5422,12097:5427})
    v.expect({12081:'cmp w5, #0x31',12087:'mov x13, x14',12088:'eor x5, x10, x9',
              12089:'neg x14, x5',12090:'add x5, x14, x5, lsl #3',
              12094:'ldr x14, [sp, #0x630]',12095:'add x14, x14, #0x400, lsl #12',
              12096:'str xzr, [sp, #0x618]'})
    check_path(v,(12088,))
    forced_image=Image(always,12098,v)
    assert forced_image.diff(v)=={12081}
    forced_image.expect({12081:'cmp w5, #0'})

seven.expect({12091:'lsr x5, x5, #0x2a',12092:'add x5, x5, #1',
              12093:'bfi w13, w5, #0x18, #3'})
span.expect({12091:'lsr x5, x5, #0x14',12092:'mov x13, #0x1000000',
             12093:'add x13, x13, x5, lsl #2'})
# high = hash >> 22. Check both extremes within all seven intervals,
# including residues on either side of each boundary.
for k in range(7):
    left=(k*(1<<42)+6)//7
    right=((k+1)*(1<<42)+6)//7-1
    for high in [left,left+1,right-1,right]:
        assert (7*high)>>42==k
        for low in [0,1,(1<<22)-1]:
            bank=(low*4)|((1+((7*high)>>42))<<24)
            scaled=(1<<24)+4*((7*high)>>20)
            for index in (bank,scaled):
                assert index%4==0 and (k+1)<<24 <= index < (k+2)<<24
assert (7*((1<<42)-1)) < (1<<45)
if len(forced)==4:
    blend=Image(forced[2],12098,span)
    assert blend.diff(span)=={12087,12088}
    blend.expect({12084:'sub x14, x5, #0x10',12085:'lsr x5, x14, #0x18',
                  12087:'eor x5, x10, x9',12088:'eor x5, x5, x14, lsl #18'})
    check_path(blend,(12087,))
    test=Image(forced[3],12098,blend)
    assert test.diff(blend)=={12081}
    test.expect({12081:'cmp w5, #0'})
    for i in (0,1,(1<<22)-1):
        for h in (0,1,(1<<42)-1):
            mixed=h^((4*i)<<18)
            assert 0<=mixed<(1<<42)
            assert 0<=((7*mixed)>>20)<7*(1<<22)
print('Verified both overflow routes and all seven bank transitions')
