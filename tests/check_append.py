"""Audit the bounded page append, atomics, non-temporal stores and detector branches."""
from pathlib import Path
import sys
from packed_image import Image


def check(root):
    assert __debug__
    old = Image(root/'v47',12155)
    def image(name):
        return Image(root/('append-'+name),12169,old)
    fall,stream,ahead = [image(name) for name in ('fall','stream','ahead')]
    assert fall.diff(old)==set(range(11116,11133))
    assert stream.diff(fall)=={11117}
    assert ahead.diff(fall)==set(range(11117,11125))
    # No entry from another operation to the old reservation or cursor update.
    for pc in range(12155):
        if 11116<=pc<=11132:
            continue
        try:
            op=old.op(pc)
        except StopIteration:
            # Embedded constant tables before the grouped DISTINCT code.
            assert pc<11033, pc
            continue
        if op.mnemonic in ('bl','b','cbz','cbnz','tbz','tbnz','adr') or op.mnemonic.startswith('b.'):
            assert not 11116*4<=op.operands[-1].imm<11133*4, (pc,op.op_str)
    for v,at,kind in ((fall,11117,'stp'),(stream,11117,'stnp'),(ahead,11121,'stp')):
        v.targets({11108:6180,11116:12155,at+3:11413,11136:6180,11157:11198,
                   12159:11135,12162:12157,12168:11117})
        assert [v.op(p).mnemonic for p in [11116,at+3,12159,12162,12168]]==[
            'b.eq','b','b.hs','cbnz','b']
        for pc in range(12155,12168):
            if pc!=12159:
                assert v.op(pc).bytes==old.op(pc-1038).bytes, pc
        v.expect({11109:'and x15, x4, #0x3f',11113:'add x5, x10, x15, lsl #3',
                  11114:'ldr x10, [x5]',11115:'tst x10, #0xfff',
                  at:kind+' x14, x16, [x10]',at+1:'add x10, x10, #0x10',
                  at+2:'str x10, [x5]',11135:'mov x15, #0',
                  11156:'cmp x12, #0x800, lsl #12',
                  11174:'ldp x14, x16, [x0], #0x10',
                  12156:'add x12, x10, x15, lsl #3',
                  12157:'ldxr x10, [x12]',12158:'cmp x10, #0x800, lsl #12',
                  12160:'add x2, x10, #1, lsl #12',12161:'stxr w15, x2, [x12]',
                  12163:'and x15, x4, #0x3f',12166:'add x12, x12, x15, lsl #23',
                  12167:'add x10, x12, x10'})
        assert all(v.op(pc).mnemonic=='nop' for pc in range(at+4,11133))
    ahead.expect({11117:'add x15, x10, #0x80',11118:'tst x15, #0xf80',
                  11119:'csel x15, x10, x15, eq',11120:'prfm pstl1keep, [x15]'})
    # The carry into bit 12 is the only way a 128-byte advance can
    # have bits 7 through 11 clear. No cursor or hint passes the claim.
    for partition in range(64):
        start=(8<<20)+(partition<<23)
        for claim in (0,4096,(8<<20)-4096):
            page=start+claim
            assert start<=page and page+4096<=start+(8<<20)<=520<<20
            for i in range(256):
                pos=page+i*16
                assert pos%16==0 and page<=pos<pos+16<=page+4096
                assert (pos%4096==0)==(i==0)
                hint=pos+128
                if not hint&0xf80:
                    hint=pos
                assert hint==pos+(128 if i<248 else 0)
                assert page<=hint and hint//128*128+128<=page+4096
    small=image('small')
    assert small.diff(ahead)=={11156,12158}
    small.expect({11156:'cmp x12, #4, lsl #12',12158:'cmp x10, #4, lsl #12'})
    for reference,name,pc,cond in (
            (ahead,'tail',11120,'eq'),(ahead,'inner',11120,'ne'),
            (small,'replay',11157,'hs'),(small,'spill',12159,'hs')):
        exe=image(name)
        assert exe.diff(reference)=={pc}
        assert exe.op(pc).mnemonic=='b.'+cond
        exe.targets({pc:4886})
    print('Verified all 256 append positions, 64 page ranges, claims, replay and spill')


if __name__=='__main__':
    check(Path(sys.argv[1]))
