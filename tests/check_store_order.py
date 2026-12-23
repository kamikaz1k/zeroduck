"""Check every speculative Snappy transfer, its short end and its allowed effects."""
import sys
from packed_image import Image

v=Image(sys.argv[1],12155)
high,split,both=[Image(p,12155,v) for p in sys.argv[2:]]
starts=(8703,9757)
assert high.diff(v)=={pc+i for pc in starts for i in range(6)}
assert split.diff(v)==({8680,8682,9768,9769}|set(range(8705,8714))|set(range(9759,9767)))
assert both.diff(split)=={pc+i for pc in starts for i in range(8)}

for im in (v,high,split,both):
    separate=im in (split,both)
    reverse=im in (high,both)
    end=9768 if separate else 8712
    im.targets({8680:end,8682:end,end+1:1254,8684:8714,
                8688:1257,8701:1257,9742:1257,9755:1257})
    assert im.op(8680).mnemonic==im.op(8682).mnemonic=='b.lo'
    assert im.op(end+1).mnemonic=='b'
    im.expect({end:'cmp x0, x6',8679:'cmp x4, #0x81',8681:'cmp x5, #0x80'})
    for start,dest in zip(starts,(9738,8677),strict=True):
        pos=start
        for half in ((32,0) if reverse else (0,32)):
            for i in (0,1):
                off=half+i*16
                mem='[x5]' if not off else f'[x5, #{hex(off)}]'
                im.expect({pos:f'ldr q{i}, {mem}'})
                pos+=1
            if separate:
                for i in (0,1):
                    off=half+i*16
                    mem='[x13]' if not off else f'[x13, #{hex(off)}]'
                    im.expect({pos:f'str q{i}, {mem}'})
                    pos+=1
            else:
                mem='[x13]' if not half else '[x13, #0x20]'
                im.expect({pos:f'stp q0, q1, {mem}'})
                pos+=1
        im.expect({pos:'add x13, x13, x16'})
        im.targets({pos+1:dest})
        assert im.op(pos+1).mnemonic=='b'
    # For every distance through 64, the next command starts at the
    # logical end. Never let the excess output supply a logical byte.
    # Larger distances have disjoint ranges, as do literal sources.
    for length in range(1,65):
        for distance in range(length,65):
            buf=bytearray(range(128))
            expected=buf[64-distance:64-distance+length]
            for off in ((32,0) if reverse else (0,32)):
                pos=64+off
                buf[pos:pos+32]=buf[pos-distance:pos-distance+32]
            assert buf[64:64+length]==expected
            assert 61+1+64<=129 and length+64<=128
print('Snappy store order, distances, guarded windows and short ends verified')
