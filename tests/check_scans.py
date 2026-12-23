"""Verify the PLAIN, observed-ID, weighted-count and range-advice changes."""
import sys
from packed_image import Image, cs

commands = Image(sys.argv[1],9812)
v = Image(sys.argv[2],10009,commands)
timer = Image(sys.argv[3],10054,v)
old = Image(sys.argv[4],9815)
assert timer.diff(v)=={2477,2513,8860}
timer.targets({2477:10052,2513:10047,8860:10049,10013:10041,10024:73,
               10047:10009,10048:4435,10049:10009,10051:8861,10052:10009,10053:4638})
assert timer.body[10009*4:10024*4]==old.body[9770*4:9785*4]
assert timer.body[10025*4:10047*4]==old.body[9786*4:9808*4]
assert v.diff(commands) == {17,33,1224,2778,4819,4821,9161,9538,9539,9540,9576,9608,9618}
assert len(list(cs.disasm(v.body[9812*4:],9812*4))) == 197
v.targets({2778:9812,4819:9874,4821:9874,9812:9841,9814:9841,9815:9841,
           **{i:9841 for i in range(9817,9830,2)},9833:9864,9835:9844,9837:9841,
           9840:9844,9842:2779,9845:9841,9851:9863,9855:9863,9861:9849,
           9862:9881,9863:73,9867:9863,9871:9863,9873:9489,9874:2844,9879:9865,
           9882:9863,9887:525})
v.expect({9813:'cmp x11, x24',9816:'ldr x5, [sp, #0x600]',
          9824:'ldr x5, [sp, #0x460]',9826:'ldr x5, [sp, #0x640]',
          9844:'ldrb w14, [x5]',9864:'mov x1, #0',
          9876:'cinc x7, x7, eq',9877:'mov x0, x10',9881:'cmp x0, x6'})
for pc in (9849,9865):
    v.expect({pc:'sub x9, x6, x0',pc+1:'cmp x9, #4',pc+3:'ldr w9, [x0], #4',
              pc+4:'sub x10, x6, x0',pc+5:'cmp x9, x10'})
    assert v.op(pc+2).mnemonic=='b.lo' and v.op(pc+6).mnemonic=='b.hi'
assert v.op(9874).op_str.startswith('x1,') and v.op(9874).mnemonic=='cbnz'

# X19 zero marks the original observed-ID path. A helper that is already
# using X19 cannot enter this loop. Flag and histogram modes share the same
# range and trailing-payload checks, before each indexed access.
v.targets({9005:9032,9156:9538,9161:9888,9540:9545,9546:9550,9575:9615,
           9576:9918,9607:9615,9608:9925,9617:9615,9618:9932,
           **{i:9179 for i in (9889,9890,9893,9895,9897,9899,9901,9903,9907,9909,9911)},
           9905:9914,9917:9553,9918:9923,9922:9577,9924:9577,9925:9930,
           9929:9609,9931:9609,9932:9935,9934:9937,9936:9619,9938:9956,9941:9949,
           9942:9956,9947:9944,9954:9956,9958:9937,9965:525})
v.expect({9538:'ldr x4, [sp, #0x780]',9539:'cmp x4, #0xc',
          9545:'cmp x11, #0x800, lsl #12',9554:'stp q0, q0, [x4], #0x20',
          9574:'cmp x16, x11',9606:'cmp x4, x11',9616:'cmp x0, x6',
          9888:'cmp x4, #0xc',9891:'lsr x4, x24, #1',9892:'cmp x11, x4',
          9894:'ldr x4, [sp, #0x600]',9904:'ldr x4, [sp, #0x608]',
          9912:'mov x19, #2',9914:'mov x19, #1',9916:'add x5, x12, x11, lsl #2',
          9919:'ldr w4, [x12, x16, lsl #2]',9920:'add w4, w4, w15',
          9921:'str w4, [x12, x16, lsl #2]',9923:'strb w9, [x12, x16]',
          9926:'ldr w3, [x12, x4, lsl #2]',9927:'add w3, w3, #1',
          9928:'str w3, [x12, x4, lsl #2]',9930:'strb w9, [x12, x4]',
          9935:'add x0, x12, #0x800, lsl #12',9937:'ldr w4, [x12, x1, lsl #2]',
          9939:'ldr x15, [x10, x1, lsl #3]',9940:'cmp x19, #2',
          9944:'ldxr x2, [x15]',9945:'add x2, x2, x4',9946:'stxr w3, x2, [x15]',
          9955:'add x7, x7, x4',9957:'cmp x1, x11',9959:'mov x19, #0'})
for pc in (9918,9925,9932):
    assert v.op(pc).mnemonic=='cbz' and v.op(pc).op_str.startswith('x19,')
assert v.op(9893).mnemonic=='b.hi' and v.op(9947).mnemonic=='cbnz'
assert ((1<<24)//2)*4 == 32<<20 and (1<<24)<(1<<32)

# Best-effort hints must use file offsets, restore the argument registers
# and leave both the mapped base and parser bounds unchanged.
v.targets({17:9966,33:9974,1224:9983,9973:18,9982:34,9985:1225,9994:10005,
           9999:10001,10004:9997,10008:1225})
v.expect({9966:'mov x5, x0',9967:'mov x1, x19',9968:'mov x2, #1',
          9969:'mov x8, #0xe9',9971:'mov x0, x5',9972:'mov w3, #0x4150',
          9975:'ldr x0, [sp, #0x208]',9976:'sub x1, x6, x5',9977:'sub x2, x19, x1',
          9978:'mov x3, #3',9979:'mov x8, #0xdf',9981:'add x0, x5, #4',
          9983:'ldr x20, [x13, #0x10]',9984:'cmp x0, x18',
          9986:'stp x0, x1, [sp, #-0x40]!',9989:'ldr x15, [sp, #0x40]',
          9990:'sub x1, x0, x15',9991:'sub x15, x18, x15',9992:'sub x2, x15, x1',
          9995:'mov x3, #3',9996:'mov x8, #0xdf',9997:'ldr x0, [sp, #0x248]',
          9998:'cmp x2, #0x400, lsl #12',10000:'mov x2, #0x400000',
          10002:'add x1, x1, x2',10003:'subs x2, x15, x1',
          10007:'ldp x0, x1, [sp], #0x40'})
for pc in (9970,9980,10001):
    assert v.op(pc).mnemonic=='svc'
print('Verified byte scan bounds, observed IDs, weighted counters and file-range hints')
