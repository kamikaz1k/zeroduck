"""Immutable routing of the first measure at the initial reservation boundary."""
import sys

from packed_image import Image

_, src, late, guide, hit, skip, small=sys.argv
base=Image(src,12180)
v=Image(late,12181,base)
assert v.diff(base)=={6139,*range(12157,12180)}
v.expect({12156:'sub x5, x2, x4',12157:'lsr x5, x5, #0x14',12158:'cmp x5, #0x84'})
v.targets({11104:12155,12159:11105,12161:11105,12164:11105,12167:12175,
           12169:12165,12173:12170,12174:11413,12176:11105,12177:11413,
           6139:12178,12180:6140})
assert v.op(12159).mnemonic=='b.ls'
for pc in range(12160,12181):
    x,y=v.op(pc),base.op(pc-1)
    assert x.mnemonic==y.mnemonic
    if pc not in (12161,12164,12174,12176,12177,12180):
        assert x.bytes==y.bytes
    elif pc==12161:
        assert x.op_str.startswith('x10, ')
# A record's position is fixed before publication. Both halves of
# the equality cutoff and every occupied slot retain the same route.
for off in (24,132<<20,(133<<20)-8,133<<20,(1<<30)-32):
    assert (off>>20<=132)==(off<133<<20)
assert 8*(96*1024+32)<1<<20
pref=Image(guide,12190,v)
assert pref.diff(v)=={12160}
pref.targets({12160:12181,12181:12188,12183:12188,12185:12188,12189:12161,
              11428:6117,6119:5971,6123:5975,5975:11069,11072:11104})
pref.expect({11416:'ldr w2, [x3], #4',11071:'ldr x4, [sp, #0x608]',
             12182:'cmp x11, #9',12184:'ldr w5, [x3, #0x1c]',
             12186:'add x5, x4, x5',12187:'prfm pstl1keep, [x5]',
             12188:'ldr x10, [sp, #0x788]'})
assert pref.op(12181).mnemonic=='cbnz' and pref.op(12181).op_str.startswith('x17, ')
assert pref.op(12183).mnemonic=='b.lo' and pref.op(12185).mnemonic=='cbz'
assert 4+28+4==9*4
for path,pc in ((hit,12170),(skip,12159)):
    trap=Image(path,12181,v)
    assert trap.diff(v)=={pc}
    trap.targets({pc:73})
limited=Image(small,12181,v)
assert limited.diff(v)=={11120,11156}
limited.expect({11120:'cmp x10, #4, lsl #12',11156:'cmp x12, #4, lsl #12'})
print('Verified immutable first-measure routing, two detectors and bounded prefetch')
