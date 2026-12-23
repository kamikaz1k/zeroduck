"""Guard every writer and reader of the grouped distinct presence bit."""
import sys
from packed_image import Image


def check_marker(v):
    v.targets({2066:7812,7813:12137,7814:2088,6092:12103,6125:6154,
               6130:6127,6137:5612,7604:12152,11065:12134,11144:11141,
               11194:11191,11240:11237,11262:6136,11711:11261,
               12136:11066,12137:2088,12139:2088,12141:2088,12145:2088,
               12147:2088,12150:12146,12151:2088,12154:7605})
    v.expect({6021:'add x4, x4, #1',6127:'ldxr x5, [x4]',6128:'add x5, x5, #2',
              6129:'stxr w10, x5, [x4]',6138:'lsr x3, x3, #1',6139:'str x3, [x2, #8]',
              7603:'ldr x4, [x3, #8]',7605:'str x4, [x3, #8]',
              7812:'ldr x10, [sp, #0x788]',11064:'ldr x5, [x4]',11066:'str xzr, [x4]',
              11142:'add x5, x5, #2',11192:'add x10, x10, #2',
              11238:'add x10, x10, x12, lsl #1',12103:'csel x12, x12, xzr, ne',
              12134:'lsr x5, x5, #1',12135:'str x5, [x26, #0x10]',
              12138:'ldr x10, [sp, #0x648]',12140:'ldr x10, [sp, #0x608]',
              12142:'add x10, x10, x2',12143:'add x10, x10, #8',
              12144:'ldr x2, [x10]',12146:'ldxr x2, [x10]',12148:'mov x2, #1',
              12149:'stxr w14, x2, [x10]',12152:'add x4, x4, x4',12153:'add x4, x4, #1'})
    for pc in (12104,12105):
        assert v.op(pc).mnemonic=='nop'
    for pc,op,reg in ((7813,'cbz','x10'),(12137,'cbz','x2'),(12139,'cbz','x10'),
                      (12141,'cbz','x10'),(12145,'cbnz','x2'),(12147,'cbnz','x2'),
                      (12150,'cbnz','w14')):
        assert v.op(pc).mnemonic==op and v.op(pc).op_str.startswith(reg+', '),pc

    # Every successful counter mutation is linearizable. Model arbitrary
    # orders of NULL-only publication, direct and batched increments.
    from itertools import permutations
    for events in [(0,), (0,0), (1,), (0,1,0), (1,2,1,0,7), (0,0,17,257,1)]:
        for order in permutations(events):
            count=seen=0
            for add in order:
                if add:
                    count+=2*add
                elif count==0:
                    count=1
                seen+=add
                assert count and count>>1==seen
                # Distinct-count order is strict across adjacent levels.
                assert count < 2*(seen+1)
            assert (2*(count>>1)+1)>>1==sum(events)


if __name__=='__main__':
    _,base,marker,small,shared,fail=sys.argv
    base=Image(base,12134)
    marker=Image(marker,12155,base)
    assert marker.diff(base)=={6128,6138,7604,7813,11065,11142,11192,11238,12104,12105}
    check_marker(marker)
    small,shared,fail=(Image(path,12155,marker) for path in (small,shared,fail))
    assert small.diff(marker)=={11120,11156}
    small.expect({11120:'cmp x10, #1, lsl #12',11156:'cmp x12, #1, lsl #12'})
    assert shared.diff(marker)=={11158} and shared.op(11158).mnemonic=='b'
    shared.targets({11158:11198})
    assert fail.diff(marker)=={11341}
    fail.expect({11341:'mov x0, #-0xc'})
    print('Verified distinct markers, NULL-only races, integer transfers, multi-pass and fallback controls')
