"""Check the v38 scheduler, numeric Snappy pairs and bounded key windows."""
import sys
from packed_image import Image, cs


prev = Image(sys.argv[1], 10459)
v = Image(sys.argv[2], 10574, prev)
assert v.diff(prev) == {
    298, 4442, 4649, 4653, 4748, 4749, 6156, 9773, 9774, 9775, 9776, 9779,
    9782, 9783, 9784, 9785, 9786, 9788, 9789, 9793, 9794, 9795, 9798, 9800,
    9807, 9808, 9810, 10045, 10064, 10069, 10071, 10075, 10080, 10103, 10106, 10145,
}
assert len(list(cs.disasm(v.body[10459*4:],10459*4))) == 115

# Claim the number of groups remaining before 315. Every visitor checks
# the argv slot, even if two paths refer to the same physical file.
v.targets({294:298, 298:10459, 4442:10470, 4443:2532, 4649:10494, 4653:1573,
           4747:4427, 4749:10525, 10461:299, 10463:299, 10468:10520, 10469:299,
           10471:4447, 10476:10479, 10481:10484, 10483:4447, 10486:1241,
           10490:1241, 10492:10484, 10493:4447, 10496:73, 10507:10501, 10508:1652,
           10510:10497, 10514:10509, 10519:1581, 10524:10469, 10526:4427})
v.expect({315:'sub x29, x29, #1', 1573:'add x9, x9, #8', 1574:'str x9, [sp, #0x200]',
          2591:'str xzr, [sp, #0x188]', 2972:'mov x1, #0x8000', 4427:'cset x24, eq',
          4428:'mov x9, #8', 4435:'add x9, x19, #0x80', 4437:'str x9, [sp, #0x190]',
          4748:'cmp x22, #8', 8887:'str x9, [sp, #0x3a8]',
          10459:'mov x26, x0', 10460:'ldr x9, [sp, #0x190]', 10462:'ldr x9, [sp, #0x188]',
          10464:'ldr x9, [sp, #0x3a8]', 10465:'add x9, x9, #0x280',
          10466:'ldr x10, [sp, #0x200]', 10467:'str x10, [x9, #8]',
          10470:'ldr x9, [sp, #0x190]', 10472:'ldr x11, [sp, #0x3a8]',
          10473:'add x11, x11, #0x280', 10474:'add x10, x29, #1',
          10475:'ldr x9, [sp, #0x188]', 10477:'mov x9, x11', 10479:'ldr x12, [x11, #0x10]',
          10480:'cmp x12, x10', 10482:'str xzr, [x11, #0x10]', 10484:'ldaxr x12, [x9]',
          10485:'cmp x12, x10', 10487:'ldr x12, [x9, #8]', 10488:'ldr x11, [sp, #0x200]',
          10489:'cmp x12, x11', 10491:'stlxr w12, x29, [x9]', 10494:'ldr x15, [sp, #0x3a8]',
          10495:'ldr x14, [x15, #0x290]', 10497:'add x11, x10, #0x200',
          10498:'add x12, x11, #8, lsl #12', 10501:'ldar x4, [x11]',
          10502:'cmp x4, x14', 10503:'csel x13, x11, x13, hi', 10504:'csel x14, x4, x14, hi',
          10505:'add x11, x11, #1, lsl #12', 10506:'cmp x11, x12',
          10509:'ldaxr x14, [x13]', 10511:'ldr x9, [x13, #8]', 10512:'sub x11, x14, #1',
          10513:'stlxr w12, x11, [x13]', 10515:'str x13, [sp, #0x188]',
          10516:'str x14, [x15, #0x290]', 10517:'str x9, [sp, #0x200]',
          10518:'ldur x1, [x9, #-8]', 10520:'str x29, [x9, #0x10]',
          10521:'subs x10, x29, #1', 10522:'csel x10, x10, xzr, hs',
          10523:'stlr x10, [x9]', 10525:'ccmp xzr, xzr, #0, lo'})
assert 0x208+8 <= 0x280 == 0x80+0x200
assert 0x280 % 128 == 0 and 7*4096 + 0x290 + 8 <= 0x8000

# The first load reads eight bytes after the tag. The second reads two
# offset bytes even for a one-byte offset, then validates actual distance.
v.targets({9775:1253, 9781:1257, 9791:8714, 9802:1257, 9805:1257, 9811:9771})
v.expect({9773:'cmp x4, #0x12', 9774:'ccmp x5, #0xf, #0, hs', 9776:'add x1, x0, #2',
          9779:'cmp x15, #0x20', 9782:'add x1, x1, x15, lsr #2', 9783:'ldr x2, [x0]',
          9784:'sub x16, x1, x0', 9785:'mov x0, x1', 9786:'str x2, [x13]',
          9788:'ldurh w17, [x0, #1]', 9789:'ldrb w15, [x0], #1',
          9793:'lsl w2, w15, #3', 9794:'bfxil w2, w17, #0, #8',
          9795:'sub x4, x13, x12', 9798:'add x1, x0, x10', 9800:'cmp x5, #8',
          9807:'ldr x2, [x5]', 9808:'str x2, [x13]', 9810:'mov x0, x1'})
assert 1+8+1+2 <= 18 and 8+8 <= 16

# Only fused all-present PLAIN uses a zero destination. Its reference
# scratch is dead and the page payload lives at +160 MiB or in the file.
v.targets({6156:10532, 10045:10527, 10064:10544, 10145:10561, 10531:10081,
           10533:6157, 10542:10060, 10543:10547, 10546:10107, 10553:6157,
           10556:10550, 10559:10060, 10560:10107, 10562:5413, 10572:5452, 10573:5422,
           **{pc:10554 for pc in (10069,10071,10075,10080,10103,10106)}})
v.expect({1364:'mov x4, #0xa000000', 10043:'mov x1, #0', 10527:'ldr x12, [sp, #0x10]',
          10528:'mov x2, #0x2000000', 10529:'add x12, x12, x2', 10530:'fmov d24, x12',
          10532:'and x13, x13, #0x3fffff', 10534:'ldr x14, [sp, #0x630]',
          10535:'add x14, x14, #0x400, lsl #12', 10536:'add x14, x14, x13, lsl #2',
          10537:'prfm pldl1keep, [x14]', 10538:'stp x0, x13, [x12], #0x10',
          10539:'fmov x14, d24', 10540:'sub x5, x12, x14', 10541:'cmp x5, #0x100',
          10544:'fmov x14, d24', 10545:'cmp x12, x14', 10547:'fmov d25, x10',
          10548:'fmov d26, x12', 10549:'mov x12, x14', 10550:'ldp x0, x13, [x12], #0x10',
          10551:'ldur w9, [x0, #-4]', 10552:'add x10, x0, x9', 10554:'fmov x14, d26',
          10555:'cmp x12, x14', 10557:'fmov x12, d24', 10558:'fmov x10, d25',
          10561:'cmp x9, #8', 10563:'sub x14, x9, #8', 10564:'ldr x2, [x0]',
          10565:'ldur x5, [x15, #4]', 10566:'eor x2, x2, x5', 10567:'add x5, x15, #4',
          10568:'ldr x5, [x5, x14]', 10569:'ldr x14, [x0, x14]',
          10570:'eor x5, x5, x14', 10571:'orr x2, x2, x5'})
assert 0x2000000 + 16*16 <= 0xa000000
assert 0x400000 + (0x3fffff+1)*4 <= 68*1024*1024
for n in range(8,16):
    assert set(range(8)) | set(range(n-8,n)) == set(range(n))
for op, pcs in {'b.lo':(10507,10542,10556,10562), 'b.ls':(9775,), 'b.eq':(10546,),
                'b.ne':(10481,10486,10490), 'cbz':(4442,4649,10461,10471,10508,10510,10572),
                'cbnz':(10463,10476,10492,10496,10514,10533,10559)}.items():
    for pc in pcs:
        assert v.op(pc).mnemonic == op

sampler = Image(sys.argv[3],10622,v)
older = Image(sys.argv[4],10507)
assert sampler.diff(v) == {2477,2513,8860,10270}
sampler.targets({2477:10617,2513:10612,8860:10614,10270:10619,10578:10606,
                 10589:73,10612:10574,10613:4435,10614:10574,10616:8861,
                 10617:10574,10618:4638,10619:10574,10621:10271})
assert sampler.body[10574*4:10589*4] == older.body[10459*4:10474*4]
assert sampler.body[10590*4:10612*4] == older.body[10475*4:10497*4]
print('Verified per-file group tickets, numeric copy bounds, batched byte lookups and profiler')
