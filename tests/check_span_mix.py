"""Inspect short keys, adaptive byte probes, integer references and profiling."""
import sys
from packed_image import Image, cs

old = Image(sys.argv[1],11830)
v = Image(sys.argv[2],12065,old)
entry = {836:11982,2817:11909,4804:11913,4853:11928,9032:11934,
         9864:11841,9873:11854,10121:11830}
assert v.diff(old)==set(entry)
assert len(list(cs.disasm(v.body[11830*4:],11830*4)))==235
v.targets(entry)
# The first two bytes are present before the halfword load. Only length
# three reaches the third byte. Longer tails retain the ordinary multiplier.
v.targets({11831:5679,11833:5396,11836:11839,11840:5402})
v.expect({10120:'cmp x9, #0x10',11830:'cmp x9, #3',11832:'cmp x9, #2',
          11834:'ldrh w5, [x14]',11835:'rev16 w5, w5',11837:'ldrb w15, [x14, #2]',
          11838:'orr w5, w5, w15, lsl #16',11839:'eor x13, x5, x9, lsl #18'})
# Count and classification both choose the smaller of the next block and
# end - learned_offset - width. D23 is zero on a fresh classifier page.
v.targets({
    11844:9865,11847:11846,11853:11911,11854:9489,11856:4820,
    11857:11877,11858:11875,11868:9507,11870:9516,11874:11861,11876:4806,
    11878:11907,11893:11900,11895:9516,11899:11881,11902:11905,11904:9507,
    11906:9507,11908:11858,11910:11465,11912:9865,11915:11854,
    11917:4818,11920:11919,11927:11854,11933:4804,
    9507+4:4811,4813:4846,4847:4818,4849:4820,4852:4846})
v.expect({
    11842:'mov x2, #0',11846:'ldrb w15, [x3, #1]!',11848:'sub x2, x3, x5',
    11849:'sub x2, x2, #1',11850:'ldrb w15, [x5, x2]',11855:'subs x9, x9, x2',
    11859:'sub x13, x10, x2',11860:'sub x13, x13, #0x10',
    11861:'ldr q1, [x0]',11862:'ldr q2, [x0, x2]',11865:'and v1.16b, v1.16b, v2.16b',
    11873:'csel x0, x0, x13, lo',11877:'cmp x9, #0x20',
    11879:'sub x13, x10, x2',11880:'sub x13, x13, #0x20',
    11881:'add x14, x0, x2',11882:'ldp q1, q2, [x0]',11883:'ldp q6, q7, [x14]',
    11888:'and v1.16b, v1.16b, v6.16b',11889:'and v2.16b, v2.16b, v7.16b',
    11898:'csel x0, x0, x13, lo',11905:'add x0, x0, #0x10',11907:'cmp x9, #0x10',
    11909:'fmov d23, xzr',11911:'fmov d23, x2',11913:'fmov x2, d23',
    11914:'sub x9, x10, x0',11926:'fmov d23, x2',11928:'sub x2, x13, x5',
    11929:'sub x2, x2, #1',11930:'dup v5.16b, w14',11931:'fmov d23, x2',
    11932:'mov x0, x9',4846:'ldrb w14, [x13], #1',4848:'cmp x0, x10'})
for pc,op in [(10121,'b.lo'),(11831,'b.hi'),(11833,'b.lo'),(11836,'b.eq'),
              (11854,'cbz'),(11856,'b.ls'),(11858,'b.lo'),(11878,'b.lo'),
              (11960,'b.hi'),(11962,'b.lo'),(12049,'b.hs')]:
    assert v.op(pc).mnemonic==op
# Integer dictionary lookups reuse the existing checked decoder. Only the
# dictionary itself is substituted. Keep the raw pointer at SP + 0x50.
v.targets({
    11935:11981,11937:11981,11939:11981,11945:11981,11948:11951,
    11950:11981,11953:11981,11957:11981,11958:11981,11960:11981,
    11962:11981,11964:11981,11971:11977,11975:11972,11976:763,
    11980:11977,11981:763,11983:11986,11985:837,11990:11988,
    12006:12017,12007:12063,12011:12004,12012:9115,12016:12008,
    12018:12021,12020:12022,12028:12060,12034:12042,12037:12055,
    12041:12058,12049:9120,12057:12061,12059:12033,12062:12013,12064:12010})
v.expect({
    11934:'fmov d27, xzr',11936:'ldr x4, [sp, #0x648]',11938:'ldr x4, [sp, #0x608]',
    11940:'ldr x4, [sp, #0x440]',11941:'ldr x5, [sp, #0x438]',
    11943:'ldr x5, [sp, #0x460]',11946:'ldr x4, [sp, #0x780]',
    11947:'cmp x4, #2',11949:'cmp x4, #4',11951:'ldr x4, [sp, #0x70]',
    11952:'cmp x4, x24',11954:'ldr x4, [sp, #0x270]',11955:'add x5, sp, #0x290',
    11959:'cmp x11, #0x10, lsl #12',11961:'cmp x24, x11, lsl #1',
    11963:'ldr x5, [sp, #0x78]',11965:'mov x10, #0x2a00000',
    11966:'add x10, x10, x5',11967:'fmov d27, x10',
    11972:'str x4, [x10, x4, lsl #3]',11977:'str w4, [x10, x4, lsl #2]',
    11982:'fmov x5, d27',11987:'add x1, x5, x11, lsl #2',
    11988:'stp xzr, xzr, [x5], #0x10',11991:'ldr x30, [sp, #0x78]',
    11992:'mov x12, #0x3000000',11997:'add x12, x12, x4, lsl #2',
    12002:'ldr x11, [sp, #0x50]',12003:'mov x13, x24',
    12004:'ldr x4, [x0], #8',12005:'ldr w1, [x10, x4, lsl #2]',
    12009:'str w1, [x12], #4',12015:'stur x3, [x2, #7]',
    12019:'ldr x15, [x11, x4, lsl #3]',12021:'ldrsw x15, [x11, x4, lsl #2]',
    12031:'and x1, x1, #0x3ffff',12032:'add x1, x30, x1, lsl #6',
    12040:'and x3, x3, #0xffffff',12048:'cmp x3, #0x20, lsl #12',
    12050:'mov x17, #0x1100000',12052:'str x1, [x17, x3, lsl #3]',
    12056:'add x1, x1, #1',12061:'str w1, [x10, x4, lsl #2]',
    12063:'str wzr, [x12], #4'})
mib = 1<<20
assert (1<<18)*64 == 16*mib < 1<<31
assert 17*mib+8*(1<<17) < 42*mib
assert 42*mib+65536*8 < 44*mib < 48*mib
assert 544*mib+48*mib+(1<<24)*4==656*mib
print('Verified short keys, legal vector starts and exact ID-reference storage')
