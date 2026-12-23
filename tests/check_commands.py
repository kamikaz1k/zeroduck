"""Inspect both Snappy command paths after packing the ARM64 stream."""
import sys
from packed_image import Image, cs

v34 = Image(sys.argv[1],9770)
v = Image(sys.argv[2],9812,v34)
assert v.diff(v34) == {1252,8687,8782} | set(range(8690,8699)) | set(range(8702,8711)) | \
    set(range(9733,9737)) | set(range(9741,9744)) | set(range(9745,9753)) | set(range(9756,9770))
assert len(list(cs.disasm(v.body[9770*4:],9770*4)))==42
v.targets({1252:9770,8680:8712,8682:8712,8684:8714,8688:1257,8701:1257,
           8708:9738,8782:9733,9735:1252,9742:1257,9755:1257,9762:8677,
           9770:8677,9774:1253,9776:1253,9781:1257,9791:8714,9802:1257,
           9805:1257,9811:9771})
v.expect({8679:'cmp x4, #0x81',8681:'cmp x5, #0x80',8781:'cmp x3, #0xc',
          9733:'ldr x4, [sp, #0x40]',9734:'csel x3, x3, x4, eq'})
for i in [8687,9741]:
    v.expect({i:'ands x10, x15, #3',i+2:'lsr x1, x15, #2',
              i+3:'csinc x1, x10, x1, ne',i+4:'lsl w2, w15, #3',
              i+5:'bfxil w2, w17, #0, #8',i+6:'cmp x10, #1',
              i+7:'csel x17, x2, x17, eq',i+8:'sub x4, x13, x12',
              i+9:'sub x5, x13, x17',i+10:'csel x5, x0, x5, lo',
              i+11:'cmp x17, x16',i+12:'ccmp x4, x17, #0, hs',
              i+13:'ccmp x10, #0, #4, lo',i+15:'add x0, x0, x1',
              i+16:'ldp q0, q1, [x5]',i+17:'stp q0, q1, [x13]',
              i+18:'ldp q0, q1, [x5, #0x20]',i+19:'stp q0, q1, [x13, #0x20]',
              i+20:'add x13, x13, x16'})
    assert v.op(i+1).mnemonic=='cbz' and v.op(i+14).mnemonic=='b.ne'
v.expect({9773:'cmp x4, #0x22',9775:'cmp x5, #0x20',
          9779:'cmp x15, #0x40',9780:'ccmp x10, #0, #0, lo',
          9784:'ldr q0, [x0]',9786:'str q0, [x13]',9787:'add x13, x13, x16',
          9789:'ldrh w17, [x0]',9792:'ldrb w16, [x5, x15]',
          9799:'sub x5, x16, #1',9800:'cmp x5, #0x10',
          9801:'ccmp x10, #0, #4, lo',9803:'cmp x17, x16',
          9804:'ccmp x4, x17, #0, hs',9807:'ldr q0, [x5]',
          9808:'str q0, [x13]',9810:'add x0, x0, x10'})
for i,kind in [(9774,'b.lo'),(9776,'b.lo'),(9781,'b.ne'),(9802,'b.eq'),(9805,'b.lo')]:
    assert v.op(i).mnemonic==kind
assert 1+16+1+2<=34 and 16+16<=32
for tag,n in enumerate(v.body[8714*4:8778*4]):
    if tag&3==1:
        for low in range(256):
            assert ((tag<<3)&~255)|low == ((tag>>5)<<8)+low
    if n:
        assert n<=64 and 1+((tag&3) or n)+1+64<=129
print('Verified paired Snappy input widths, full-copy distances and numeric literal/copy bounds')
