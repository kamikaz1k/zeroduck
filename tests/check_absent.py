"""All-defined measure scans must skip exactly a prefix of rejected rows."""
from pathlib import Path
import sys
from packed_image import Image


def check(folder):
    assert __debug__
    base=Image(folder/'v47',12155)
    wide=Image(folder/'absent-eight',12181,base)
    lanes=Image(folder/'absent-lanes',12185,base)
    for v,second in [(wide,12168),(lanes,12170)]:
        assert v.diff(base)=={11419,12088}
        v.targets({11407:7300,11409:7300,11411:12080,11412:11416,
                   11419:12155,12088:second,12081:12085,
                   11431:11414,11434:11414,11439:11430,
                   12094:12083,12097:12083,12102:12093})
        for start in (11416,12085):
            v.expect({start:'ldr w2, [x3], #4', start+1:'add x13, x13, #1',
                      start+2:'ldr x16, [x0], #8'})
            op=v.op(start+3)
            assert op.mnemonic=='cbz' and op.op_str.startswith('x2, ')
        assert v.op(11407).mnemonic=='cbnz' and v.op(11407).op_str.startswith('x17, ')
        for p,tail,next_row in [(12155,11430,11414),(second,12093,12083)]:
            v.targets({p+1:tail})
            assert v.op(p+1).mnemonic=='b.lo'
            v.expect({p:'cmp x11, #9',next_row:'subs x11, x11, #1',
                      tail:'cmp x11, #5',tail+2:'ldp x4, x5, [x3]',
                      tail+5:'add x0, x0, #0x20',tail+6:'add x3, x3, #0x10',
                      tail+7:'add x13, x13, #4',tail+8:'sub x11, x11, #4'})
            if v is wide:
                v.expect({p+2:'ldp x4, x5, [x3]',p+3:'ldp x10, x2, [x3, #0x10]',
                          p+4:'orr x4, x4, x5',p+5:'orr x10, x10, x2',
                          p+8:'add x0, x0, #0x40',p+9:'add x3, x3, #0x20',
                          p+10:'add x13, x13, #8',p+11:'sub x11, x11, #8'})
                v.targets({p+6:next_row,p+7:tail+5,p+12:p})
                for offset,reg in [(6,'x4'),(7,'x10')]:
                    op=v.op(p+offset)
                    assert op.mnemonic=='cbnz' and op.op_str.startswith(reg+', ')
                assert v.op(p+12).mnemonic=='b'
            else:
                # Q0 and Q1 retain the previous pair on the DISTINCT path.
                v.expect({p+2:'ldp q2, q3, [x3]',p+3:'uqxtn v2.4h, v2.4s',
                          p+4:'uqxtn2 v2.8h, v3.4s',p+5:'uqxtn v2.8b, v2.8h',
                          p+6:'fmov x4, d2',p+7:'rbit x4, x4',p+8:'clz x4, x4',
                          p+9:'lsr x4, x4, #3',p+10:'add x0, x0, x4, lsl #3',
                          p+11:'add x3, x3, x4, lsl #2',p+12:'add x13, x13, x4',
                          p+13:'sub x11, x11, x4'})
                v.targets({p+14:next_row})
                assert v.op(p+14).mnemonic=='b'
    for src,name,sites in [(wide,'both',{12163,12176}),(lanes,'read',{12157,12172})]:
        trap=Image(folder/('absent-'+name),len(src.body)//4,src)
        assert trap.diff(src)==sites
        trap.targets({pc:73 for pc in sites})
        assert all(trap.op(pc).mnemonic=='b' for pc in sites)
    # Including the current, already consumed, absent row in X11
    # leaves X11-1 more rows. All counters remain synchronized.
    for key in (1,2,64,128,255,256,0x10000,1<<31,0xffffffff):
        for mask in range(256):
            refs=[key if mask>>i&1 else 0 for i in range(8)]
            word=int.from_bytes(bytes(min(x,255) for x in refs),'little')
            zeros=64 if not word else (word&-word).bit_length()-1
            first=next((i for i,x in enumerate(refs) if x),8)
            assert zeros//8==first
            step=0 if any(refs[:4]) else 4 if any(refs[4:]) else 8
            assert step<=first and step%4==0
            for left in (1,2,4,5,6,8,9,10,16,17,32):
                for skip in (first,step):
                    actual=skip if left>=9 else 4 if left>=5 and not any(refs[:4]) else 0
                    assert 0<=actual<=min(left-1,first)
                    assert not any(refs[:actual])
    print('Measured and diagnostic skip loops, 256 masks at nine widths, both tails checked')


if __name__=='__main__':
    check(Path(sys.argv[1]))
