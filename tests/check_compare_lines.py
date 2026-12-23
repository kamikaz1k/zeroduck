"""Check full 64-byte equality blocks, their tails and the collision control."""
import sys

from check_fingerprint import check_path
from packed_image import Image

_, original, lines, clash = sys.argv
base = Image(original, 12155)
reader = Image(lines, 12183, base)
forced = Image(clash, 12183, reader)
assert reader.diff(base) == {10147}
assert forced.diff(reader) == {6157, 6158}
forced.expect({6157: 'mov x10, #0', 6158: 'mov x13, #0'})
for image in reader, forced:
    check_path(image)
    image.targets({8991:5422, 10145:10561, 10147:12155, 10153:5422,
                   10154:5452, 10157:10148, 12157:10148, 12178:5422,
                   12179:5452, 12182:12155})
    image.expect({
        8990:'cmp w5, w9', 10144:'subs x2, x9, #0x10', 10146:'mov x14, x2',
        10148:'ldr q0, [x0, x14]', 10149:'ldr q1, [x5, x14]',
        10155:'subs x14, x14, #0x10', 10156:'csel x14, x14, xzr, hs',
        12155:'add x5, x15, #4', 12156:'cmp x14, #0x30',
        12158:'sub x14, x14, #0x30', 12159:'add x2, x0, x14',
        12160:'add x5, x5, x14', 12161:'ldr q0, [x2]', 12162:'ldr q1, [x5]',
        12163:'ldr q2, [x2, #0x10]', 12164:'ldr q3, [x5, #0x10]',
        12165:'eor v0.16b, v0.16b, v1.16b',
        12166:'eor v2.16b, v2.16b, v3.16b',
        12167:'orr v0.16b, v0.16b, v2.16b',
        12168:'ldr q1, [x2, #0x20]', 12169:'ldr q2, [x5, #0x20]',
        12170:'eor v1.16b, v1.16b, v2.16b',
        12171:'orr v0.16b, v0.16b, v1.16b',
        12172:'ldr q1, [x2, #0x30]', 12173:'ldr q2, [x5, #0x30]',
        12174:'eor v1.16b, v1.16b, v2.16b',
        12175:'orr v0.16b, v0.16b, v1.16b',
        12176:'umaxv b0, v0.16b', 12177:'fmov w2, s0',
        12180:'subs x14, x14, #0x10', 12181:'csel x14, x14, xzr, hs',
    })
    assert image.op(10145).mnemonic == image.op(12157).mnemonic == 'b.lo'
    assert image.op(12178).mnemonic == 'cbnz' and image.op(12178).op_str.startswith('w2, ')
    assert image.op(12179).mnemonic == 'cbz' and image.op(12179).op_str.startswith('x14, ')

# Each comparison covers the whole suffix through the previous endpoint.
# The next endpoint strictly decreases and still covers the entire prefix.
# Checking each possible endpoint proves this for all following iterations.
for end in range(16, (1 << 20) + 1):
    offset = end - 16
    left = offset - 48 if offset >= 48 else offset
    assert 0 <= left and end-left == (64 if end >= 64 else 16)
    if left:
        new_end = max(0, left-16) + 16
        assert left <= new_end < end and new_end >= 16
        assert end >= 64 or new_end < 64
print('Verified 64-byte string comparisons, collision control and prefix coverage through 1 MiB')
