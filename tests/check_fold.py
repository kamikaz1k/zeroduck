"""Verify the long-key exit, unchanged short hash, and complete equality path."""
from pathlib import Path
import sys

from check_fingerprint import check_path
from packed_image import Image


def check(root):
    assert __debug__
    base=Image(root/'v47',12155)
    branch,long,wide,hit,clash=[Image(root/('fold-'+suffix),12155,base)
                              for suffix in ('branch','long','wide','hit','clash')]
    assert branch.diff(base)=={6547,10128}
    assert branch.op(6547).bytes==base.op(5402).bytes
    assert long.diff(branch)=={6547}
    assert wide.diff(long)=={10126}
    assert hit.diff(long)==clash.diff(long)=={6547}
    hit.targets({6547:73})
    assert hit.op(6547).mnemonic=='b'
    clash.expect({6547:'mov x13, xzr'})
    incoming=set()
    for pc in range(12155):
        try:
            op=base.op(pc)
        except StopIteration:
            continue
        if op.mnemonic in ('b','bl','cbz','cbnz','tbnz','tbz','adr') or op.mnemonic.startswith('b.'):
            if op.operands[-1].imm in (6547*4,5402*4):
                incoming.add((pc,op.operands[-1].imm//4))
    assert incoming=={(10128,5402),(5397,5402),(11840,5402)},incoming
    for v in (branch,long,wide):
        check_path(v)
        mid=32 if v==wide else 29
        end=8 if v==branch else 16
        v.expect({5394:'mov x13, x9',5402:'eor x13, x13, x13, lsr #8',
                  5676:'mov x14, x0',5677:'mov x2, #0x79b1',
                  6157:'eor x10, x9, x13, lsr #22',6158:'and x13, x13, #0x3fffff',
                  6547:f'eor x13, x13, x13, lsr #{end}',6548:'ldr x5, [sp, #0x680]',
                  10119:'movk x2, #0x9e37, lsl #16',10120:'cmp x9, #0x10',
                  10122:'ldp x5, x15, [x14], #0x10',10123:'add x13, x13, x5',
                  10124:'eor x13, x13, x15, ror #23',10125:'mul x13, x13, x2',
                  10126:f'eor x13, x13, x13, lsr #{mid}',10127:'subs x5, x10, x14',
                  10129:'cmp x5, #0x10',10130:'sub x5, x10, #0x10',
                  10131:'csel x14, x14, x5, hs',10532:'and x5, x13, #0x3fffff'})
        v.targets({5395:5676,5397:5402,5403:6548,5678:10119,6549:6156,
                   10121:11830,10128:6547,10132:10122,11840:5402})
        for pc,kind in ((6546,'b'),(10121,'b.lo'),(10128,'b.eq'),(10132,'b')):
            assert v.op(pc).mnemonic==kind
        # Each product bit can affect the initial slot. Check the two
        # shift operations as written, without any assumption of uniformity.
        if v!=branch:
            for i in range(64):
                product=1<<i
                mixed=product^(product>>mid)
                assert (mixed^(mixed>>end))&0x3fffff
    print('Verified 16-byte threshold, full product coverage, equality and ownership')


if __name__=='__main__':
    check(Path(sys.argv[1]))
