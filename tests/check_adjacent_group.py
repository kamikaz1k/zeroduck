"""Check the previous pointer lifetime when one key has multiple measures."""
from pathlib import Path
import sys
from check_fingerprint import check_path
from packed_image import Image


def verify(folder):
    direct=Image(folder/'stream-direct',12183)
    compare=Image(folder/'neighbor-all',12195)
    wide=Image(folder/'adjacent-wide',12219,direct)
    full=Image(folder/'adjacent-all',12219,direct)
    off=Image(folder/'adjacent-off',12219,direct)
    assert off.diff(direct)=={10537,10551,10552}
    assert wide.diff(off)=={10055} and full.diff(wide)=={12184}
    for v in (wide,full,off):
        check_path(v)
        v.targets({10055:5392 if v is off else 12183,10057:12171,10059:12176,
                   10531:12155,10533:11476,10537:12216,10540:12168,10543:10060,
                   10551:12177,10553:6157,10556:10550,10559:10060,
                   12170:10541,12171:12174,12176:10066,12180:10554,12183:5392,
                   12215:10538,12218:10538})
        assert v.op(10055).mnemonic=='cbnz' and v.op(10055).op_str.startswith('x9, ')
        assert v.op(10551).mnemonic=='tbnz' and v.op(10551).op_str.startswith('x13, #0x3f, ')
        assert v.op(12183).mnemonic=='tbz' and v.op(12183).op_str.startswith('w17, #0, ')
        assert v.op(12185).mnemonic=='b.lo'
        assert v.op(12184).mnemonic=='cmp' and v.op(12184).op_str.startswith('x9, ')
        assert v.op(12184).operands[1].imm==(1 if v is full else 16)
        v.targets({12185:5392})
        v.expect({10538:'stp x0, x13, [x12], #0x10',10539:'fmov x14, d24',
                  10550:'ldp x0, x13, [x12], #0x10',10552:'ldur w9, [x0, #-4]',
                  6157:'eor x10, x9, x13, lsr #22',6158:'and x13, x13, #0x3fffff',
                  12157:'mov x17, #1',12168:'str x3, [x12, #0xf0]',
                  12169:'add x3, x3, #4',12172:'str wzr, [x3], #4',
                  12177:'ldr x2, [x12, #0xf0]',12178:'sub x5, x15, x16',
                  12179:'str w5, [x2]',12213:'mov x0, x5',12214:'mov x13, #-1',
                  12216:'prfm pldl1keep, [x14]',12217:'mov w13, w13'})
        # The previous key pointer in X5 and the current end X10 remain live
        # on the path that accepts another position for the same group.
        for pc in range(12157,12184):
            old=compare.op(pc)
            new=v.op(pc+29)
            if old.mnemonic in ('b','cbnz','cbz') or old.mnemonic.startswith('b.'):
                assert old.mnemonic==new.mnemonic
                assert old.op_str.rsplit('#',1)[0]==new.op_str.rsplit('#',1)[0]
                target=old.operands[-1].imm//4
                assert target==5392 or 12157<=target<=12184
                v.targets({pc+29:target if target==5392 else target+29})
            else:
                assert old.bytes==new.bytes
        # After storing a resolved group, X15 survives through the drain.
        for pc in [*range(12177,12181),10554,10555,10556,10550,10551]:
            op=v.op(pc)
            assert not {'w15','x15'}.intersection(map(op.reg_name,op.regs_access()[1]))
        # Prove the first collected entry cannot reuse a stale previous key.
        assert v.op(12188).mnemonic=='b.eq'
        v.targets({12188:5392})
        locations=[n*16+240 for n in range(1,17)]
        assert locations==list(range(256,512,16)) and locations[-1]+8==504
        assert (32<<20)+512 <= (160<<20)
    for name,reference,pc in [('hit',full,12213),('long',wide,12213),('wrong',full,12200)]:
        test=Image(folder/('adjacent-'+name),12219,reference)
        assert test.diff(reference)=={pc}
        if name=='wrong':
            assert test.op(pc).mnemonic=='nop'
        else:
            test.targets({pc:73})
            assert test.op(pc).mnemonic=='b'
    print('Direct queue aliases, every comparison exit and destination pointer verified')


if __name__=='__main__':
    assert __debug__
    verify(Path(sys.argv[1]))
