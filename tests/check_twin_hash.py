"""The long-key double finalizer must preserve both halves and the full byte comparison."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def check(root):
    original=Image(root/'v47',12155)
    for name in ('wide','full','long','hit','clash','trace','wrong'):
        tracing=name in ('trace','wrong')
        base=Image(root/('vector-'+('trace' if tracing else name)),12203 if tracing else 12189,original)
        img=Image(root/('twin-'+name),12208 if tracing else 12194,base)
        assert base.body[:12178*4]==img.body[:12178*4]
        img.expect({12178:'fmov x5, d8',12179:'mov x15, v8.d[1]',
                    12184:'fmov x5, d9',12185:'mov x15, v9.d[1]'})
        for first in (12180,12189):
            for j in range(4):
                if name=='wrong' and first+j==12190:
                    assert img.op(first+j).mnemonic=='nop'
                    continue
                assert img.op(first+j).bytes==original.op(10123+j).bytes
        for j in range(3):
            assert img.op(12186+j).bytes==base.op(12181+j).bytes
        if tracing:
            img.targets({12203:73,12207:6548})
            for pc in range(12193,12208):
                if pc in (12203,12207):
                    assert img.op(pc).mnemonic==base.op(pc-5).mnemonic
                else:
                    assert img.op(pc).bytes==base.op(pc-5).bytes
        else:
            img.targets({12193:5402})
            assert img.op(12193).mnemonic=='b'
        check_path(img)
    print('Verified both vector finalizers, repeated scalar transforms, register restores and negative trace')


if __name__=='__main__':
    assert __debug__
    check(Path(sys.argv[1]))
