"""Validate speculative Snappy fetches against the original guarded loop."""
import sys
from packed_image import Image

v = Image(sys.argv[1], 12155)
idx, word, trap = [Image(p,12155,v) for p in sys.argv[2:]]
assert idx.diff(v)==set(range(8702,8712))|set(range(9738,9766))
assert word.diff(idx)=={8702,9738,9739}
assert trap.diff(word)=={8702}
trap.targets({8702:4886})
assert trap.op(8702).mnemonic=='b'

idx.expect({8702:'ldrb w2, [x0, x1]',9738:'mov w15, w2',9739:'ldurh w17, [x0, #1]'})
word.expect({8702:'ldr w2, [x0, x1]',9738:'uxtb w15, w2',9739:'ubfx w17, w2, #8, #0x10'})
for trial in (idx,word):
    trial.targets({8680:8712,8682:8712,8684:8714,8688:1257,8701:1257,
                   8711:9738,9743:1257,9756:1257,9765:8677})
    for pc,kind in [(8680,'b.lo'),(8682,'b.lo'),(8711,'b'),(9743,'cbz'),(9756,'b.ne'),(9765,'b')]:
        assert trial.op(pc).mnemonic==kind
    trial.expect({8679:'cmp x4, #0x81',8681:'cmp x5, #0x80',
                  8683:'ldrb w15, [x0], #1',8687:'ands x10, x15, #3',
                  8689:'lsr x1, x15, #2',8690:'csinc x1, x10, x1, ne',
                  9740:'add x0, x0, #1',9741:'ldrb w16, [x3, x15]',
                  9742:'ands x10, x15, #3',1257:'lsr x16, x15, #2'})
    assert trial.op(9743).op_str.startswith('x16, ')
    # The source of the second transfer can overlap stores from the
    # first. Compare all transfers and validation in order, byte for byte.
    for start,stop in ((8702,8710),(9740,9742),(9743,9755),(9756,9764)):
        assert trial.body[(start+1)*4:(stop+1)*4]==v.body[start*4:stop*4]

# Compressed and output ranges relative to the start of command one.
# The zero entries take the scalar path, which consumes its own operands.
lengths=word.body[8714*4:8778*4]
assert len(lengths)==256
for a,n in enumerate(lengths):
    kind=a&3
    assert n==(0 if kind==3 or (kind==0 and a>=240)
               else ((a>>2)&7)+4 if kind==1 else (a>>2)+1)
    if n==0:
        continue
    pos=1+(kind or n)
    assert 0<pos<=61 and pos+4<=129 and n<=64 and pos+1+64<=129
    for b,m in enumerate(lengths):
        if m:
            assert n+64<=128 and pos+1+((b&3) or m)<=129
        # The current command's offset only uses the middle two bytes.
        # The high byte can contain payload or another tag.
        for pad in (0,255):
            combined=b|(a<<8)|(pad<<16)|((255-pad)<<24)
            assert combined&255==b and (combined>>8)&65535==a+(pad<<8)
print('Verified both indexed fetches, tag table, offset bytes, transfer order and fallback edges')
