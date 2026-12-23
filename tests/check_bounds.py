"""Audit the V1 byte count shortcut and the original decoder exits."""
import re
import sys
from packed_image import Image, cs


prior = Image(sys.argv[1],10574)
v = Image(sys.argv[2],10817,prior)
assert v.diff(prior)=={1041,1355,1363,2344,8473,8476}
# The only apparent uses in the prior image are bytes of text constants.
def vectors(image):
    for pc in range(len(image.body)//4):
        op = next(cs.disasm(image.body[pc*4:pc*4+4],pc*4),None)
        if op and re.search(r'\b[qdsvhb](2[789]|3[01])\b',op.op_str):
            yield pc


assert set(vectors(v))=={552,569,882,10574,10607,10613,10627,10629,10631,10640,10642,
                         10683,10776,10789,10796,10805,10807}
# Top-level field IDs, complete per-leaf type order list and physical annotation.
v.targets({8473:10574,8476:10631,10579:73,10581:8538,10583:8476,10587:10610,10589:10610,
           10591:8553,10593:10608,10597:10608,10598:10608,10602:10608,10604:10608,
           10606:10600,10610:8519,10611:10578,1041:10612,10620:10627,10628:1043,
           10633:8477,**{i:1043 for i in (10615,10618,10622,10624,10626)}})
v.expect({10574:'fmov d31, xzr',10584:'add x13, x13, x12, lsr #4',10586:'cmp x13, #7',
          10588:'cmp x12, #9',10592:'cmp x12, #0xc',10594:'add x4, x13, x13, lsl #1',
          10596:'cmp x4, x5',10600:'ldrh w5, [x0], #2',10601:'cmp w5, #0x1c',
          10603:'ldrb w5, [x0], #1',10607:'fmov d31, x13',10612:'str x19, [sp, #0xa8]',
          10613:'fmov d27, xzr',10614:'cmp x16, #0xc',10621:'cmp w5, #0x25',
          10627:'fmov d27, x16',10631:'fmov d31, xzr'})
# Checksum, sizes and type checks precede the bounded reread. The tail
# pointer is saved before both generic skippers and expires on this page.
v.targets({2344:10629,10630:2201,2345:2201,2346:1351,1351:7402,7407:7426,7409:1352,
           1354:1243,1355:1243,1359:1243,1363:10634,10669:10775,10679:8784,
           **{p:10679 for p in (10634,10636,10639,10641,10645,10647,10649,10659,
                                 10661,10663,10666)},
           **{p:10680 for p in (10671,10673,10675,10678,10778)}})
v.expect({10629:'fmov d30, x0',1360:'add x6, x0, x10',1361:'str x6, [sp, #0xd0]',
          10635:'cmp x1, #2',10637:'ldr x4, [sp, #0xc0]',10638:'cmp x4, #0xc',
          10640:'fmov x4, d27',10642:'fmov x4, d31',10643:'ldr x5, [sp, #0xa0]',
          10644:'cmp x4, x5',10646:'ldr x4, [sp, #0x40]',10648:'ldr x4, [sp, #0x600]',
          10650:'ldr x4, [sp, #0x78]',10651:'ldr x5, [sp, #0x438]',10653:'ldr x5, [sp, #0x440]',
          10655:'ldr x5, [sp, #0x460]',10657:'ldr x5, [sp, #0x640]',10660:'ldr x17, [sp, #0x3c8]',
          10662:'cmp x22, x11',10664:'mov x4, #0x8000000',10665:'cmp x9, x4',
          10667:'ldr x13, [sp, #0x418]',10676:'mov w4, #0x656e'})
# No load outside [tail,payload). Lengths are bounded by the remaining span.
v.targets({10693:10780,10781:76,10694:76,10704:76,10713:10720,10727:10735,10733:10726,
           10737:10754,10741:10754,10746:10796,10750:10772,10753:8784,10758:10807,
           **{p:10751 for p in (10685,10688,10692,10697,10703,10707,10715,10719,10723,
                                10729,10734,10744,10783,10786,10788,10791,10794,10804)}})
v.expect({10680:'stp x0, x1, [sp, #-0x10]!',10681:'mov x16, x6',10682:'mov x6, x0',
          10683:'fmov x0, d30',10684:'cmp x0, x6',10687:'cmp x4, #0xa',10689:'ldrh w4, [x0], #2',
          10690:'mov w5, #0x361c',10784:'lsr x4, x1, #1',10785:'subs x4, x11, x4',
          10787:'cmp x9, x4, lsl #2',10789:'fmov d28, x4',10790:'cmp x0, x6',10793:'cmp w4, #0x28',
          10695:'sub x4, x6, x0',10696:'cmp x1, x4',10702:'cmp w4, #0x18',10705:'sub x4, x6, x0',
          10706:'cmp x1, x4',10710:'sub x4, x6, x10',10712:'cmp x4, #3',10714:'cmp x4, #5',
          10717:'mov w4, #0x1111',10720:'ldrh w5, [x0]',10721:'ldrb w4, [x0, #2]',
          10726:'cmp x0, x10',10728:'cmp x2, x14',10742:'orr x1, x1, x15',10743:'cmp x1, #5',
          10745:'ldr x4, [sp, #0xa8]',10747:'add x7, x7, x10',10748:'mov x6, x16',
          10749:'ldp x0, x1, [sp], #0x10',10751:'mov x6, x16',10752:'ldp x0, x1, [sp], #0x10',
          10755:'cmp x0, x2',10776:'fmov d29, x4',10777:'cmp w4, #0x73',10796:'fmov x2, d29',
          10800:'ands x4, x4, x1',10803:'cmp x4, x1',10805:'fmov x10, d28',10807:'fmov x4, d29'})
# The fast exit validates the Snappy prefix and rejoins the original page increment.
v.targets({10774:10811,10811:76,10813:8824,10815:8824,10816:8818,8821:1376,8824:73})
v.expect({10772:'ldr x14, [sp, #0x30]',10773:'add x14, x14, x11',10812:'cmp x0, x6',
          10814:'cmp x1, x9',8818:'sub x22, x22, x11',8819:'str x14, [sp, #0x30]'})
for branch, pcs in {'tbnz':(1354,1355,10783),'b.hs':(10685,10697,10707,10791,10813),
                    'b.lo':(10663,10688,10786,10788),'b.hi':(10666,10734),
                    'b.eq':(10744,10778),'b.ne':(10645,10719,10804,10815)}.items():
    for pc in pcs:
        assert v.op(pc).mnemonic==branch
print('Verified V1 byte bounds, order, null counts, operator gates, fallback and page advance')
