"""Audit v45 grouped page loops and the v44 sampling control."""
import sys
from packed_image import Image, cs


old = Image(sys.argv[1], 11407)
v = Image(sys.argv[2], 11515, old)
entry = {1194:11407, 2817:11465, 2851:11491, 5578:11503, 6094:11440,
         10533:11476, 11132:11413, 11180:11453}
assert v.diff(old) == set(entry)
assert len(list(cs.disasm(v.body[11407*4:],11407*4))) == 108
v.targets(entry)
v.targets({
    11407:7300,11409:7300,11411:7300,11412:11416,11413:2088,11415:2090,
    11419:11430,11425:11414,11428:6117,11431:11414,11434:11414,11439:11430,
    11441:6098,11444:6098,11447:6098,11451:11440,11452:525,11455:11326,
    11464:11326,11467:5236,11469:5236,11475:5236,11477:6157,11488:11497,
    11490:8353,11492:8413,11495:8413,11502:6157,11504:8353,11509:11497,
    11512:8353,11514:8413})
# A cached (group, measure) is valid only after a nonzero group reference.
# Four additional zero references require at least five rows before decrement.
v.expect({1193:'fmov d0, xzr',11408:'ldr x1, [sp, #0x648]',
          11410:'ldr x5, [sp, #0x788]',11414:'subs x11, x11, #1',
          11416:'ldr w2, [x3], #4',11417:'add x13, x13, #1',
          11418:'ldr x16, [x0], #8',11420:'add x2, x30, x2',
          11421:'fmov x10, d0',11422:'fmov x12, d1',11423:'cmp x10, x2',
          11424:'ccmp x12, x16, #0, eq',11426:'fmov d0, x2',11427:'fmov d1, x16',
          11430:'cmp x11, #5',11432:'ldp x4, x5, [x3]',11433:'orr x4, x4, x5',
          11435:'add x0, x0, #0x20',11436:'add x3, x3, #0x10',
          11437:'add x13, x13, #4',11438:'sub x11, x11, #4'})
# Inspect only complete groups of four all-defined pointers, emit exactly
# four 32-bit references, and leave the scalar tail to the original loop.
v.expect({6093:'mov x4, #0',11440:'cmp x11, #4',11442:'ldp x3, x14, [x0]',
          11443:'orr x3, x3, x14',11445:'ldp x3, x14, [x0, #0x10]',
          11446:'orr x3, x3, x14',11448:'add x0, x0, #0x20',
          11449:'stp xzr, xzr, [x2], #0x10',11450:'subs x11, x11, #4',
          11453:'add x10, x0, #0x70',11454:'cmp x10, x11',
          11456:'ldp x10, x12, [x10]',11461:'and x10, x13, x10, lsr #6',
          11462:'add x10, x26, x10, lsl #4',11463:'prfm pstl1keep, [x10]'})
# 16 triples occupy the previously unused space between the +44 MiB
# composite cache and the +48 MiB reference stream above the group base.
mib = 1 << 20
assert (544+44)*mib + 16384 <= 589*mib < 589*mib + 16*24 <= (544+48)*mib
v.expect({11465:'fmov d24, xzr',11466:'ldr x5, [sp, #0x608]',
          11468:'ldr x5, [sp, #0x680]',11470:'ldr x2, [sp, #0x10]',
          11471:'mov x5, #0x24d00000',11472:'add x2, x2, x5',
          11473:'fmov d24, x2',11474:'fmov d25, x2',11476:'fmov x2, d24',
          11478:'ldr x14, [sp, #0x630]',11479:'add x14, x14, #0x400, lsl #12',
          11480:'add x14, x14, x13, lsl #2',11481:'prfm pldl1keep, [x14]',
          11482:'fmov x15, d25',11483:'stp x0, x13, [x15], #0x10',
          11484:'str x1, [x15], #8',11485:'fmov d25, x15',11486:'sub x14, x15, x2',
          11487:'cmp x14, #0x180',11489:'mov x15, #0',11491:'fmov x2, d24',
          11493:'fmov x15, d25',11494:'cmp x2, x15',11497:'ldp x0, x13, [x2], #0x10',
          11498:'ldr x1, [x2], #8',11499:'fmov d26, x2',11500:'ldur w9, [x0, #-4]',
          11501:'add x10, x0, x9',11503:'fmov x2, d24',11505:'str x15, [x1]',
          11506:'fmov x2, d26',11507:'fmov x14, d25',11508:'cmp x2, x14',
          11510:'fmov x2, d24',11511:'fmov d25, x2',11513:'mov x0, x3'})
for pc, op, reg in [(5578,'cbnz','x1'),(6094,'cbz','x12'),(10533,'cbnz','x1'),
                    (11407,'cbnz','x17'),(11409,'cbz','x1'),(11411,'cbnz','x5'),
                    (11413,'cbnz','x17'),(11419,'cbz','x2'),(11434,'cbnz','x4'),
                    (11444,'cbnz','x3'),(11447,'cbnz','x3'),(11467,'cbz','x5'),
                    (11469,'cbnz','x5'),(11512,'cbnz','x4')]:
    assert v.op(pc).mnemonic == op and v.op(pc).op_str.startswith(reg+',')
sampler = Image(sys.argv[3], 11458, old)
prior = Image(sys.argv[4], 11023)
assert sampler.diff(old) == {2477,2513,8860,10270,10870}
sampler.targets({2477:11450,2513:11445,8860:11447,10270:11452,10870:11455,
                 11411:11439,11422:73,11445:11407,11446:4435,11447:11407,
                 11449:8861,11450:11407,11451:4638,11452:11407,11454:10271,
                 11455:11407,11457:8861})
assert sampler.body[11407*4:11422*4] == prior.body[10972*4:10987*4]
assert sampler.body[11423*4:11445*4] == prior.body[10988*4:11010*4]
for launch, original in [(11448,8860),(11453,10270),(11456,10870)]:
    assert sampler.op(launch).bytes == old.op(original).bytes
current = Image(sys.argv[5], 11566, v)
assert current.diff(v) == sampler.diff(old)
current.targets({2477:11558,2513:11553,8860:11555,10270:11560,10870:11563,
                 11519:11547,11530:73,11553:11515,11554:4435,11555:11515,
                 11557:8861,11558:11515,11559:4638,11560:11515,11562:10271,
                 11563:11515,11565:8861})
for pc in range(11515,11566):
    if pc not in (11530,11554,11557,11559,11562,11565):
        assert current.op(pc).bytes == sampler.op(pc-108).bytes
print('Verified v45 zero runs, partition prefetch, bounded byte queue and both samplers')
