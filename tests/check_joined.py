"""Audit the three payload comparison loops on the combined byte reader."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def check(root):
    base=Image(root/'direct-index-next',12206)
    pair=Image(root/'joined-pair',12213,base)
    wide=Image(root/'joined-wide',12234,base)
    lazy=Image(root/'joined-lazy',12210,base)
    assert pair.diff(base)==lazy.diff(base)==set(range(10148,10158))
    assert wide.diff(base)=={10147}
    # The two earlier loops have independent instruction-level audits.
    # Check every nonbranch, then every target including external exits.
    for v,original,n,skip,edges in [
        (pair,'page-compared',7,10157,{10157:12206,12208:5422,12209:5452,12212:10148}),
        (wide,'compare-lines',28,10147,{10147:12206,12208:10148,12229:5422,12230:5452,12233:12206})]:
        old=Image(root/original,12155+n)
        v.targets(edges)
        for i in [*range(10147,10158),*range(12206,12206+n)]:
            a,b=v.op(i),old.op(i-51 if i>=12206 else i)
            if i in edges:
                assert a.mnemonic==b.mnemonic and a.op_str.split(',')[:-1]==b.op_str.split(',')[:-1]
            else:
                assert i!=skip and a.bytes==b.bytes
    lazy.targets({10153:12206,10156:10149,12208:5422,12209:5452})
    lazy.expect({10148:'movi v2.16b, #0',10149:'ldr q0, [x0, x14]',
                 10150:'ldr q1, [x5, x14]',10151:'eor v0.16b, v0.16b, v1.16b',
                 10152:'orr v2.16b, v2.16b, v0.16b',
                 10154:'subs x14, x14, #0x10',10155:'csel x14, x14, xzr, hs',
                 12206:'umaxv b0, v2.16b',12207:'fmov w2, s0'})
    assert lazy.op(10153).mnemonic=='cbz' and lazy.op(10153).op_str.startswith('x14, ')
    assert lazy.op(12208).mnemonic=='cbnz' and lazy.op(12208).op_str.startswith('w2, ')
    for pc in (10156,12209):
        assert lazy.op(pc).mnemonic=='b'
    for suffix,v in [('pair',pair),('wide',wide),('lazy',lazy)]:
        f=Image(root/('clash-'+suffix),len(v.body)//4,v)
        assert f.diff(v)=={6157,6158}
        f.expect({6157:'mov x10, #0',6158:'mov x13, #0'})
        for img in v,f:
            check_path(img)
            img.targets({8991:5422,5704:10143,10145:10561})
            img.expect({8989:'ldr w5, [x15]',8990:'cmp w5, w9',10144:'subs x2, x9, #0x10',
                        10146:'mov x14, x2',5452:'add x10, x0, x9'})
    bad=Image(root/'clash-partial',12210,lazy)
    assert bad.diff(Image(root/'clash-lazy',12210))=={10152}
    bad.expect({10152:'mov v2.16b, v0.16b'})
    # Independent range check through the largest allowed value.
    for size in (*range(16,8193),2**20-1,2**20):
        previous=size
        start=size-16
        while True:
            assert 0<=start and previous<=start+16<=size
            if start==0:
                break
            previous,start=start,max(0,start-16)
    print('Verified paired, wide and single-reduction equality on the combined reader')


if __name__=='__main__':
    check(Path(sys.argv[1]))
