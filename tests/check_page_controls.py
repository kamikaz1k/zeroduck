"""All combined controls preserve the page fix and four secondary probes."""
import sys
from packed_image import Image
from check_fingerprint import check_path
from check_page_order import check_order
from check_null_marker import check_marker


def check_match(v,start):
    v.targets({10157:start,start+2:5422,start+3:5452,start+6:10148})
    v.expect({start:'umaxv b0, v0.16b',start+1:'fmov w14, s0',
              start+4:'subs x14, x2, #0x10',start+5:'csel x14, x14, xzr, hs'})
    assert v.op(start+2).mnemonic=='cbnz' and v.op(start+2).op_str.startswith('w14, ')
    assert v.op(start+3).mnemonic=='cbz' and v.op(start+3).op_str.startswith('x2, ')


if __name__=='__main__':
    _,base,offsets,marker,cover,first,second,third,fourth=sys.argv
    base=Image(base,12080)
    c=Image(offsets,12134,base)
    n=Image(marker,12155,base)
    paired=Image(cover,12087,base)
    a=Image(first,12134,c)
    b=Image(second,12155,n)
    m=Image(third,12087,paired)
    both=Image(fourth,12162,b)
    assert a.diff(c)==b.diff(n)=={11934,11967,11982,12070,12075}
    assert a.diff(base)=={6092,7836,11263,11264,11301,11411}
    assert b.diff(a)==n.diff(c)
    assert m.diff(paired)=={11934,11967,11982}
    assert both.diff(b)==m.diff(base)==set(range(10148,10158))
    assert m.body[10148*4:10157*4]==both.body[10148*4:10157*4]
    for v in (a,b,m,both):
        check_order(v)
        check_path(v)
        v.expect({12070:'add x5, x13, #0x10',12075:'sub x13, x13, #0'})
    check_marker(b)
    check_marker(both)
    check_match(m,12080)
    check_match(both,12155)
    print('Verified the paired and isolated controls with the page repair and four secondary probes')
