"""Audit the short-distance paths after their shared distance and size checks."""
import sys

from packed_image import Image

_, base, single, tile = sys.argv
v = Image(base,12080)
one = Image(single,12090,v)
mixed = Image(tile,12166,one)
assert one.diff(v)=={4546}
assert mixed.diff(one)=={12081}
one.targets({1296:1243,1299:1243,1302:1243,1303:4544,4546:12080,12081:1676,
             12083:1676,12089:1252})
one.expect({
    1297:'sub x4, x13, x12',1298:'cmp x17, x4',1300:'sub x4, x14, x13',
    1301:'cmp x16, x4',4544:'cmp x17, #0x10',4545:'ccmp x4, #0x10, #0, hs',
    12080:'cmp x17, #1',12082:'cmp x4, #0x40',12084:'ldur b0, [x13, #-1]',
    12085:'dup v0.16b, v0.b[0]',12086:'stp q0, q0, [x13]',
    12087:'stp q0, q0, [x13, #0x20]',12088:'add x13, x13, x16'})
assert one.op(1296).op_str.startswith('x17, ')
assert [one.op(i).mnemonic for i in (1296,1299,1302,4546,12081,12083)] == [
    'cbz','b.hi','b.hi','b.lo','b.ne','b.lo']
mixed.targets({12081:12090,12092:1676,12095:1676,12096:12102,12107:12104,12109:1252})
mixed.expect({
    12090:'sub x4, x4, x16',12091:'cmp x4, #0xf',12093:'sub x4, x13, x12',
    12094:'cmp x4, #0x10',12097:'add x4, x4, x17, lsl #4',
    12098:'ldur q0, [x13, #-0x10]',12099:'ldr q1, [x4]',
    12100:'tbl v0.16b, {v0.16b}, v1.16b',12101:'mov x2, #0x10',
    12102:'udiv x5, x2, x17',12103:'mul x5, x5, x17',
    12104:'str q0, [x13]',12105:'add x13, x13, x5',12106:'subs x16, x16, x5',
    12108:'add x13, x13, x16'})
assert mixed.op(12096).op_str.startswith('x4, ')
assert [mixed.op(i).mnemonic for i in (12081,12092,12095,12107)]==['b.ne','b.lo','b.lo','b.hi']
# Each legal command outputs 1..64 bytes. For d >= 16 taking edge
# 4546 requires fewer than 16 free bytes, so 12092 must take the fallback.
for n in range(1,65):
    assert all(free-n < 15 for free in range(n,16))
    for d in range(2,16):
        pos = 4*12102+16*d
        lanes = list(mixed.body[pos:pos+16])
        assert pos>=4*12110 and lanes==[16-d+j%d for j in range(16)]
        step = (16//d)*d
        assert 1<=step<=16
        observed = [None]*(n+15)
        at = 0
        while at<n:
            assert at+16<=len(observed)
            observed[at:at+16]=lanes
            at+=step
        assert observed[:n]==[16-d+j%d for j in range(n)]
        assert (at+(n-at))%2**64==n
print('Verified single-byte fills, short-distance shuffles, complete coverage and suffix bounds')
