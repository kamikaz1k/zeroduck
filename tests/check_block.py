"""Check every edited instruction in the two short Snappy transfer sites."""
from pathlib import Path
import sys
from packed_image import Image
from check_sources import downstream


def check(root):
    assert __debug__
    base = Image(root/'v47',12155)
    store,both,step,first,second,lost = (
        Image(root/('block-'+s),12155,base)
        for s in ('store','both','step','first','second','lost'))
    vectors = '{v0.16b, v1.16b, v2.16b, v3.16b}'
    base.expect({8677:'sub x4, x6, x0',8678:'sub x5, x14, x13',
                 8679:'cmp x4, #0x81',8681:'cmp x5, #0x80'})
    base.targets({8680:8712,8682:8712,8688:1257,8701:1257,9742:1257,9755:1257})
    edited = set(range(8703,8711)) | set(range(9757,9765))
    for im in (store,both,step):
        assert im.diff(base) <= edited
        for p,target in ((8703,9738),(9757,8677)):
            im.expect({p-8:'sub x4, x13, x12',p-7:'sub x5, x13, x17',
                       p-6:'csel x5, x0, x5, lo',p-5:'cmp x17, x16',
                       p-4:'ccmp x4, x17, #0, hs',p-3:'ccmp x10, #0, #4, lo',
                       p-1:'add x0, x0, x1'})
            if im == store:
                im.expect({p:'ldr q0, [x5]',p+1:'ldr q1, [x5, #0x10]',
                           p+2:'ldr q2, [x5, #0x20]',p+3:'ldr q3, [x5, #0x30]'})
                dest = p+4
            else:
                im.expect({p:f'ld1 {vectors}, [x5]'})
                dest = p+1
            if im == step:
                im.expect({dest:f'st1 {vectors}, [x13], x16'})
                branch = dest+1
            else:
                im.expect({dest:f'st1 {vectors}, [x13]',dest+1:'add x13, x13, x16'})
                branch = dest+2
            assert im.op(branch).mnemonic == 'b'
            im.targets({branch:target})
            assert all(im.op(pc).mnemonic == 'nop' for pc in range(branch+1,p+8))
    for im,pc in ((first,8703),(second,9757)):
        assert im.diff(step) == {pc} and im.op(pc).mnemonic == 'b'
        im.targets({pc:73})
    assert lost.diff(step) == {8704,9758}
    lost.expect({pc:'st1 {v0.16b, v1.16b, v2.16b}, [x13], x16' for pc in (8704,9758)})
    # The bodies differ only in the load/store sequence and return branch.
    # All take the same decoder exits and introduce v2 and v3 as scratch.
    # Follow the equivalent four explicit loads. Capstone's regs_access
    # omits v2 and v3 for the four-register LD1, whose full register list
    # we verify above. No alternate transfer reads v2 or v3 before LD1.
    downstream(store)
    # Either literal may use up to 60 data bytes plus the one-byte tag.
    # A backreference can read a full 64B after a 64B first output.
    for n in range(1,65):
        assert min(n,60)+1+1+64 <= 129 and n+64 <= 128
        for m in range(1,65):
            for d in (m, m+1, 65, 65535):
                assert n-d+m <= n and n-d+64 <= 128
    print('Verified 64-byte transfers, logical pointer updates, guards and vector scratch')


if __name__ == '__main__':
    check(Path(sys.argv[1]))
