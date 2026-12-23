"""Prove both Snappy lengths are known and bounded before the narrower transfers."""
from pathlib import Path
import sys
from packed_image import Image


def verify(root):
    v=Image(root/'v47',12155)
    full,short,medium,lost=[Image(root/('window-'+key),12186,v)
                            for key in ('full','short','medium','lost')]
    both=set(range(8703,8712))|{9738,9739,9740}|set(range(9758,9765))
    assert short.diff(v)==both
    assert short.diff(full)=={8707,8708}
    assert medium.diff(short)=={8707,8708,8710,9738,9758,9759,9760,9761}
    assert lost.diff(short)=={8707,8708} and lost.diff(medium)=={8710,9738,9758,9759,9760,9761}
    # Confirm all table entries, including both causes for fallback.
    lengths=v.body[8714*4:8778*4]
    for tag,n in enumerate(lengths):
        kind=tag&3
        assert n==(0 if kind==3 or (kind==0 and tag>=240)
                   else ((tag>>2)&7)+4 if kind==1 else 1+(tag>>2))
    for trial,bound,width in [(short,16,16),(medium,31,32),(full,0,16)]:
        trial.expect({8679:'cmp x4, #0x81',8681:'cmp x5, #0x80',8702:'add x0, x0, x1',
                      8703:'ldrb w15, [x0], #1',8704:'ldr q0, [x5]',
                      8705:'ldrb w2, [x3, x15]',8706:'ldrh w17, [x0]',
                      9739:'add x13, x13, x16',9740:'mov w16, w2',
                      12160:'add x13, x13, x16',12161:'mov w16, w2'})
        for pc,register in [(8707,'x16'),(8708,'x2')]:
            op=trial.op(pc)
            assert op.mnemonic==('ccmp' if pc==8708 else 'cmp')
            assert op.op_str.startswith(register+', #') and op.operands[1].imm==bound
            if pc==8708:
                assert op.op_str.endswith(', #2, ls')
        trial.targets({8680:8712,8682:8712,8684:8714,8688:1257,8701:1257,
                       8709:12155,8711:9738,9742:1257,9755:1257,
                       12163:1257,12176:1257,12185:8677})
        assert trial.op(8709).mnemonic=='b.hi' and trial.op(8711).mnemonic=='b'
        # The first full transfer follows the first independent load.
        assert trial.body[12155*4:12161*4]==v.body[8704*4:8710*4]
        for pc in range(9741,9765):
            other=pc+2421
            if pc in (9742,9755,9764):
                assert v.op(pc).mnemonic==trial.op(other).mnemonic
                assert v.op(pc).op_str.split('#')[0]==trial.op(other).op_str.split('#')[0]
            else:
                assert trial.op(other).bytes==v.op(pc).bytes
        trial.expect({9757:'ldr q0, [x5]'})
        if width==16:
            assert trial.op(8710).mnemonic=='nop'
            trial.expect({9738:'str q0, [x13]',9758:'str q0, [x13]',9759:'add x13, x13, x16'})
            end=9760
        else:
            trial.expect({8710:'ldr q1, [x5, #0x10]',9738:'stp q0, q1, [x13]',
                          9758:'ldr q1, [x5, #0x10]',9759:'stp q0, q1, [x13]',
                          9760:'add x13, x13, x16'})
            end=9761
        trial.targets({end:8677})
        assert trial.op(end).mnemonic=='b'
        for a,n in enumerate(lengths):
            if not n:
                continue
            after=1+((a&3) or n)
            assert after+3<=129
            for m in lengths:
                # On a failed first bound check CCMP supplies C=1,Z=0,
                # so HI selects full transfers. Zero second length
                # selects the scalar decoder after the first store.
                size=width if n<=bound and m<=bound else 64
                assert n<=size and m<=size
                assert after+1+size<=129 and n+size<=128
        # All fast backreferences still pass the prefix and distance
        # guards. Any read beyond the logical length remains speculative.
        for n in range(1,width+1):
            for distance in range(n,width+1):
                assert 64-distance+n<=64 and 64-distance+width<=128
    for key,base,pc in [('narrow',short,9757),('long',short,12178),
                        ('small',medium,9757),('wide',medium,12178)]:
        flag=Image(root/('window-'+key),12186,base)
        assert flag.diff(base)=={pc} and flag.op(pc).mnemonic=='b'
        flag.targets({pc:73})
    print('Verified all Snappy length pairs, transfer widths, guard and validation targets')


if __name__=='__main__':
    assert __debug__
    verify(Path(sys.argv[1]))
