"""Verify that the candidate inherits both verified paths and each branch."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    base=Image(root/'v47',12155)
    fast=Image(root/'direct-index-next',12206,base)
    single=Image(root/'lend-fixed',12224,base)
    assert single.diff(Image(root/'lend-one',12224))=={8873,8874,12203}
    combined=Image(root/'direct-lend',12275,fast)
    old_hooks={8787,8863,8873,8874,8909,10878,10902}
    assert single.diff(base)==old_hooks
    assert combined.diff(fast)==old_hooks
    assert fast.diff(base).isdisjoint(old_hooks)
    assert combined.diff(base)==fast.diff(base)|old_hooks
    combined.expect({8873:'add x14, x12, x11',12253:'str x12, [sp, #0x30]'})
    combined.targets({12254:8873,8874:8864})
    for old in sorted(old_hooks)+list(range(12155,12224)):
        new=old if old<12155 else old+51
        a,b=single.op(old),combined.op(new)
        if a.mnemonic in ('b','bl','cbz','cbnz','tbz','tbnz') or a.mnemonic.startswith('b.'):
            assert a.mnemonic==b.mnemonic
            assert a.op_str.rsplit('#',1)[0]==b.op_str.rsplit('#',1)[0]
            target=a.operands[-1].imm//4
            assert 0<=target<12224
            combined.targets({new:target+(51 if target>=12155 else 0)})
        else:
            assert a.bytes==b.bytes
    combined.targets({8787:12206,8863:12245,8909:12255,10878:12272,10902:12264,
                      12239:8875,12241:12244,12242:8836,12243:8815,12244:8822,
                      12256:6784,12263:6784,12271:8921,12274:11605})
    multi=Image(root/'lend-pages',12224,base)
    three=Image(root/'direct-pages',12275,combined)
    assert multi.diff(Image(root/'lend-one',12224))=={12188} and three.diff(combined)=={12239}
    multi.targets({12188:8927})
    three.targets({12239:8927})
    for op in (multi.op(12188),three.op(12239)):
        assert op.mnemonic=='cbnz' and op.op_str.startswith('x4, ')
    print('All 69 relocated instructions, five hooks, rebase of both row cursors and grouped branches verified')


if __name__=='__main__':
    check(Path(sys.argv[1]))
