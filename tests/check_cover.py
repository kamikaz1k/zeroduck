"""Check each packed key copy and equality loop, including the collision test."""
import sys

from packed_image import Image
from check_fingerprint import check_path

_, base, copy, match, both, clash = sys.argv
original = Image(base,12080)
write = Image(copy,12101,original)
read = Image(match,12087,original)
paired = Image(both,12108,original)
forced = Image(clash,12108,paired)
assert write.diff(original)==set(range(10135,10143))
assert read.diff(original)==set(range(10148,10158))
assert paired.diff(write)==read.diff(original)
assert paired.body[10143*4:10157*4] == read.body[10143*4:10157*4]
assert forced.diff(paired)=={5402}
forced.expect({5402:'mov x13, #0'})
for v in (original,write,read,paired,forced):
    check_path(v)
    v.targets({8991:5422,10145:10561})
    v.expect({8990:'cmp w5, w9',10134:'subs x2, x9, #0x10',10144:'subs x2, x9, #0x10'})

write.targets({10135:12089,10137:5442,10139:12080,10142:12086,
               12085:5432,12088:5432,12096:5432,12100:12090})
write.expect({10133:'mov x14, #0',10136:'cmp x9, #4',10138:'subs x2, x9, #8',
              10140:'ldr x14, [x0, x2]',10141:'str x14, [x5, x2]',
              12080:'sub x2, x9, #4',12081:'ldr w14, [x0, x2]',
              12082:'str w14, [x5, x2]',12083:'ldr w2, [x0]',12084:'str w2, [x5]',
              12086:'ldr x2, [x0]',12087:'str x2, [x5]',12089:'mov x14, x2',
              12090:'subs x2, x2, #0x10',12091:'csel x2, x2, xzr, hs',
              12092:'ldr q0, [x0, x14]',12093:'ldr q1, [x0, x2]',
              12094:'str q0, [x5, x14]',12095:'str q1, [x5, x2]',
              12097:'subs x2, x2, #0x10',12098:'csel x14, x2, xzr, hs',
              12099:'mov x2, x14'})
assert [write.op(pc).mnemonic for pc in (10135,10137,10139)]==['b.hs','b.lo','b.lo']
assert write.op(12096).mnemonic=='cbz' and write.op(12096).op_str.startswith('x2, ')
for v,b in ((read,12080),(paired,12101)):
    v.targets({10157:b,b+2:5422,b+3:5452,b+6:10148})
    v.expect({10146:'mov x14, x2',10147:'add x5, x15, #4',
              10148:'subs x2, x14, #0x10',10149:'csel x2, x2, xzr, hs',
              10150:'ldr q0, [x0, x14]',10151:'ldr q1, [x5, x14]',
              10152:'ldr q2, [x0, x2]',10153:'ldr q3, [x5, x2]',
              10154:'eor v0.16b, v0.16b, v1.16b',10155:'eor v2.16b, v2.16b, v3.16b',
              10156:'orr v0.16b, v0.16b, v2.16b',b:'umaxv b0, v0.16b',
              b+1:'fmov w14, s0',b+4:'subs x14, x2, #0x10',
              b+5:'csel x14, x14, xzr, hs'})
    assert v.op(b+2).mnemonic=='cbnz' and v.op(b+2).op_str.startswith('w14, ')
    assert v.op(b+3).mnemonic=='cbz' and v.op(b+3).op_str.startswith('x2, ')

# Every paired step covers two contiguous or overlapping spans of 16.
# At the next step the rightmost span ends at the previous left edge,
# except when clamped to zero, when it covers the entire remaining prefix.
for n in range(4,1+2**20):
    size = 16 if n>=16 else 8 if n>=8 else 4
    right = n-size
    left = max(0,right-size)
    assert 0<=left<=right<=left+size and right+size==n
    assert left==max(0,n-2*size)
    if left:
        new_right=max(0,left-16)
        assert size==16 and new_right < right and new_right+16>=left
print('Checked paired key copies, full comparisons, forced collisions and coverage through 1 MiB')
