"""Direct integer ID expansion and destructive second-pass resolution."""
import sys
from packed_image import Image

old,plane,batch,half,enter,burst=(Image(p,12312) for p in sys.argv[1:])
assert plane.diff(old)=={11939,*range(11965,11981),11998,11999,12000,12004,
                          12225,12241,*range(12279,12283),12304}
assert batch.diff(plane)=={12008,*range(12155,12175)}
assert half.diff(plane)=={11998,12004,12195,12196,12197,12204,12226,12229,
                           12234,*range(12279,12285),12305}
assert enter.diff(plane)=={11970} and burst.diff(batch)=={12166}
enter.targets({11970:73})
burst.targets({12166:73})
for v in (plane,batch,half):
    v.targets({11935:11981,11937:11981,11939:11981,11945:11981,
               11953:11981,11958:11981,11960:11981,11962:11981,
               11964:11981,11966:11981,11970:12198,11981:763,11983:11986,
               11990:11988,11999:12001,12006:12017,12007:12063,
               12011:12004,12012:9115,12016:12008,12028:12060,12049:9120,
               12057:12061,12062:12013,12064:12010,
               12211:12238,12223:12238,12238:73,12240:12238,
               12241:11982,12245:12238,12278:12238,12303:12238})
    v.expect({11934:'fmov d29, xzr',11959:'cmp x11, #0x10, lsl #12',
              11961:'cmp x24, x11, lsl #1',11965:'cmp x9, #0x10',
              11967:'mov x10, #0x2a00000',11968:'add x10, x10, x5',
              11969:'fmov d29, x10',11982:'fmov x5, d29',
              11987:'add x1, x5, x11, lsl #2',11988:'stp xzr, xzr, [x5], #0x10',
              11992:'mov x12, #0x3000000',11997:'add x12, x12, x4, lsl #2',
              12001:'ldr x9, [sp, #0xc0]',12002:'ldr x11, [sp, #0x50]',
              12003:'mov x13, x24',12005:'ldr w1, [x10, x4, lsl #2]',
              12009:'str w1, [x12], #4',12015:'stur x3, [x2, #7]',
              12019:'ldr x15, [x11, x4, lsl #3]',12021:'ldrsw x15, [x11, x4, lsl #2]',
              12061:'str w1, [x10, x4, lsl #2]',12063:'str wzr, [x12], #4',
              12222:'cmp x16, x11',12225:'nop ',12239:'cmp x0, x6',
              12302:'cmp x4, x11',12304:'nop '})
    for k in range(6):
        assert v.op(11991+k).bytes==v.op(12198+k).bytes
    for pc in (11960,11966,12211):
        assert v.op(pc).mnemonic=='b.hi'
    for pc in (12223,12278,12303):
        assert v.op(pc).mnemonic=='b.hs'
    if v!=half:
        v.targets({12279:12283})
        v.expect({11998:'mov x0, x12',12004:'ldr w4, [x0], #4',
                  12204:'add x12, x12, x4, lsl #2',12226:'dup v0.4s, w16',
                  12229:'stp q0, q0, [x12], #0x20',12234:'str w16, [x12], #4',
                  12283:'stp w1, w2, [x12], #8',12284:'stp w3, w4, [x12], #8',
                  12305:'str w4, [x12], #4'})
batch.targets({12008:12155,12156:12173,12165:12173,12171:12004,
               12172:9115,12174:12009})
batch.expect({12155:'cmp x13, #4',12157:'ldp w2, w3, [x0]',12158:'ldr w4, [x0, #8]',
              12159:'ldr w2, [x10, x2, lsl #2]',12160:'ldr w3, [x10, x3, lsl #2]',
              12161:'ldr w4, [x10, x4, lsl #2]',12162:'cmp w2, #0',
              12163:'ccmp w3, #0, #4, gt',12164:'ccmp w4, #0, #4, gt',
              12166:'stp w1, w2, [x12], #8',12167:'stp w3, w4, [x12], #8',
              12168:'add x0, x0, #0xc',12169:'add x7, x7, #4',
              12170:'subs x13, x13, #4',12173:'add x7, x7, #1'})
assert batch.op(12156).mnemonic=='b.lo' and batch.op(12165).mnemonic=='b.le'
half.targets({12204:12195,12197:12205,12282:12285})
half.expect({11998:'add x0, x12, x24, lsl #1',12004:'ldrh w4, [x0], #2',
             12195:'add x12, x12, x4, lsl #2',12196:'add x12, x12, x24, lsl #1',
             12226:'dup v0.8h, w16',12229:'str q0, [x12], #0x10',
             12234:'strh w16, [x12], #2',12279:'orr w1, w1, w2, lsl #16',
             12280:'orr w3, w3, w4, lsl #16',12281:'stp w1, w3, [x12], #8',
             12305:'strh w4, [x12], #2'})
# 65,536 entries fit at +42 MiB. The 16-byte clearing loop rounds up.
assert (42<<20)+(4*65536+15&~15)<44<<20
for rows in (1,2,3,4,5,7,8,9,15,16,17,65537,1<<24):
    assert 4*rows<=64<<20
    for width in (2,4):
        start=(4-width)*rows
        for done in (0,rows//2,max(0,rows-4),rows-1,rows):
            assert start+width*done>=4*done
            assert start+width*done<=4*rows
            if done==rows:
                assert start+width*done==4*done
print('Verified exact ID bounds, in-place writes, both packed widths, four-way acceptance and rejection')
