"""Audit packed vector loops, dictionary sets and the bounded worker stack."""
import sys
from packed_image import Image, cs

old = Image(sys.argv[1],9394)
v = Image(sys.argv[2],9770,old)
timer = Image(sys.argv[3],9815,v)
assert timer.diff(v) == {2477,2513,8860}
timer.targets({2477:9813,2513:9808,8860:9810,9774:9802,9785:73,
               9808:9770,9809:4435,9810:9770,9812:8861,9813:9770,9814:4638})
assert timer.body[9770*4:9785*4]==Image(sys.argv[4],9439).body[9394*4:9409*4]
assert timer.body[9786*4:9808*4]==Image(sys.argv[4],9439).body[9410*4:9432*4]
hooks = {2480:9673,4804:9489,5844:9640,5848:9655,6945:9394,9156:9538}
v.targets(hooks)
assert v.diff(old) == hooks.keys() | {8679,8681} | set(range(8689,8712))
code = list(cs.disasm(v.body[9394*4:],9394*4))
assert len(code)==9770-9394
exits = {73,76,1257,1708,1732,2481,2487,4806,4811,4818,4820,5824,5845,
         5850,5864,6052,8677,9179}
seen = set()
for op in code:
    if op.mnemonic in ('b','bl','cbz','cbnz','tbz','tbnz') or op.mnemonic.startswith('b.'):
        pc = op.operands[-1].imm//4
        if pc<9394:
            seen.add(pc)
        assert pc in exits or 9394<=pc<9770,(op.address//4,pc)
assert seen==exits

# Eight signed values per mask word. Lower halves are unsigned, upper
# halves are signed. The page bound keeps both sums within 64 bits.
assert (1<<24)*((1<<32)-1) < 1<<56
v.targets({9394:9488,9396:9488,9405:9460,9457:9404,9461:9455,
           9486:9488,9487:1732,9488:1708})
v.expect({9395:'cmp x11, #8',9404:'ldr x14, [x13], #8',
          9407:'ldp q0, q1, [x0], #0x20',9408:'ldp q2, q3, [x0], #0x20',
          9410:'uadalp v22.2s, v5.4h',9455:'sub x11, x11, #8',
          9456:'cmp x11, #8',9460:'add x0, x0, #0x40',
          9469:'csel x3, x3, x15, lt',9473:'csel x4, x4, x15, gt',
          9480:'adds x8, x8, x14',9481:'adc x2, x2, xzr',
          9482:'asr x14, x15, #0x20',9483:'adds x8, x8, x15, lsl #32',
          9484:'adc x2, x2, x14',9485:'add x9, x9, x16'})
for i in (9435,9453):
    v.expect({i:'uadalp v20.2d, v14.4s',i+1:'sadalp v21.2d, v15.4s'})

# The last pair search may read one extra byte. Retain scalar suffix
# comparison and advance by one on disagreement to include overlaps.
v.expect({9517:'cmp x9, #0x11',9521:'sub x13, x10, #0x11',
          9524:'ldr q1, [x0]',9525:'ldur q2, [x0, #1]',
          9528:'and v1.16b, v1.16b, v2.16b',9536:'csel x0, x0, x13, lo',
          9509:'add x0, x0, x9, lsr #2',9510:'add x0, x0, #1'})
v.targets({9490:9514,9500:9507,9511:4811,9514:4818,9515:4806,9516:4820,
           9518:9515,9520:9494,9531:9507,9533:9516,9537:9524})

# Mark only referenced IDs. Flags and gathered values are disjoint in
# decoded scratch. A nonempty physical page has at least one marked ID.
assert (8<<20)*(1+8) <= 128<<20
assert 23+32<64 and ((1<<55)-1)*24 < 1<<64
v.expect({749:'cmp x9, #0x18',9545:'cmp x11, #0x800, lsl #12',
          9547:'cmp x11, x24, lsl #2',9554:'stp q0, q0, [x4], #0x20',
          9574:'cmp x16, x11',9576:'strb w9, [x12, x16]',
          9579:'mul x16, x15, x9',9593:'cmp x4, #4',9595:'ldr w4, [x0], #4',
          9606:'cmp x4, x11',9608:'strb w9, [x12, x4]',9616:'cmp x0, x6',
          9618:'add x0, x12, #0x800, lsl #12',9626:'ldrsw x4, [x10, x1, lsl #2]',
          9628:'ldr x4, [x10, x1, lsl #3]',9629:'str x4, [x13], #8',
          9636:'sub x22, x22, x11',9640:'cmp x7, #1, lsl #12',
          9642:'cmp x12, #9',9644:'ldr x16, [x0, #0x38]',
          9656:'ldp x16, x3, [x4]',9662:'ldp x16, x3, [x4, #0x10]',
          9668:'mov x3, #0xffc',9670:'mov x3, #0x1000'})
v.targets({9546:9550,9548:9550,9549:9551,9550:9179,9558:76,9563:9615,
           9567:9615,9575:9615,9582:9615,9594:9600,9607:9615,9615:73,
           9617:9615,9623:9630,9639:5824,9641:9653,9643:9653,9654:5845,
           9659:9672,9660:9670,9661:9670,9665:9672,9666:9670,9667:9670,
           9669:6052,9671:5850,9672:5864})
assert (128<<20)+8*((1<<22)+(1<<25)+4096) < 1<<30

# File-scheduled, single-pass scalar distinct only. No parent scratch,
# permutation, live predicate vector or IN table may cross the fork.
for offset,i in zip((0x640,0x680,0x438,0x278,0x240,0x758,0x7e0,0x790,0x670),range(9674,9692,2)):
    v.expect({i:f'ldr x9, [sp, #{offset:#x}]'})
    v.targets({i+1:9698})
    assert v.op(i+1).mnemonic==('cbz' if i==9674 else 'cbnz')
v.expect({9692:'ldr x9, [sp, #0x270]',9693:'add x10, sp, #0x290',
          9694:'cmp x9, x10',9698:'mov x0, #0x11',
          9701:'mov x1, #0x200000',9702:'mov x2, #0',9703:'mov x3, #0x22',
          9706:'mov x8, #0xde',9709:'add x9, x0, #0x200, lsl #12',
          9710:'add x0, x0, #0x10, lsl #12',9711:'sub x1, x9, x0',
          9712:'mov x2, #3',9713:'mov x8, #0xe2',9716:'sub x1, x9, #0x800',
          9719:'ldp q0, q1, [x10], #0x20',9720:'stp q0, q1, [x11], #0x20',
          9723:'add x10, x1, #0x290',9724:'str x10, [x1, #0x270]',
          9725:'mov x0, #0x111',9729:'mov x8, #0xdc'})
v.targets({9673:9698,9695:9700,9699:2481,9708:9698,9715:9698,9722:9719,
           9731:9698,9732:2487})
assert 0x800%32==0 and 0x290<0x800<0x200000-0x10000

# No speculative 16-byte transfer can extend beyond either guard. Copy
# sources use only already produced bytes, including preceding lane stores.
v.expect({8679:'cmp x4, #0x81',8681:'cmp x5, #0x80',9737:'add x13, x13, x16',
          9738:'ldrb w15, [x0], #1',9739:'ldrh w17, [x0]',
          9740:'ldrb w16, [x3, x15]',9768:'add x13, x13, x16'})
v.targets({8680:8712,8682:8712,8684:8714,8688:1257,8701:1257,8710:9733,
           9745:1257,9755:1257,9769:8677})
for i in (8698,9752):
    v.expect({i:'cmp x17, #0x10',i+1:'ccmp x4, x17, #0, hs',
              i+2:'ccmp x10, #0, #4, lo',i+4:'sub x5, x13, x17',
              i+6:'csel x5, x0, x5, eq',i+7:'add x0, x0, x1'})
    assert v.op(i+3).mnemonic=='b.ne'
for i,j in enumerate([8706,8708,9733,9735,9760,9762,9764,9766]):
    index = f', #{16*(i%4):#x}' if i%4 else ''
    v.expect({j:f'ldr q0, [x5{index}]',j+1:f'str q0, [x13{index}]'})
for tag,length in enumerate(v.body[8714*4:8778*4]):
    if not length:
        continue
    assert length<=64
    size = 1+((tag&3) or length)
    assert size+1+64<=129 and length+64<=128
print('Verified v34 exact vector sums, bounded string search, observed ID sets, private stacks and paired Snappy windows')
