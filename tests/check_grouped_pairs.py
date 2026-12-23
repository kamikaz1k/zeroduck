"""Audit the v44 pair arena, cache lines, replay and relocated member lookup."""
import sys
from packed_image import Image, cs

old = Image(sys.argv[1],11095)
v = Image(sys.argv[2],11407,old)
assert len(list(cs.disasm(v.body[11033*4:],11033*4))) == 374
entry = {2090:11304,2476:11040,3019:11058,5600:11261,5641:11270,5687:5679,
         5975:11069,5981:11107,6124:11137,7824:11245,7826:11145,7832:11289,
         7835:11302,7846:11259,7857:11266,9674:11033,9680:11037,10250:11051,
         10272:11054,10285:11205,10294:11150,10346:11231}
members = {6367:11383,6368:11362,6393:11353,6401:11356,6448:11345}
assert {pc for pc in v.diff(old) if pc<11033} == set(entry)|set(members)|{5686,6121,7823,10991}
v.targets(entry)
v.targets(members)
# Preserve all 62 instructions of the v43 IN index except six external jumps.
moved = {11348:6372,11355:6394,11361:6402,11380:4818,11382:4820,11387:6415}
v.targets(moved)
for pc in range(11345,11407):
    if pc in moved:
        assert v.op(pc).mnemonic==old.op(pc-312).mnemonic
    else:
        assert v.op(pc).bytes==old.op(pc-312).bytes
v.targets({
    11034:10909,11036:9675,11038:10115,11039:9682,11042:11050,11044:11050,
    11046:11050,11047:11322,11050:2477,11052:6786,11053:10251,11054:11056,
    11057:10273,11059:11067,11061:11067,11063:11067,11068:3020,11070:11105,
    11072:11104,11074:11102,11076:11101,11078:11101,11090:11094,11092:11089,
    11093:11100,11095:11100,11097:4886,11099:11087,11103:11105,11106:5976,
    11108:6180,11116:11130,11121:11135,11124:11119,11132:2088,11134:11199,
    11136:6180,11138:11141,11140:6125,11144:11141,11146:2088,11148:2088,
    11149:11324,11151:10353,11157:11198,11158:11198,11161:11164,11163:11160,
    11171:11169,11175:11195,11180:11326,11183:11190,11186:11195,11189:11329,
    11190:11218,11194:11191,11196:11174,11197:10286,11198:11133,11200:10286,
    11202:11199,11204:11332,11207:10286,11208:10286,11216:11214,11217:10286,
    11224:11228,11225:11191,11230:11195,11232:11243,11233:11243,11236:11241,
    11240:11237,11242:11235,11244:10347,11245:5975,11247:5975,11251:11255,
    11253:11249,11254:11257,11256:5975,11258:7832,11260:5593,11262:6136,
    11265:5614,11268:7854,11269:7858,11271:6616,11276:6616,11280:11287,
    11288:11275,11296:11299,11298:11302,11301:2088,11303:7833,11306:537,
    11312:11318,11316:11313,11320:11311,11321:537,11323:11334,11324:11195,
    11325:11199,11328:11181,11330:11181,11333:11105,11342:11050,11344:11048})
# The two flags have different lifetimes. +128 remains set only until
# the first successful barrier. +144 is still needed by the parent merge.
v.expect({5686:'eor x13, x13, x13, lsr #32',5951:'mov x1, #0x40000000',
          6121:'add x14, x2, #0x10',7823:'add x14, x14, #0x10',
          11041:'ldr x9, [sp, #0x648]',11043:'ldr x10, [sp, #0x788]',
          11045:'ldr x10, [sp, #0x680]',11048:'str x10, [x9, #0x80]',
          11049:'str x10, [x9, #0x90]',10254:'str xzr, [x0, #0x80]',
          11060:'ldr x4, [x4, #0x90]',11062:'ldr x4, [x26, #0x38]',
          11065:'str x5, [x26, #0x10]',11066:'str xzr, [x4]',
          11073:'ldr x5, [x2, #0x38]',11075:'add x5, x1, #0x180',
          11077:'add x5, x5, #8',11079:'ldr x5, [x1, #0x98]',
          11086:'mov x12, #0x40000',11087:'and x4, x4, #0x3ffff',
          11088:'add x10, x5, x4, lsl #4',11089:'ldxr x15, [x10]',
          11091:'stxr w15, x14, [x10]',11100:'add x5, x10, #8',
          11101:'str x5, [x2, #0x38]',11104:'add x14, x2, #8',
          11335:'mov x1, #0x20800000',11337:'mov x3, #0x21',
          11340:'mov x8, #0xde',11341:'svc #0',11343:'str x0, [x9, #0x98]'})
# Reserve whole pages from a length counter. A failed reservation must
# leave the length at capacity. A full partition always uses shared replay.
v.expect({11105:'eor x4, x16, x14, ror #23',11109:'and x15, x4, #0x3f',
          11110:'mov x10, #0x2c00000',11111:'add x10, x10, x30',
          11112:'add x10, x10, #1',11113:'add x5, x10, x15, lsl #3',
          11115:'tst x10, #0xfff',11117:'add x10, x1, #1, lsl #12',
          11118:'add x12, x10, x15, lsl #3',11119:'ldxr x10, [x12]',
          11120:'cmp x10, #0x800, lsl #12',11122:'add x2, x10, #1, lsl #12',
          11123:'stxr w15, x2, [x12]',11126:'ldr x12, [x1, #0x98]',
          11127:'add x12, x12, #0x800, lsl #12',11128:'add x12, x12, x15, lsl #23',
          11130:'stp x14, x16, [x10], #0x10',11133:'mov x13, #0',
          11152:'ldr x0, [x25, #0x98]',11153:'add x0, x0, #0x800, lsl #12',
          11154:'add x0, x0, x24, lsl #23',11156:'cmp x12, #0x800, lsl #12',
          11164:'add x5, x26, x13, lsl #1',11165:'lsr x13, x13, #3',
          11166:'sub x13, x13, #1',11169:'stp q0, q0, [x3], #0x20',
          11174:'ldp x14, x16, [x0], #0x10',11176:'eor x4, x16, x14, ror #23',
          11181:'add x5, x26, x4, lsl #4',11182:'ldp x10, x12, [x5]',
          11184:'cmp x10, x14',11185:'ccmp x12, x16, #0, eq',
          11188:'and x4, x4, x13',11326:'mov x8, #0x80',
          11327:'and x4, x13, x4, lsr #6',11329:'subs x8, x8, #1'})
# 16 MiB table and 64 KiB cache. Composite pages own a separate 16 KiB
# cache at the same address used by the mutually exclusive log cursors.
v.expect({10991:'mov x1, #0x1010000',11209:'mov x6, #0x1000000',
          11211:'add x5, x6, #0x10, lsl #12',11220:'and x10, x10, #0xfff0',
          11223:'cmp x9, x14',11235:'ldp x9, x12, [x6], #0x10',
          11239:'stxr w2, x10, [x9]',11243:'str x7, [x27]',
          11246:'cmp x16, x14',11248:'sub x4, x14, #0x10',
          11250:'cmp x10, x14',11252:'stxr w10, x16, [x4]',
          11255:'cmp x10, x16',11257:'sub x10, x14, #8',
          11263:'sub x3, x3, #1',11267:'lsr x5, x5, #0x1e',
          11273:'add x2, x2, #2, lsl #12',11279:'lsr x6, x6, #0x1e',
          11282:'add x5, x5, #0x10',11283:'stp x5, x7, [x2]',
          11284:'stp x6, xzr, [x2, #0x10]',11286:'add x2, x2, #0x20',
          11289:'mov x2, #0x2c00000',11293:'ubfx x4, x4, #5, #0xa',
          11294:'add x2, x2, x4, lsl #4',11297:'cmp x4, x10',
          11307:'mov x2, #0x2c00000',11310:'add x4, x2, #4, lsl #12',
          11315:'stxr w14, x12, [x10]',11317:'stp xzr, xzr, [x2]'})
mib=1<<20
assert 4096+64*8<=8192 and 8192+64*32<4*mib
assert 2**18*16==4*mib and 8*mib+64*(1<<23)==520*mib
assert 44*mib+max(64*8,1024*16) < 48*mib
assert 16*mib+4096*16==0x1010000
for size in range(4096,8*mib+1,4096):
    span = 1<<(size-1).bit_length()
    assert span*2<=16*mib
    slots = span>>3
    assert slots*16==2*span and slots>=2*(size//16)
    assert not slots&(slots-1)
for pc in (11121,11157,11161,11276):
    assert v.op(pc).mnemonic=='b.hs'
for pc in (11116,11251,11256,11298,11330):
    assert v.op(pc).mnemonic=='b.ne'
# Every fault injector has a narrowly delimited binary diff.
changes=[{11120,11156},{11326},{11158},{9673},{10279,10977},{11341},{10263},{10263},{10348}]
assert len(sys.argv)==3+len(changes)
for path,edited,extra in zip(sys.argv[3:],changes,[0]*7+[6,2]):
    trial=Image(path,11407+extra,v)
    assert trial.diff(v)==edited
    if extra==6:
        trial.targets({10263:11407,11408:11411,11410:10264,11412:10264})
        trial.expect({11407:'cmp x20, #2',11409:'svc #0',11411:'mov x0, #-0xc'})
    elif extra==2:
        trial.targets({10348:11407,11407:73,11408:10998})
    else:
        for pc in edited:
            if pc in (11158,9673):
                trial.targets({11158:11198} if pc==11158 else {9673:9698})
            else:
                trial.expect({pc:{11120:'cmp x10, #1, lsl #12',11156:'cmp x12, #1, lsl #12',
                                 11326:'mov x8, #1',10977:'mov x1, #0'}.get(pc,'mov x0, #-0xc')})
print('Grouped pairs, private counts, composite ranking, IN relocation and nine fault controls verified')
