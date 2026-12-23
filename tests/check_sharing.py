"""Check v40 helper ownership, mutable term relocation and dictionary lifetime."""
import sys
from packed_image import Image, cs

prev=Image(sys.argv[1],10817)
v=Image(sys.argv[2],10972,prev)
assert v.diff(prev)=={1228,2328,2330,2334,2335,2387,2390,2391,2392,
                       8848,8952,8976,9673,9689,9701,9711,9725}
assert len(list(cs.disasm(v.body[10817*4:],10817*4)))==155
# The dictionary reference is reset per chunk, independently of the
# active encoding. Both page versions check for a missing dictionary.
v.expect({1228:'stp x12, xzr, [sp, #0x48]',2804:'str x0, [sp, #0x50]',
          2328:'ldr x13, [sp, #0x50]',2334:'str x13, [sp, #0x40]',
          2343:'str xzr, [sp, #0x40]',2388:'str xzr, [sp, #0x40]',
          2390:'ldr x4, [sp, #0x50]',2391:'str x4, [sp, #0x40]'})
v.targets({2329:2219,2330:2334,2335:2344,2387:2390,2392:2394,2394:2219})
# Helpers carry a copy of the 2048-byte frame plus 32 bytes of saved
# registers. The copied SP + 0x10 and +0x240 both address private scratch.
v.targets({8848:10817,10820:10878,10824:10878,10833:10878,10839:10874,
           10848:10845,10859:10874,10860:10868,10865:8855,10871:8861,10879:8849,
           8976:10880,10882:10885,10884:8977,10887:8977,8909:6784,8951:8945,
           8952:10888,10893:10898,10900:10892,10902:8921})
v.expect({8846:'stp x0, x1, [sp, #-0x20]!',8928:'cmp x4, #3',10817:'ldr x0, [sp, #0x690]',
          10818:'ldr x1, [sp, #0x698]',10821:'ldr x0, [sp, #0x30]',10822:'ldr x1, [sp, #0x260]',
          10826:'mov x1, #0x29200000',10827:'mov x2, #3',10828:'mov x3, #0x22',
          10831:'mov x8, #0xde',10834:'mov x5, x0',10835:'mov x1, #0x10000',
          10836:'mov x2, #0',10837:'mov x8, #0xe2',10840:'add x1, x5, #0x200, lsl #12',
          10842:'sub x1, x1, #0x820',10845:'ldp q0, q1, [x2], #0x20',
          10846:'stp q0, q1, [x3], #0x20',10850:'str x0, [x1, #0x1a8]',
          10851:'str x4, [x1, #0x30]',10852:'str x4, [x1, #0x260]',10853:'mov x0, #0x111',
          10857:'mov x8, #0xdc',10861:'ldr x4, [sp, #0x3c8]',10862:'add x4, x4, #0x300',
          10863:'ldr x2, [sp, #0x818]',10864:'str x5, [x4, x2, lsl #3]',
          10869:'ldp x0, x1, [sp], #0x20',10870:'mov x4, #-2',10875:'mov x1, #0x29200000',
          10876:'mov x8, #0xd7',10878:'mov x0, #0x11',10881:'cmn x0, #2',
          10885:'ldr x0, [sp, #0x188]',8975:'mov x2, #0x12000000',8977:'mov x2, #0x1a000000',
          10889:'ldr x4, [sp, #0x3b8]',10890:'add x4, x4, #0x300',10891:'mov x5, #3',
          10894:'str xzr, [x4]',10895:'mov x1, #0x29200000',10896:'mov x8, #0xd7',
          10898:'add x4, x4, #8',10899:'subs x5, x5, #1'})
assert 0x280+24<=0x300 and 0x300+3*8<=4096
assert 0x820%32==0 and 0x10000+0x820<2<<20
assert 0x29200000-(2<<20)==656<<20
# After the stack, copy exactly 25 vectors per 400-byte predicate. The
# relocated end pointer stays within the destination's 16-pair array.
v.targets({9673:10903,9689:10922,9701:10925,9711:10931,9725:10934,
           10904:9674,10921:9680,10923:9690,10924:9698,10930:9702,10933:9712,
           10935:10970,10937:10945,10947:10970,10958:10955,10968:10950,10971:9726,
           **{p:10924 for p in (10906,10908,10920,10941,10943,10953,10962,10964)}})
v.expect({10903:'ldr x9, [sp, #0x438]',10905:'ldr x9, [sp, #0x600]',10907:'ldr x9, [sp, #0x630]',
          10909:'ldr x9, [sp, #0x680]',10910:'ldr x10, [sp, #0x640]',10912:'ldr x10, [sp, #0x6a0]',
          10914:'ldr x10, [sp, #0x7a0]',10916:'ldr x10, [sp, #0x7d0]',10918:'ldr x10, [sp, #0x678]',
          10925:'ldr x11, [sp, #0x798]',10926:'ldr x9, [sp, #0x790]',10927:'sub x11, x11, x9',
          10928:'mov x1, #0x200000',10929:'add x1, x1, x11',10931:'sub x1, x9, x0',
          10932:'add x1, x1, x11',10936:'ldr x2, [sp, #0x470]',10939:'sub x2, x2, x3',
          10940:'cmp x2, #0x500',10942:'cmp x2, #0x600',10945:'str x2, [x1, #0x470]',
          10949:'str x9, [x1, #0x790]',10952:'ldr x5, [x2, #0x30]',
          10954:'add x4, x9, #0x190',10955:'ldr q0, [x2], #0x10',10956:'str q0, [x9], #0x10',
          10959:'ldr x5, [x11, #0x28]',10960:'sub x5, x5, x0',10961:'cmp x5, #0x90',
          10963:'cmp x5, #0x190',10965:'add x5, x11, x5',10966:'str x5, [x11, #0x28]',
          10969:'str x9, [x1, #0x798]',10970:'mov x0, #0x111'})
assert 0x190==0x90+16*16==25*16
for branch, pcs in {'cbz':(2329,2394,10860,10893,10906,10908),
                    'cbnz':(10820,10839,10920,10923,10953),'b.lo':(10848,10941,10958,10962,10968),
                    'b.hi':(10943,10964),'tbnz':(10833,10859)}.items():
    for pc in pcs:
        assert v.op(pc).mnemonic==branch
strict=Image(sys.argv[3],10972,v)
fallback=Image(sys.argv[4],10972,v)
assert strict.diff(v)=={9698,10878} and fallback.diff(v)=={9673,10817}
strict.targets({9698:73,10878:73})
fallback.targets({9673:9698,10817:10878})
sampler = Image(sys.argv[5],11023,v)
older = Image(sys.argv[6],10622)
assert sampler.diff(v) == {2477,2513,8860,10270,10870}
sampler.targets({2477:11015,2513:11010,8860:11012,10270:11017,10870:11020,
                 10976:11004,10987:73,11010:10972,11011:4435,11012:10972,
                 11014:8861,11015:10972,11016:4638,11017:10972,11019:10271,
                 11020:10972,11022:8861})
assert sampler.body[10972*4:10987*4] == older.body[10574*4:10589*4]
assert sampler.body[10988*4:11010*4] == older.body[10590*4:10612*4]
for launch,original in [(11013,8860),(11018,10270),(11021,10870)]:
    assert sampler.body[launch*4:launch*4+4] == v.body[original*4:original*4+4]
print('Verified independent workers, helper stacks and scratch, predicate relocation and ID returns')
