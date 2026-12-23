"""Check the packed producer rendezvous, rank split, wide IDs and mask bounds."""
import sys

from packed_image import Image, cs


old = Image(sys.argv[1], 11515)
v = Image(sys.argv[2], 11824, old)
entry = {2071:11813,2494:11539,2495:11537,2513:11572,4450:11765,5593:11636,
         5602:8329,5603:11707,5665:11624,7859:8455,9695:11515,9698:11533,
         10250:11630,10878:11601,11070:11758}
assert v.diff(old) == set(entry) | {5399}
assert len(list(cs.disasm(v.body[11515*4:],11515*4))) == 309
v.targets(entry)

# The coordinator alone may publish a pointer. Any fallback to SIGCHLD
# must close the gate before cloning, including failure of a later clone.
# Bit zero separates the undecided state from a page-aligned address.
v.targets({
    2487:2513,2488:2495,2492:2478,2503:2511,2508:2497,2509:2511,2510:10249,
    9708:9698,9715:9698,9731:9698,9732:10972,10924:9698,10972:2487,
    10983:10987,11003:2497,11515:9700,11517:9700,11519:9700,11521:11620,
    11523:9700,11525:9700,11528:9700,11532:9700,11536:2481,11538:11569,
    11542:2496,11546:11548,11554:11569,11557:11560,11561:2496,11563:11560,
    11566:11610,11568:2496,11571:2496,11575:11599,11577:11594,11579:11588,
    11587:11574,11590:11574,11592:11588,11593:11599,11596:11615,11597:11599,
    11600:4435,11604:11608,11607:8866,11609:8849,11611:11613,11613:2496,
    11614:11567,11616:11618,11619:11597,11622:9700,11623:11522})
v.expect({
    2493:'mov x26, #0',2496:'mov x27, x20',8888:'add x10, x19, #0x180',
    8889:'str x10, [x9, #0x208]',10970:'mov x0, #0x111',
    10974:'str x1, [x9, #0x298]',11516:'ldr x9, [sp, #0x438]',
    11518:'ldr x9, [sp, #0x680]',11520:'ldr x9, [sp, #0x7c0]',
    11522:'ldr x9, [sp, #0x3c8]',11524:'ldr x9, [sp, #0x608]',
    11526:'ldr x10, [sp, #0x630]',11527:'cmp x10, x9',11530:'mov x10, #1',
    11531:'stlr x10, [x9]',11534:'stlr xzr, [x9]',11535:'mov x0, #0x11',
    11537:'mov x26, #1',11540:'ldar x10, [x9]',11541:'cmp x10, #1',
    11543:'mov x0, #0',11544:'mov x1, #0x50400000',
    11545:'ldr x10, [sp, #0x640]',11547:'mov x1, #0x40000000',
    11548:'mov x2, #3',11549:'mov x3, #0x22',11550:'mov x4, #-1',
    11551:'mov x5, #0',11552:'mov x8, #0xde',11553:'svc #0',
    11555:'mov x1, #0x8400000',11556:'str x1, [x0]',
    11558:'str x0, [x0, #8]',11559:'str x0, [x0, #0x10]',
    11560:'ldaxr x11, [x9]',11562:'stlxr w12, x0, [x9]',
    11564:'str x0, [sp, #0x630]',11565:'str x0, [sp, #0x608]',
    11567:'str x0, [sp, #0x640]',11570:'stlr xzr, [x9]',11573:'mov x12, #0x40',
    11574:'ldar x11, [x9]',11576:'cmp x11, #1',11578:'subs x12, x12, #1',
    11580:'mov x0, #0x4e20',11581:'stp xzr, x0, [sp, #-0x10]!',
    11582:'mov x0, sp',11583:'mov x1, #0',11584:'mov x8, #0x65',11585:'svc #0',
    11586:'add sp, sp, #0x10',11588:'ldaxr x11, [x9]',11589:'cmp x11, #1',
    11591:'stlxr w10, xzr, [x9]',11594:'str x11, [sp, #0x630]',
    11595:'str x11, [sp, #0x608]',11598:'str x11, [sp, #0x640]',
    11599:'mov x0, #0',11601:'ldr x4, [sp, #0x3c8]',
    11602:'ldr x4, [x4, #0x208]',11603:'ldr x4, [x4, #0x120]',
    11605:'ldr x8, [sp, #0x10]',11606:'ldp x0, x1, [sp], #0x20',
    11608:'mov x0, #0x11',11610:'ldr x11, [sp, #0x7c0]',
    11612:'str x0, [sp, #0x7c0]',11615:'ldr x9, [sp, #0x7c0]',
    11617:'str x11, [sp, #0x7c0]',11618:'ldr x9, [sp, #0x640]',
    11620:'ldr x10, [sp, #0x630]',11621:'cmp x9, x10'})
v.expect({pc:'add x9, x19, #0x2a0' for pc in (11529,11533,11539,11569,11572)})
assert 0x298+8 == 0x180+0x120 == 0x2a0 < 0x2a0+8 <= 768
assert 0x3a8+32 == 0x3c8
assert v.op(11542).mnemonic == 'b.ne'
for pc in (11515,11517,11519,11521,11523,11525,11546,11557,11561,11575,
           11597,11604,11611,11613,11616):
    assert v.op(pc).mnemonic == ('cbnz' if pc in (11515,11517,11519,11521,11557) else 'cbz')

# The parent reads initialized directory entries only after producer wait.
# The end cursor cannot exceed 1 GiB and refills claim more than 64 KiB.
mib = 1 << 20
start, stop, unit = 132*mib, 1024*mib, 1<<16
directory = 128*1024
assert start//unit == 2112 and stop//unit == 16384
assert 40+8 <= directory < directory + 4*(stop//unit) <= 4*mib
assert 64*8 <= 1024 < 1024+8 <= 4096
assert 8+64*8 < 4096 and 9*4096 <= 128*mib
assert 196*mib == start+64*mib
v.targets({
    5662:8008,5664:5655,11629:5666,11631:11635,11633:11635,11635:11051,
    11638:11644,11640:11644,11643:11646,11645:5594,11659:11666,11661:11666,
    11663:11667,11665:11660,11675:11716,11676:11681,11680:11656,11682:11694,
    11689:11703,11693:11683,11698:11644,11702:11704,11703:73,11707:11712,
    11711:11261,11713:11704,11715:8323,11721:11754,11724:11746,11727:11730,
    11729:11731,11731:11740,11736:11740,11739:11731,11742:11746,11753:11720})
v.expect({
    5582:'mov x19, #0x40000000',5583:'add x19, x0, x19',5655:'ldxr x15, [x14]',
    5659:'add x2, x2, #0x10, lsl #12',5660:'mov x5, #0x40000000',
    5661:'cmp x2, x5',5663:'stxr w5, x2, [x14]',
    11624:'lsr x5, x15, #0x10',11625:'add x5, x14, x5, lsl #2',
    11626:'add x5, x5, #0x20, lsl #12',11627:'str w15, [x5]',
    11628:'str x2, [sp, #0x610]',11630:'ldr x2, [sp, #0x630]',
    11632:'ldr x5, [sp, #0x680]',11634:'str x20, [x2, #0x28]',
    11636:'ldr x5, [x0, #0x28]',11637:'cmp x5, #8',11639:'cmp x25, #0x40',
    11641:'mov x5, #0xc400000',11642:'cmp x1, x5',11644:'add x1, x0, x1',
    11646:'mov x9, x0',11647:'add x10, x0, #0x20, lsl #12',11648:'mov x11, x1',
    11649:'mov x12, #0x840',11650:'mov x15, #0x8400000',11651:'sub x13, x11, x15',
    11652:'lsr x13, x13, #0x13',11653:'mov x14, #0',11654:'mov x17, x19',
    11655:'str x4, [x19, #0x400]',11656:'add x12, x12, x13',11657:'mov x2, x12',
    11658:'cmp x14, #7',11660:'cmp x2, #4, lsl #12',11662:'ldr w16, [x10, x2, lsl #2]',
    11664:'add x2, x2, #1',11666:'mov x16, x11',
    11667:'add x17, x17, #1, lsl #12',11668:'mov x0, #0x111',
    11669:'add x1, x17, #1, lsl #12',11673:'mov x8, #0xdc',11674:'svc #0',
    11677:'add x14, x14, #1',11678:'mov x15, x16',11679:'cmp x14, #8',
    11681:'mov x15, x14',11683:'mov x0, #-1',11684:'add x1, sp, #0x3a0',
    11687:'mov x8, #0x104',11688:'svc #0',11690:'ldr w2, [sp, #0x3a0]',
    11691:'orr x14, x14, x2, lsl #8',11692:'subs x15, x15, #1',
    11694:'mov x0, x9',11695:'mov x1, x11',11696:'ldr x4, [x19, #0x400]',
    11697:'cmp x14, #8',11699:'mov x1, #0',11700:'mov x9, x19',11701:'mov x10, #8',
    11704:'add x9, x9, #1, lsl #12',11705:'ldr x11, [x9]',11706:'add x12, x9, #8',
    11708:'ldr x2, [x12], #8',11709:'sub x11, x11, #1',11710:'ldr x3, [x2, #8]',
    11712:'subs x10, x10, #1',11714:'mov x1, #1',11716:'add x2, x9, x15',
    11717:'add x1, x9, x16',11718:'add x19, x17, #8',11719:'mov x20, #0',
    11720:'cmp x2, x1',11722:'ldr x3, [x2, #8]',11746:'ldr w3, [x2, #0x10]',
    11754:'str x20, [x17]',11755:'mov x0, #0',11756:'mov x8, #0x5d',11757:'svc #0'})
# Reuse the serial stable insertion and stride calculation exactly.
for a,b,count in [(11725,5616,17),(11743,5634,3),(11747,8455,4),(11751,5604,2)]:
    assert v.body[a*4:(a+count)*4] == old.body[b*4:(b+count)*4]
for pc in range(11716,11758):
    op = v.op(pc)
    assert 'sp' not in op.op_str and op.mnemonic not in ('bl','blr')
    if op.mnemonic.startswith('st'):
        assert pc in (11737,11740,11754)

# Short tails depend on the multiplier loaded by the common hash prologue.
# Only composite keys multiply the byte record address before rotating.
v.targets({5395:5676,5397:5402,5401:5396,5678:10119,11759:11105,11764:5976})
v.expect({5398:'ldrb w5, [x14], #1',5399:'mul x13, x13, x2',
          5400:'eor x13, x13, x5',5402:'eor x13, x13, x13, lsr #8',
          5677:'mov x2, #0x79b1',10119:'movk x2, #0x9e37, lsl #16',
          11758:'ldr x4, [sp, #0x788]',11760:'mov x10, #0x79b1',
          11761:'movk x10, #0x9e37, lsl #16',11762:'mul x4, x14, x10',
          11763:'eor x4, x16, x4, ror #23'})

# The packed span is validated before counting logical IDs. Four unaligned
# words cover exactly eight logical IDs, with no load beyond the last byte.
v.targets({750:628,788:628,4197:4449,11767:4240,11773:11785,11782:11785,
           11783:11766,11784:814,11795:4242,11797:11803,11802:11807,
           11813:2088,11815:2088,11818:2088,11823:11814})
v.expect({749:'cmp x9, #0x18',785:'mul x16, x15, x9',786:'sub x4, x6, x0',
          787:'cmp x16, x4',789:'add x17, x0, x16',790:'lsl x15, x15, #3',
          793:'mov x15, x13',4449:'cmp x9, #0x10',11765:'ldr x23, [sp, #0xc0]',
          11766:'cmp x15, #8',11768:'ldr x16, [x0]',11769:'add x5, x0, x9, lsr #2',
          11770:'ldr x5, [x5]',11771:'ubfiz x4, x9, #1, #2',
          11772:'lsr x5, x5, x4',11774:'add x16, x0, x9, lsr #1',
          11775:'ldr x16, [x16]',11776:'ubfiz x4, x9, #2, #1',
          11777:'lsr x16, x16, x4',11778:'add x0, x0, x9',
          11779:'ldur x5, [x0, #-8]',11780:'neg x4, x9, lsl #1',
          11781:'lsr x5, x5, x4',11785:'and x1, x16, x14',11786:'lsr x16, x16, x9',
          11787:'and x2, x16, x14',11788:'and x3, x5, x14',11789:'lsr x5, x5, x9',
          11790:'and x4, x5, x14',11791:'cmp x1, x11',11792:'ccmp x2, x11, #2, lo',
          11793:'ccmp x3, x11, #2, lo',11794:'ccmp x4, x11, #2, lo',
          11796:'cmp x23, #2',11807:'stp x1, x2, [x12]',
          11808:'stp x3, x4, [x12, #0x10]',11809:'add x12, x12, #0x20',
          11810:'sub x13, x13, #4',11811:'sub x15, x15, #4'})
assert v.op(11812).mnemonic=='ret'
for lane in range(1,5):
    v.expect({11797+lane:f'ldr x{lane}, [x10, x{lane}, lsl #3]',
              11802+lane:f'ldrsw x{lane}, [x10, x{lane}, lsl #2]'})
for width in range(17,25):
    starts = [(0,0),(width>>2,2*(width&3)),(width>>1,4*(width&1)),
              (width-8,(-2*width)&63)]
    for pair,(offset,shift) in enumerate(starts):
        assert 0<=offset<=width-8 and shift+2*width<=64
        assert 8*offset+shift == 2*pair*width
# The general measure loop checks the same four references as the v45
# DISTINCT loop after a rejected row on a page with no missing measures.
for j in (0,2,3,5,6,7,8,9):
    assert v.op(11814+j).bytes==old.op(11430+j).bytes
for pc, op in [(4450,'b.hi'),(11767,'b.lo'),(11795,'b.hs'),(11797,'b.eq'),
               (11813,'cbnz'),(11815,'b.lo'),(11818,'cbnz')]:
    assert v.op(pc).mnemonic==op
print('Verified worker publication, rank directory, read-only local top K, byte hashes and wide ID bounds')
