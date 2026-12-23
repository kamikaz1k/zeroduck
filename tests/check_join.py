"""Check v14 reuse, call frames, hash and arithmetic in the packed join."""
from pathlib import Path
import capstone
import sys
from check_layout import validate

base,path=map(Path,sys.argv[1:])
validate(path,compact_join=True)
a,b=base.read_bytes(),path.read_bytes()
assert a[:96]==b[:96] and a[112:120]==b[112:120]
assert len(b)==int.from_bytes(b[96:104],'little')==int.from_bytes(b[104:112],'little')
assert len(b)==120+4880*4
delta={i for i in range((len(a)-120)//4) if a[120+i*4:124+i*4]!=b[120+i*4:124+i*4]}
assert delta=={0,51,52,53,*range(119,128),*range(469,480),493,494,*range(773,784),
               *range(865,872),1894,*range(2806,2813),*range(1193,1199),*range(1312,1329),
               *range(1965,1968),*range(1974,1980),1995,2010,2051,4699,2011,2100,2968,2977,2980,2981,2982,2985,2996,2997},delta
cs=capstone.Cs(capstone.CS_ARCH_ARM64,0)
cs.detail=True
def op(i):
    return next(cs.disasm(b[120+i*4:124+i*4],i*4))
for i,target in [(0,4750),(1894,773),(774,956),(779,956),(783,493),(494,469),
                 (479,865),(866,470),(870,956),(871,2806),(2808,781),(2812,956),
                 (2011,4855),(2100,4789),(4774,73),(4788,888),(4801,888),
                 (2968,2972),(2977,4789),(2981,2978),(2982,1480),(2985,2516),
                 (4816,4829),(4820,2025),(4823,2012),(4863,4817),(4831,4774),(4834,4774),(4854,2980),(4861,4875),(4874,2016),
                 (120,123),(122,2004),(124,2004),(127,1978),(1194,2061),(1196,51),(53,2090),(1198,1936),
                 (1313,1323),(1317,1323),(1323,4802),(1328,4793),(1966,2028),(1967,125),
                 (1974,1312),(1976,4683),(1977,1197),(1979,2031),(1995,119),(2010,1965),
                 (2051,1975),(4792,1324),(4803,1622),(4856,4872),(4868,4860)]:
    ins=op(i)
    assert ins.mnemonic in ('b','cbz','cbnz','b.hs','b.eq','b.lo','b.hi','b.ne') and ins.operands[-1].imm==target*4,i
for i,expected in {
    469:'mov x4, #1',493:'add x1, sp, #0x280',773:'ldr x8, [sp, #0x408]',
    775:'mov x2, #0x1100000',776:'add x8, x8, x2',777:'ldr x7, [x8]',
    778:'cmp x7, #4, lsl #12',780:'mov x6, #1',781:'ldr x15, [x8, #8]!',
    782:'ldr x15, [x15]',865:'cmp x1, x19',867:'and x4, x4, #1',
    868:'add x6, x6, x4',869:'cmp x6, #4, lsl #12',
    2806:'sub x7, x7, #1',2807:'cmp x7, #1',2809:'ldr x8, [sp, #0x408]',
    2810:'mov x2, #0x1100000',2811:'str x6, [x8, x2]',
    4781:'sub sp, sp, #0x50',4790:'ldr x23, [sp, #0x408]',
    51:'add x0, x0, x24, lsl #3',52:'mov x11, #0',
    121:'add x1, x30, x1, lsl #4',123:'add x1, x30, x1, lsl #6',125:'add x1, x1, #0x10',
    1195:'add x13, x13, x11',1197:'add x9, x9, #4',1978:'and x3, x3, #0x3fffff',
    1312:'ldr x1, [sp, #0x408]',1314:'mov x2, #0x1100000',1315:'ldr x1, [x1, x2]',
    1316:'cmp x1, #4, lsl #12',1318:'mov x0, x10',1319:'mov x1, #0x1000000',
    1320:'mov x2, #0x17',1321:'mov x8, #0xe9',1322:'svc #0',
    1324:'ldr x2, [sp, #0x380]',1325:'mov x1, #0x1100000',1326:'str x2, [x22, x1]',
    4802:'ldr x0, [sp, #0x240]',1327:'add sp, sp, #0x470',4795:'stp x9, x22, [sp]',
    4798:'stp xzr, xzr, [x1, #-0x10]!',4805:'mov x19, #0x1100000',
    2972:'mov x1, #0x8000',2980:'ldr x10, [sp, #0x3a8]',
    2996:'str xzr, [sp, #0x78]',2997:'str x19, [sp, #0x268]',
    4815:'ldr x4, [x21, #0x38]',4817:'sub x1, x2, x17',
    4818:'add x1, x30, x1, lsl #2',4819:'ldr x2, [x1, #8]',
    4821:'str x3, [x1, #0x38]',4860:'ldp x1, x3, [x2]',
    4830:'umulh x5, x0, x4',4833:'adds x7, x7, x0',4841:'adc x10, x10, x5',
    4855:'ldr x17, [sp, #0x408]',4858:'sub x2, x1, x30',
    4859:'add x2, x17, x2, lsr #2',4864:'add x2, x2, #0x10',4866:'and x3, x3, #0x3fffff',
    4875:'str wzr, [x13], #4'}.items():
    ins=op(i)
    assert f'{ins.mnemonic} {ins.op_str}'==expected,(i,ins.op_str)
# Share the non-NULL comparison semantics, including left-to-right AND/OR.
for i,j in zip(range(470,479),[1917,1918,1919,1920,1924,1925,1926,1927,1928]):
    assert op(i).bytes==op(j).bytes
assert op(767).operands[-1].imm==784*4 and op(784).mnemonic=='nop'
print('Join v14 reuse, frame separation, hash bounds and count guards verified')
