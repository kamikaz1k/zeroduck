"""Reachability, page bounds and fallback controls for reclaimable record pages."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    assert __debug__
    base=Image(root/'channel-keys',12441)
    free,seen,miss,err,hard=(Image(root/('channel-'+n),12441,base)
        for n in ('free','seen','miss','err','hard'))
    assert free.diff(base)=={*range(12179,12186),12369}
    assert seen.diff(free)==err.diff(miss)=={12185}
    assert miss.diff(free)==hard.diff(free)=={12182}
    for image,branch in ((seen,'cbz'),(err,'cbnz')):
        image.targets({12185:73})
        assert image.op(12185).mnemonic==branch and image.op(12185).op_str.startswith('x0, ')
    miss.expect({12182:'mov x2, #0xffff'})
    hard.expect({12182:'mov x2, #4'})
    free.expect({12306:'mov x1, #0x50400000',12308:'mov x3, #0x22',12311:'mov x8, #0xde',
                 12312:'svc #0',12314:'mov x23, x0',12363:'ldr x9, [x19, #0x20]',
                 12365:'str xzr, [x19, #0x20]',12366:'mov x0, x23',
                 12367:'mov x1, #0x8400000',12370:'mov x1, #0x40000000',
                 12371:'add x0, x23, x1',12372:'mov x1, #0x10400000',
                 12179:'mov x1, #0x8400000',12180:'add x0, x23, x1',
                 12181:'mov x1, #0x37c00000',12182:'mov x2, #8',12183:'mov x8, #0xe9',
                 12184:'svc #0',12185:'nop ',12186:'ret ',12205:'mov x2, #4',
                 12176:'str xzr, [x2, #8]',12177:'str w5, [x2, #0x10]'})
    free.targets({12358:12210,12360:12210,12361:12187,12362:12198,12364:12374,
                  12368:12205,12369:12179,12373:12205})
    for pc in (12361,12362,12368,12369,12373):
        assert free.op(pc).mnemonic=='bl'
    assert free.op(12364).mnemonic=='cbz' and free.op(12364).op_str.startswith('x9, ')
    # No other control edge can use the region formerly reserved for slot clearing.
    incoming=[]
    for pc in range(len(free.body)//4):
        try:
            op=free.op(pc)
        except StopIteration:
            continue
        if op.mnemonic in ('b','bl','cbz','cbnz','tbz','tbnz') or op.mnemonic.startswith('b.'):
            target=op.operands[-1].imm//4
            if 12179<=target<12187:
                incoming.append((pc,target))
    assert incoming==[(12369,12179)]
    assert free.op(12178).mnemonic=='b'
    assert 0x8400000+0x37c00000==0x40000000 and 0x40000000+0x10400000==0x50400000
    print('Verified exclusive post-query reclaim range, fallback, forced discard and witnesses')


if __name__=='__main__':
    check(Path(sys.argv[1]))
