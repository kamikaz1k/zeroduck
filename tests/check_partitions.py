"""Check the packed exact-set dispatch, partition limits and both barriers."""
import sys
from packed_image import Image, cs

prev = Image(sys.argv[1],10158)
v = Image(sys.argv[2],10459,prev)
assert v.diff(prev)=={2510,5831,5867,9588,9673}|set(range(8703,8711))|set(range(9757,9765))
assert len(list(cs.disasm(v.body[10158*4:],10158*4)))==301
v.targets({2510:10249,5831:10349,8710:9738,9764:8677,9588:10388,
           10159:10247,10161:10247,10165:10247,10168:10178,10173:10356,10175:10383,
           10177:10167,10179:10247,10181:10247,10190:10188,10204:10195,10211:10223,
           10215:10221,10217:10212,10220:10223,10228:10210,10236:10239,10240:10230,
           10246:10351,10248:5832,10250:6786,10253:6786,10264:10270,10265:2495,
           10268:10257,10269:2493,10280:2511,10288:10346,10291:10286,10293:10286,
           10294:10353,10297:10341,10301:10299,10309:10307,10317:10335,
           10324:10332,10326:10336,10330:10323,10331:10341,10334:10336,10337:10316,
           10340:10286,10344:10247,10345:10286,10348:1512,10349:525,10350:10158,
           10355:10295,10357:10383,10364:10362,10380:10370,10386:10167,10387:10176,
           10388:10457,10390:10457,10392:10457,10394:10457,10401:10397,
           10402:10425,10405:10457,10407:10457,10413:9615,10417:10419,
           10421:10411,10423:9613,10424:10403,10439:10452,10442:10452,
           10451:10438,10455:9615,10456:9613,10458:9589})

# File and row group workers receive independent guarded stacks. Individual
# loads must still use exactly the two 64-byte windows checked in v35.
assert v.op(9673).mnemonic=='nop'
v.expect({9674:'ldr x9, [sp, #0x608]',9725:'mov x0, #0x111'})
for i in (8703,9757):
    v.expect({i:'ldr q0, [x5]', i+1:'ldr q1, [x5, #0x10]', i+2:'stp q0, q1, [x13]',
              i+3:'ldr q0, [x5, #0x20]', i+4:'ldr q1, [x5, #0x30]',
              i+5:'stp q0, q1, [x13, #0x20]',i+6:'add x13, x13, x16'})

# Only a parallel, single-pass integer set accepting every physical value
# can defer insertion. The size heuristic never bypasses a predicate.
assert v.op(5867).mnemonic==v.op(10352).mnemonic=='ret'
v.expect({10351:'add x0, x0, x12, lsl #3',1380:'cmp x0, x6'})
v.expect({5829:'ldr x2, [sp, #0x3c8]',10158:'ldr x4, [sp, #0x3a8]',
          10160:'ldr x4, [sp, #0x680]',10162:'ldr x4, [sp, #0x98]',
          10163:'and x4, x4, #7',10164:'cmp x4, #7',10166:'add x4, x5, #0x80',
          10172:'cmp x0, x3',10174:'cmp x12, #0x40',10176:'stxr w2, x3, [x4]',
          10180:'ldr x4, [x5, #0x88]',10356:'cmp x12, #0x100',
          10358:'sub sp, sp, #0x100',10360:'add x15, x1, #0x100',
          10369:'add x17, x0, #0x800',10370:'ldr x14, [x15], #8',
          10374:'and x16, x14, #0xff',10376:'strb w2, [x1, x16]',
          10381:'add sp, sp, #0x100',10385:'ldxr x1, [x4]'})

# A physical value is hashed identically during sizing, scattering and local
# reduction. The 64 log bases are staggered by 128 bytes. The old overflow
# table ends before the log, leaving both live during fallback.
for i in (10196,10231,10318):
    v.expect({i:'eor x14, x15, x15, lsr #32',i+1:'mul x14, x14, x2',
              i+2:'eor x14, x14, x14, lsr #47'})
for i in (10191,10312):
    v.expect({i:'mov x2, #0x79b1',i+1:'movk x2, #0x9e37, lsl #16'})
v.expect({10182:'sub sp, sp, #0x820',10183:'add x1, sp, #0x800',
          10194:'add x9, x0, x12, lsl #3',10199:'and x16, x14, #0x3f',
          10206:'add x4, x5, #1, lsl #12',10207:'mov x23, #0x1c000000',
          10209:'mov x17, #0x800000',10212:'ldxr x14, [x4]',10213:'add x15, x14, x3',
          10214:'cmp x15, x17',10216:'stxr w16, x15, [x4]',
          10221:'str x17, [x5, #0x88]',10222:'str xzr, [x10, x11, lsl #3]',
          10223:'add x23, x23, #0x80',10225:'add x23, x23, x17',
          10227:'cmp x11, #0x40',10234:'and x16, x14, #0x3f',
          10237:'str x15, [x17], #8',10244:'add sp, sp, #0x820',
          10245:'ldr x4, [x5, #0x88]',10247:'mov x1, #0x8000000',
          10353:'add x0, x23, x24, lsl #23',10354:'add x0, x0, x24, lsl #7'})
assert 64*8 <= 2048 and 0x820%16==0
assert (128<<20)+((1<<22)+(1<<25)+4096)*8 < (448<<20)
assert (448<<20)+64*(8<<20)+63*128 < 1<<30

# The parent clears the active flag before forking the reducers. Reuse the
# checked wait loop. Only the owner adds to each worker's result slot.
v.expect({10251:'ldr x1, [x0, #0x80]',10254:'str xzr, [x0, #0x80]',
          10255:'mov x22, x20',10256:'mov x20, #0',10257:'mov x0, #0x11',
          10267:'cmp x20, x22',10270:'add x27, x19, x20, lsl #12',
          10272:'ldr x7, [x27]',10273:'mov x1, #0x1000000',10275:'mov x3, #0x22',
          10282:'add x21, x25, #0x100',10283:'add x22, x25, #1, lsl #12',
          10284:'mov x23, #0x1c000000',10286:'ldxr x24, [x21]',10287:'cmp x24, #0x40',
          10290:'stxr w2, x1, [x21]',10292:'ldr x12, [x22, x24, lsl #3]',
          10295:'lsr x12, x12, #3',10296:'ldr x1, [x25, #0x88]',
          10299:'lsl x1, x1, #1',10300:'cmp x1, x12',10302:'lsl x1, x1, #1',
          10303:'add x4, x26, x1, lsl #3',10304:'sub x1, x1, #1',
          10307:'stp q0, q0, [x3], #0x20',10321:'and x14, x1, x14, lsr #6',
          10322:'mov x17, #0x80',10325:'cmp x16, x15',10328:'and x14, x14, x1',
          10332:'str x15, [x26, x14, lsl #3]',10335:'mov x10, #1',
          10338:'add x7, x7, x9',10339:'add x7, x7, x10',
          10343:'str x1, [sp, #0x98]',10346:'str x7, [x27]'})
assert (8<<20)//8 == 1<<20 and (2<<20)*8 == 16<<20
for i,m in [(10159,'cbz'),(10161,'cbnz'),(10165,'b.ne'),(10215,'b.hi'),
            (10236,'cbz'),(10246,'cbz'),(10265,'tbnz'),(10280,'tbnz'),
            (10288,'b.hs'),(10297,'cbnz'),(10301,'b.lo'),(10344,'bl'),(10357,'b.lo')]:
    assert v.op(i).mnemonic==m

# Complete dictionaries still require every ID to pass the bounds check.
v.expect({10389:'cmp x9, #8',10391:'cmp x15, #0x80',10393:'cmp x11, #0x100',
          10398:'ldrb w16, [x12, x4]',10400:'cinc x5, x5, eq',
          10403:'sub x4, x17, x0',10404:'cmp x4, #8',10406:'cmp x15, #8',
          10408:'ldr x16, [x0]',10412:'cmp x4, x11',10414:'ldrb w1, [x12, x4]',
          10415:'strb w9, [x12, x4]',10418:'sub x5, x5, #1',
          10438:'cmp x15, #8',10440:'sub x4, x17, x0',10441:'cmp x4, #8',
          10452:'umaxv b6, v6.8b',10454:'cmp x4, x11'})
assert v.op(10425).operands[1].imm == 9392*4
assert v.body[10443*4:10450*4] == v.body[9304*4:9311*4]
for i in (10413,10455):
    assert v.op(i).mnemonic=='b.hs'
sampler = Image(sys.argv[3],10507,v)
older = Image(sys.argv[4],10054)
assert sampler.diff(v)=={2477,2513,8860,10270}
sampler.targets({2477:10502,2513:10497,8860:10499,10270:10504,10463:10491,
                 10474:73,10497:10459,10498:4435,10499:10459,10501:8861,
                 10502:10459,10503:4638,10504:10459,10506:10271})
assert sampler.body[10459*4:10474*4]==older.body[10009*4:10024*4]
assert sampler.body[10475*4:10497*4]==older.body[10025*4:10047*4]
assert sampler.body[10505*4:10506*4]==v.body[10270*4:10271*4]
print('Verified integer partitions, private and shared replay, two barriers, packed IDs and Snappy transfers')
