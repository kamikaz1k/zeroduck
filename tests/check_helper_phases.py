"""Eight hooks for the untimed masked grouping trace. Keep producer slots disjoint."""
import sys

from packed_image import Image

base = Image(sys.argv[1],12216)
v = Image(sys.argv[2],12294,base)
hooks={4447:12216,8822:12257,8839:12283,8863:12233,8909:12247,8910:12271,
       8942:12288,8952:12275}
assert v.diff(base)==set(hooks)|{12205}
v.targets(hooks)
v.targets({10483:4447,10493:4447,2540:4447,4448:2641,2641:1241,
           10871:8861,8859:8942,8944:8864,8865:8875,8908:8923,8951:8945,
           12219:12231,12223:12231,12228:12231,12232:4448,
           12235:73,12238:73,12246:8864,12256:6784,12257:12269,12260:12268,
           12263:12265,12270:8823,12274:8945,12282:10888,12287:8840,12293:8943})
for pc,orig in [(12216,4447),(12269,8822),(12286,8839),(12292,8942)]:
    assert v.op(pc).bytes==base.op(orig).bytes
for i in (12217,12233,12258):
    v.expect({i:'stp x0, x1, [sp, #-0x10]!',i+1:'ldr x0, [sp, #0x3b8]' if i!=12233 else
              'ldr x1, [sp, #0x658]'})
for i in (12231,12245,12268):
    v.expect({i:'ldp x0, x1, [sp], #0x10'})
for i in (12219,12223,12228,12235,12238,12257,12260,12263,8909):
    expected={12219:'cbz',12238:'b.hs',12260:'cbz',12263:'tbz',8909:'tbnz'}
    assert v.op(i).mnemonic==expected.get(i,'cbnz')
v.expect({12205:'mov x2, #0x100',12204:'add x1, x1, #0x340',
          12220:'ldr x1, [x0, #0x3a0]',12222:'str x1, [x0, #0x3a0]',
          12224:'ldr x1, [x0, #0x3a8]',12226:'str x1, [x0, #0x3a8]',
          12227:'ldr x1, [x0, #0x3b0]',12229:'mrs x1, cntvct_el0',
          12230:'str x1, [x0, #0x3b0]',12236:'ldr x0, [sp, #0x808]',
          12237:'cmp x0, #3',12239:'ldr x1, [sp, #0x3b8]',
          12240:'add x0, x1, x0, lsl #5',12241:'add x0, x0, #0x3e0',
          12242:'str x0, [sp, #0x660]',12243:'mrs x1, cntvct_el0',
          12244:'str x1, [x0]',12247:'ldr x0, [sp, #0x650]',
          12248:'mrs x1, cntvct_el0',12249:'ldp x2, x3, [x0]',
          12250:'sub x1, x1, x2',12251:'add x1, x1, x3',
          12252:'str x1, [x0, #8]',12255:'str x1, [x0, #0x18]',
          12261:'add x0, x0, #0x3a8',12262:'ldr x1, [sp, #0x808]',
          12264:'ldr x0, [sp, #0x660]',12265:'ldr x1, [x0, #0x10]',
          12267:'str x1, [x0, #0x10]',12271:'ldr x0, [sp, #0x3a8]',
          12272:'mrs x4, cntvct_el0',12273:'str x4, [x0, #0x3c0]',
          12275:'ldr x4, [sp, #0x3a8]',12276:'ldr x5, [x4, #0x3c0]',
          12277:'mrs x0, cntvct_el0',12278:'sub x0, x0, x5',
          12279:'ldr x5, [x4, #0x3c8]',12280:'add x5, x5, x0',
          12281:'str x5, [x4, #0x3c8]',12283:'ldr x5, [x4, #0x3d0]',
          12285:'str x5, [x4, #0x3d0]',12288:'ldr x4, [sp, #0x3a8]',
          12289:'ldr x5, [x4, #0x3d8]',12291:'str x5, [x4, #0x3d8]',
          8875:'ldr x5, [sp, #0x3a8]',8877:'ldxr x4, [x5]',
          8878:'cmp x22, x4',8840:'ldxr x12, [x5]',10889:'ldr x4, [sp, #0x3b8]'})
assert v.op(8909).op_str.startswith('x0, #0x3f, ')
assert v.op(12263).op_str.startswith('x1, #0x3f, ')
# Helpers use a private SP+0x650 only after checking the pair table
# pointer at SP+0x648. The saved prior count is at SP+0x7f8.
assert [k+16 for k in [0x3a8,0x648,0x650,0x7f8]]==[0x3b8,0x658,0x660,0x808]
assert 0x340+12*8==0x3a0 and 0x3a0+8*8==0x3e0
assert 0x3e0+3*32==0x340+256<=4096
for pc in range(12216,12294):
    assert v.op(pc).mnemonic not in ('svc','br','blr','bl')
print('Verified row group and helper timing hooks, disjoint counters and all resumed paths')
