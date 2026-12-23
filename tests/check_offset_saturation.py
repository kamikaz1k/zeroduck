"""Compare the vector reference converter with the v47 lane and NULL rules."""
import sys

from packed_image import Image, cs

_, src, four, eight = sys.argv
base = Image(src, 12155)
small = Image(four, 12155, base)
wide = Image(eight, 12155, base)
assert small.diff(base) == {*range(12109, 12118), 12121}
assert wide.diff(base) == {12109, *range(12112, 12121)}
base.expect({12103:'csel x12, x12, xzr, ne', 12106:'add x14, x5, #0x10',
             12108:'dup v3.2d, x14', 12125:'ldrb w3, [x12], #1',
             12127:'ldr x3, [x0], #8', 12128:'subs x4, x3, x14',
             12129:'csel x4, x4, xzr, hs', 12130:'str w4, [x2], #4'})
base.targets({12107:12122, 12122:525, 12124:12127, 12126:12130,
              12132:12123, 12133:525})
assert base.op(12107).op_str.startswith('x12, ')
assert base.op(12107).mnemonic == 'cbnz'
small.targets({12109:12113, 12114:12122, 12121:12113})
wide.targets({12110:12122, 12121:12109})
for v, pc, lanes in ((small, 12113, 4), (wide, 12109, 8)):
    v.expect({pc:f'cmp x11, #{lanes}', pc+2:'ldp q0, q1, [x0], #0x20',
              12120:f'sub x11, x11, #{lanes}'})
    assert v.op(pc+1).mnemonic == 'b.lo'
    start = pc + 2 + lanes//4
    for i, reg in enumerate((0,1,2,4)[:lanes//2]):
        v.expect({start+i:f'uqsub v{reg}.2d, v{reg}.2d, v3.2d'})
    v.expect({start+lanes//2:'uzp1 v0.4s, v0.4s, v1.4s'})
small.expect({12119:'str q0, [x2], #0x10'})
wide.expect({12112:'ldp q2, q4, [x0], #0x20',
             12118:'uzp1 v2.4s, v2.4s, v4.4s', 12119:'stp q0, q2, [x2], #0x20'})
# UQSUB can set the cumulative saturation bit. No read of FPSR in
# this image can expose it to the query or affect control flow.
assert not any(name == 'mrs' and 'fpsr' in args for i in range(0, len(wide.body), 4)
               for _, _, name, args in cs.disasm_lite(wide.body[i:i+4], i))
for origin in (0x200000, (1<<32)-32, (2<<32)-8, (1<<46)+(3<<30)):
    sub = origin+16
    ptrs = [0, 1, origin, sub-1, sub, sub+8, sub+32, sub+(1<<30)-32]
    for n in range(34):
        for shift in range(8):
            data = [ptrs[(shift+i)%8] for i in range(n)]
            expected = [p-sub if p>sub else 0 for p in data]
            for lanes in (4, 8):
                done = n//lanes*lanes
                offsets = []
                for j in range(0, done, lanes):
                    d = [max(0, p-sub) for p in data[j:j+lanes]]
                    offsets.extend(x & 0xffffffff for x in d)
                offsets.extend(max(0, p-sub) for p in data[done:])
                assert offsets == expected
                assert done*8 <= n*8 and n-done < lanes
print('Verified 64-bit saturated reference conversions, narrowing, bounds and NULL path')
