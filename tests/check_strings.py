"""Review new byte predicates and Snappy fast path against the packed v14 control."""
from pathlib import Path
import capstone as cs
base,reader=[Path('.build',n).read_bytes() for n in ('control-v14','v32')]
assert reader[:96]==base[:96] and reader[112:120]==base[112:120]
assert len(reader)==120+8784*4==int.from_bytes(reader[96:104],'little')==int.from_bytes(reader[104:112],'little')
assert len(base)==120+4750*4
delta={i for i in range(4750) if base[120+i*4:124+i*4]!=reader[120+i*4:124+i*4]}
assert delta=={1251,1252,1287,1308,1323,1326,4553,93,96,1599,4616,1064,2782,2803,2851,*range(2666,2674),*range(2705,2715),2716,2066,2067,2170,921,48,4417,146,151,381,713,1088,1171,1351,1428,1607,1611,1614,2366,2421,4611,1208,1707,1764,2015,2543,3003,3049,3068,3077,3100,2755,1709,1713,1714,*range(1718,1732),916,1857,1503,2510,2569,2587,106,1060,1492,1775,1779,1802,1825,1949,2058,2059,2073,4679,4680,*range(773,783),900,1283,*range(1312,1327),*range(1656,1664),2827,4548,
              888,889,1193,1194,1013,1049,1069,1130,1170,1214,1215,1459,1537,1560,*range(4383,4389),4421,
              1894,1916,1980,1985,2092,2642,2664,2748,2749,2817,3116,4010,1480,1484,1950,1964,2100,2113,2123,2143,2159,2178,2650,2745,2844,2855,2962,2963},delta
assert reader[120+4774*4:120+4780*4]==b'starts_with\0contains\0\0\0\0'
decoder=cs.Cs(cs.CS_ARCH_ARM64,0)
decoder.detail=True
def op(i):
    return next(decoder.disasm(reader[120+4*i:124+4*i],4*i))
for i,target in [(900,4750),(4751,4756),(4753,4758),(4755,901),(4756,4774),(4758,4777),
                 (4762,4772),(4763,4759),(4767,4772),(4769,914),(4772,934),
                 (1283,1312),(1313,1656),(1315,1664),(1318,1664),(1323,1252),
                 (778,774),(782,1325),(1326,1252),(1660,1656),(1663,1324),
                 (4546,1676),(4548,773),
                 (2827,8405),(5388,4780),(4783,4792),(4785,4804),(4787,6359),(4789,2828),
                 (4794,4818),(4796,4820),(4799,4793),(4800,4820),
                 (4805,4818),(4807,4820),(4810,4806),(4813,4846),(4819,2844),(4821,2844),
                 (4827,4840),(4829,4840),(4831,4835),(4834,4826),(4836,4820),
                 (4838,4835),(4839,4843),(4841,4818),(4842,4820),(4844,4826),
                 (4847,4818),(4849,4820),(4852,4846),(4854,4804)]:
    ins=op(i)
    assert ins.operands[-1].imm==4*target,(i,ins.op_str)
for i,expected in {1312:'cmp x16, #0x10',1314:'cmp x4, #0x10',1316:'sub x4, x6, x0',
    1317:'cmp x4, #0x10',1319:'ldr q0, [x0]',1320:'str q0, [x13]',
    1321:'add x0, x0, x16',1322:'add x13, x13, x16',5246:'ldr x13, [sp, #0x418]',
    4811:'mov x9, x0',4818:'mov x15, #0',4820:'mov x15, #1',4853:'mov x0, x9'}.items():
    assert op(i).mnemonic+' '+op(i).op_str==expected,i
assert op(1313).mnemonic=='b.hi' and all(op(i).mnemonic=='b.lo' for i in (1315,1318))
for start,src in [(774,'x5'),(1656,'x0')]:
    expected=[f'ldr q0, [{src}], #0x10','str q0, [x13], #0x10',
              'sub x16, x16, #0x10','cmp x16, #0x10',None,
              f'add {src}, {src}, x16','add x13, x13, x16']
    for i,s in enumerate(expected,start):
        if s is None: assert op(i).mnemonic=='b.hi'
        else: assert op(i).mnemonic+' '+op(i).op_str==s,i
assert op(4546).mnemonic=='b.lo' and op(4548).mnemonic=='b.hi'
for i,s in {773:'sub x5, x13, x17',781:'ldur q0, [x5, #-0x10]',
            1324:'ldur q0, [x0, #-0x10]',1325:'stur q0, [x13, #-0x10]',
            4544:'cmp x17, #0x10',4545:'ccmp x4, #0x10, #0, hs',
            4547:'cmp x16, #0x10'}.items():
    assert op(i).mnemonic+' '+op(i).op_str==s,i
for i in (4795,4806,4830,4848):
    assert op(i).op_str=='x0, x10' and op(i+1).mnemonic=='b.eq'
    assert op(i+2).mnemonic=='ldrb' and op(i+2).op_str=='w15, [x0], #1'
print('String dispatch, value bounds, match exits and Snappy vector guards verified')
# IN caches are independent. Preserve value span and decoder return address.
for i,expected in {
 6355:'str xzr, [sp, #0x670]',6356:'str xzr, [sp, #0x678]',
 6359:'ldr x9, [sp, #0x460]',6361:'ldr x9, [sp, #0x670]',
 6363:'ldr x9, [sp, #0x678]',6368:'ldrb w9, [x2, x9]',
 6372:'stp x0, x1, [sp, #-0x60]!',6379:'mov x1, #0x10000',
 6381:'mov x3, #0x22',6388:'ldr x9, [sp, #0x4c0]',
 6390:'str x2, [sp, #0x6d0]',6392:'str x2, [sp, #0x6d8]',
 6401:'strb w4, [x2, x9]',6412:'ldp x0, x1, [sp], #0x60',
 6417:'sub x15, x10, x13',6418:'cmp x15, #8',6420:'ldr x14, [x13], #8',
 6424:'ldrb w14, [x13], #1',6435:'and x9, x9, #0xffff'
}.items():
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==expected,(i,ins.op_str)
for i,target in [(6292,6355),(6357,5936),(6360,6363),(6364,6437),(6437,6440),(6438,4824),(6439,6365),(6443,6449),(6448,6372),(6453,4824),(6455,4824),(6367,6415),
    (6370,4820),(6371,4824),(6386,4886),(6389,6392),(6399,6415),(6402,6407),
    (6413,6359),(6419,6423),(6422,6417),(6423,6428),(6427,6424)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('IN cache sizing, predicate separation, bounded reads and exact fallback verified')
for i,expected in {6441:'mov w14, #2',6444:'cmp w15, #0x2c',
    6450:'mov x9, #1',6452:'str x9, [sp, #0x670]',6454:'str x9, [sp, #0x678]'}.items():
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==expected,(i,ins.op_str)
