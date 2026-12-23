"""Check the packed table reader's extra frame, descriptor bounds and scan transitions."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64
code=Path('.build/v32').read_bytes()[120:]
control=Path('.build/control-v24').read_bytes()[120:]
assert len(control)==6664*4
changes={i for i in range(6664) if control[4*i:4*i+4]!=code[4*i:4*i+4]}
assert changes=={1251,1252,1287,1308,1323,1326,4553,93,96,1599,4616,
    5603,5646,5647,5656,5657,5669,6623,1064,2782,2803,2827,2851,4978,5016,5032,5071,5088,5096,5106,5113,5127,5137,5144,5150,5159,
    5167,5184,5240,5248,5260,5263,5264,5521,5541,5578,5597,6245,
    *range(2666,2674),*range(2705,2715),2716,4421,5662,6501,6511,6553,6573,6619,2066,2067,2170,5491,5592,5602,5946,5970,5994,6020,6305,6645,6660,5409,5410,5411,5412,*range(5430,5437),5443,5450,921,48,4417,5949,6598,6609,6622,146,151,381,713,1013,1088,1171,1351,1428,1607,1611,1614,2366,2421,4611,1194,1208,1459,1707,1764,2015,2543,3003,3049,3068,3077,3100,4896,4916,4924,5195,6025,888,916,1214,1503,1709,1713,1714,*range(1718,1732),1857,2510,2569,2587,2755,
    4385,4856,4857,4869,4908,4941,5060,5306,5337,5360,5534,5803,6198,6203,
    6207,6208,6209,6300,6306,*range(6316,6322),6327,6329,6330,*range(6332,6342),6457
},changes
cs=Cs(CS_ARCH_ARM64,0)
cs.detail=True
def op(i):
    return next(cs.disasm(code[i*4:i*4+4],4*i))
def check(i,expected):
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==expected,(i,ins.mnemonic,ins.op_str)
check(888,'sub sp, sp, #0x800')
check(4856,'ldr x22, [sp, #0x800]')
check(4857,'add x21, sp, #0x810')
for i,expected in {
    4927:'add x13, sp, #0x480',5111:'add x13, sp, #0x4c0',
    4962:'add x13, sp, #0x480',8344:'add x13, sp, #0x4c0',
    1859:'add x15, sp, #0x380',1860:'cmp x19, x15',
    1864:'stp x13, x15, [x19], #0x10',
    5062:'add x9, sp, #0x280',5063:'add x10, sp, #0x500',
    5064:'ldp x11, x12, [x9]',5065:'stp x11, x12, [x10]',
    5066:'add x9, x9, #0x10',5067:'add x10, x10, #0x10',5068:'cmp x9, x19',
    4970:'str xzr, [sp, #0x460]',8221:'str xzr, [sp, #0x460]',
    4986:'add x13, x3, x2, lsl #2',4991:'ldrb w4, [x5], #1',
    5173:'ldrb w1, [x13]',5176:'and x3, x1, x4',5177:'orr x4, x1, x4',
    5178:'csel x4, x3, x4, eq',5179:'strb w4, [x13], #1',
    8291:'add x1, sp, #0x510',5263:'ldp x16, x10, [x1, #-0x10]'
}.items():check(i,expected)
assert 0x480+64==0x4c0 and 0x4c0+64==0x500 and 0x500+16*16==0x600
for i,kind,target in [
    (889,'b',6456),(1013,'b',7463),(1049,'b',4896),(1069,'b',4908),
    (1130,'b',4916),(1170,'b',4924),(1215,'b',4950),(1459,'b',6902),
    (1537,'b',5000),(1861,'b.hs',934),(1894,'b',5056),(1916,'b',5164),
    (1980,'b',5824),(5541,'cbz',8359),(1985,'b',5172),(2092,'b',4988),(2642,'b',4940),
    (2664,'b',5184),(2817,'b',5236),(3116,'b',5004),(4010,'b',5008),
    (4780,'b',5244),(4928,'bl',1200),(5112,'bl',1200),
    (4958,'b.eq',1241),(4963,'b',1222),(4977,'cbz',4993),(4998,'b',1936),
    (5069,'b.lo',5064),(5125,'b.eq',4970),(5126,'cbnz',5144),
    (5130,'b.eq',5134),(5133,'b.eq',4952),(5138,'b',1222),
    (5155,'b',5260),(5186,'b.eq',2715),(5262,'b.ne',5266),(5266,'b',1936)]:
    ins=op(i)
    assert ins.mnemonic==kind and ins.operands[-1].imm==target*4,(i,ins.mnemonic,ins.op_str)
print('Column descriptors, comparison records, scan transitions and mask operations verified')
# Shared arena. Every reservation is at least 64 bytes, including
# padding records and abandoned concurrent publications.
mb=1<<20
capacity=(1024-132)*mb//64
assert capacity < (132-4)*mb//8
assert capacity*8 < (1152-1024)*mb == (1280-1152)*mb
for i,expected in {
    1950:'mov x13, #0x1000000',
    5340:'mov x1, #0x50400000',5342:'mov x3, #0x21',5349:'mov x1, #0x8400000',
    5392:'cmp x9, #0x100, lsl #12',6156:'and x13, x13, #0x3fffff',
    5405:'add x14, x14, #0x400, lsl #12',5406:'add x13, x14, x13, lsl #3',
    5407:'ldar x15, [x13]',6172:'and x13, x13, #0x7ffffff',
    5448:'ldaxr x2, [x13]',5450:'stlxr w5, x14, [x13]',
    5466:'add x1, x1, #0x400, lsl #12',5321:'add x3, x2, #8',5327:'add x3, x2, #8',
    5547:'sub x15, x15, #8',5548:'ldxr x2, [x15]',5550:'stxr w3, x2, [x15]',
    5582:'mov x19, #0x40000000',5585:'mov x21, #0x8000000',5588:'mov x23, #0x50000000',
    5594:'mov x2, #0x8400000',8458:'add x3, x3, #0x1b',
    5612:'cmp x25, #0x40',5638:'cmp x25, #0x40',
    5647:'add x2, x2, #0x1b',5653:'cmp x5, #0x40',5655:'ldxr x15, [x14]',
    5657:'add x2, x2, #0x1b',5659:'add x2, x2, #0x10, lsl #12',
    5660:'mov x5, #0x40000000',5661:'cmp x2, x5',5663:'stxr w5, x2, [x14]',
    5669:'sub x5, x5, #0x14',5671:'str w5, [x2, #0x10]',
    5680:'cmp x5, #8',5694:'cmp x2, #8',5706:'cmp x2, #8'
}.items():check(i,expected)
for i,target in [(5197,5336),(4934,5356),(5386,5392),(5393,4886),(5408,5429),
                 (5414,5452),(5428,5407),(5429,5644),(5449,5407),
                 (5451,5448),(5452,5578),(5297,1241),(5301,1241),(5305,1503),
                 (2963,1949),(5502,1753),(5503,2460),(5365,5504),(2844,5520),
                 (5527,5536),(5533,6072),(6074,1241),(5543,5554),(5551,5548),(5553,5545),
                 (5597,8323),(5613,5607),(5639,5308),(5651,5655),(5654,5668),
                 (5662,8008),(5664,5655),(5681,5396),(5695,5442),(5707,5413)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Shared key space, allocation, publication, word tails and frequency ordering verified')

# The final 64 MiB of worker scratch covers at most 16M logical rows.
assert 0x22000000+0x3000000+(1<<24)*4==0x29000000
assert 8192*16<=64*mb
assert (1024-132)*mb//64 < 1<<24
assert (1024-260)*mb//32 < 1<<25
assert 128*mb+((1<<22)+(1<<25)+4096)*8<=1024*mb
for i,s in {
 106:'mov x1, #0x29000000',1971:'mov x10, #0x22000000',
 2058:'mov x3, #0x3000000',2059:'add x3, x30, x3',
 4679:'mov x3, #0x3000000',4680:'add x3, x30, x3',
 4984:'mov x3, #0x3000000',4985:'add x3, x30, x3',
 5720:'mov x5, #0x25000000',5722:'add x5, x4, #0x20, lsl #12',
 5730:'ubfx x14, x15, #6, #0xd',5731:'add x1, x4, x14, lsl #4',
 5752:'stxr w3, x2, [x15]',5769:'mov x1, #0x40000000',
 5780:'mov x1, #0x8400000',5815:'stxr w3, x5, [x15]',
 5831:'mov x1, #0x8000000',5847:'and x14, x14, #0x3fffff',
 5848:'mov x3, #0x1000',6055:'and x14, x14, #0x1ffffff',
 5861:'stxr w16, x15, [x4]',6050:'cmp x3, #0xffc',
 6157:'add x5, x13, #4',6167:'sub x13, x13, #0x20',
 6181:'add x12, x4, #4',6187:'sub x4, x4, #4',
 6056:'add x14, x14, #0x400, lsl #12',
 6180:'and x4, x4, #0x3fffff',
 5951:'mov x1, #0x40000000',5960:'mov x1, #0x10400000',
 6192:'and x4, x4, #0x1ffffff',5984:'ldar x10, [x5]',
 6002:'add x12, x10, #8, lsl #12',6003:'mov x5, #0x40000000',
 6011:'add x12, x10, #0x20',6018:'stlxr w12, x10, [x5]',
 6085:'mov x3, #0x3000000',6086:'add x2, x2, x3',
 6089:'add x2, x2, x3, lsl #2',6112:'str w4, [x2], #4',
 6129:'stxr w10, x5, [x4]'
}.items():check(i,s)
for i,target in [(1949,5944),(2073,5968),(5276,5760),(5200,6644),(5403,6548),
 (5426,6164),(5506,6064),(5542,6080),(5544,5716),(6160,5404),(6173,5427),
 (5981,6180),(5718,5545),(5735,5742),(5753,5750),(5776,4886),(5799,4886),
 (5816,5813),(5825,5540),(5830,5808),(5857,6050),(6051,5849),(6057,5849),(5858,4886),(5860,5851),
 (5862,5859),(5873,6528),(5946,7786),(7787,1950),(5958,4886),(5970,7808),(7809,5888),(5996,6184),(6183,5982),(6193,5982),
 (6005,4886),(6017,5982),(6019,6016),(6109,6105),(6114,6093),(6130,6127)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Private combining, reference bounds, scalar sets and grouped distinct publication verified')

# Exact two's complement rescale and the separate signed print paths.
for i,s in {
  6196:'cmp x9, #0xa',6211:'cmp x10, #0xd',6224:'ldur w12, [x0, #6]',
  6227:'ldur w12, [x0, #9]',6228:'tst w12, #0xffffff00',
  6237:'mov w13, #0x12',6238:'mov w14, #0x24',6242:'cmp w10, w12',
  6256:'ldr x13, [sp, #0x660]',6268:'ldr x13, [sp, #0x660]',
  6290:'str xzr, [sp, #0x660]',6291:'str xzr, [sp, #0x668]',
  7873:'str x10, [sp, #0x660]',6315:'str x19, [sp, #0x668]',
  6323:'smulh x13, x11, x12',6324:'mul x11, x11, x12',
  6325:'cmp x13, x11, asr #63',6330:'str x11, [sp, #0x90]',
  6320:'ldr x11, [sp, #0x280]'
}.items():check(i,s)
for i,target in [(1060,6196),(1492,6268),(1775,6260),(1779,6260),(1802,6256),
 (1825,6281),(5760,6194),(6194,6290),(6197,6249),(6212,6253),(6245,8155),
 (6249,2201),(6255,4727),(6258,1803),(6269,1520),(6280,1520),(6286,1810),
 (6287,1810),(6292,6355),(6319,6332),(6326,6255),(6328,6323),(6331,6246)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Decimal metadata, checked scaling and integer and fixed-point formatting verified')

check(1473,"cmp x16, #2")
check(8015,"cmp x9, #0x18")
check(8017,"cmp x9, #0x16")
check(8019,"cmp x9, #0x1e")
check(4383,'cmp x9, #0xc')
check(6709,'ldr x10, [sp, #0xb0]')
check(4386,'cmp x19, x10')
for i,target in [(4421,8015),(8016,1476),(8018,1476),(8020,1476),(8021,4383),(4384,4397),(4387,4397),(4388,1476)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('INT32 DATE conversion and measure exclusion verified')

# The duplicate fast paths are local to each decoded page.
for i,s in {
 1193:'fmov d0, xzr',5864:'ldur x15, [x0, #-8]',5865:'subs x12, x12, #1',
 5876:'ldr x16, [x0], #8',5877:'cmp x15, x16',5880:'ldr x16, [sp, #0x90]',
 5888:'fmov x10, d0',5889:'cmp x10, x2',5891:'fmov x10, d1',5892:'cmp x10, x16',
 5894:'fmov d0, x2',5895:'fmov d1, x16',
 6456:'str xzr, [sp, #0x680]',6468:'sub x12, x12, #0x31',6469:'str x12, [sp, #0x688]',
 6470:'str xzr, [sp, #0x690]',6472:'mov x1, #0x1000',6474:'mov x3, #0x21',
 6480:'str x0, [sp, #0x680]',6484:'str x2, [x1]',6490:'mov x8, #0xdc',
 6494:'add x1, sp, #0x698',6497:'mov x8, #0x104',6500:'ldr w1, [sp, #0x698]',
 6505:'adds x5, x5, x2',6509:'str x1, [sp, #0x690]',6530:'str x7, [x1]',
 6539:'lsr x4, x4, #0x1d',6543:'tst x4, x14',7948:'lsr x2, x2, #0x1d',
 6557:'tst x2, x5',6560:'ldr x5, [sp, #0x3c8]',6562:'eor x4, x15, x15, lsr #32',
 6563:'mul x4, x4, x2'
}.items():check(i,s)
for i,target in [(1194,7300),(7301,2061),(5766,6460),(5843,6536),(5866,5876),(5878,5865),(5881,5838),
 (5890,5894),(5893,2088),(5896,6117),(6457,6664),(6674,6820),(6824,7214),(7215,7568),(7569,7784),(7785,4856),(6465,5763),(6467,5763),(6479,6527),
 (6492,6581),(6493,6527),(6499,6527),(6501,8001),(6504,6527),(6506,6527),(6512,6482),
 (6518,1520),(6524,6527),(6526,1512),(6527,4886),(6529,5468),(6532,1512),(6537,6545),
 (6538,6562),(6544,5864),(6545,5868),(6546,5844),(6549,6156),(6558,6560),(6559,6156),
 (6561,5528),(6564,6539)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Page-local distinct reuse, hash partitions, child status and final publication verified')

# Every 32-bit tag hit still checks the entire immutable tuple.
for i,s in {
 5904:'cmp w10, w16',5906:'add x10, x1, x10, lsr #32',5907:'ldr x12, [x10]',
 5910:'str x16, [x10, #0x10]',5911:'sub x10, x10, x1',5912:'lsl x10, x10, #0x20',
 5913:'bfxil x10, x16, #0, #0x20',5987:'cmp x12, x14',5990:'cmp x12, x15',5993:'cmp x12, x16'
}.items():check(i,s)
for i,target in [(5986,5904),(5905,5995),(5908,5987),(6015,5910),(5914,6016)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
assert 0 < 260*mb < 1024*mb < 1<<32
print('Tagged pair offsets and full equality fallback verified')

# The parent retains at most 8 x 64 full keys and their inline ranking records.
assert 8*64*((1<<20)+64) < (1024-132)*mb
for i,s in {
 6576:'ldr x1, [sp, #0x630]',6578:'ldr x1, [sp, #0x448]',6585:'str x2, [x1, #8]',
 6587:'mov x1, #0x50400000',6595:'str x0, [sp, #0x630]',6596:'mov x1, #0x8400000',
 6606:'str x2, [sp, #0x278]',6618:'ldr x1, [x8, #8]',7606:'ldr w4, [x3, #0x10]',
 8463:'add x4, x4, #0x1b',6624:'and x4, x4, #0xfffffffffffffff8',
 6627:'mov x6, #0x40000000',6630:'add x6, x5, #0x10',6631:'str x6, [x5], #8',
 6634:'ldr x6, [x3], #8',6635:'str x6, [x5], #8',6641:'str x25, [x8]',
 6650:'cmp x9, #0x40',6656:'ldr x2, [x2]',6657:'str xzr, [sp, #0x680]',
 6661:'ldr x10, [sp, #0xa8]',6662:'cmp x9, x10'
}.items():check(i,s)
for i,target in [(4909,5092),(4912,6659),(4914,4886),(4915,5092),(5279,6568),
 (5641,6616),(5874,6611),(6513,6600),(6573,7942),(6575,5284),(6577,6527),(6579,6527),
 (6580,6468),(6582,5821),(6594,6527),(6598,7593),(7594,5280),(6601,6604),(6603,6514),(6605,6655),
 (6609,7598),(7600,5580),(6612,6527),(6614,5875),(6617,2163),(6620,6640),(6629,6527),(6637,6634),
 (6639,6621),(6643,1512),(6645,7799),(7801,5792),(6647,5792),(6649,6527),(6651,6527),(6653,6527),
 (6654,5792),(6658,6606),(6660,7804),(7806,5092),(6663,4914)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Frequency partition binding, bounded copies, K restoration and global ranking verified')

# The second measure now has its own descriptor and worker result fields.
assert code[6682*4:6684*4]==b'--also\0\0'
assert 0x698+8==0x6a0 and 0x6e8+8<=0x700
assert 128+8<=0x100 and 0x128+8<=4096
# Worst case backwards CSV formatting, including signs, decimal points and separators.
assert 21+2*(2*42+2*21+2*22+6) <= 0x400-0x270
for i,s in {
 6664:'str xzr, [sp, #0x6a0]',6671:'str x10, [sp, #0x6e8]',
 6673:'str x10, [sp, #0x6e0]',6723:'str x10, [sp, #0x6a8]',
 6738:'add x13, sp, #0x700',6740:'ldr x14, [sp, #0x6c8]',
 6768:'eor x14, x14, #1',6775:'str x11, [x10, #0x108]',
 6783:'str x11, [x10, #0x128]',6789:'add x19, x19, #0x100',
 6802:'sub x19, x19, #0x100',6817:'mov x0, x7'
}.items():check(i,s)
for i,slot,other in [(6743,0x38,0x6d0),(6747,0x250,0x6d8),(6751,0x258,0x6e0),
                     (6755,0x260,0x6e8),(6759,0x660,0x6a8),(6763,0xb0,0x740)]:
    check(i,f'ldr x14, [sp, #{slot:#x}]')
    check(i+1,f'ldr x15, [sp, #{other:#x}]')
    check(i+2,f'str x14, [sp, #{other:#x}]')
    check(i+3,f'str x15, [sp, #{slot:#x}]')
for i,target in [(4869,6676),(6676,6682),(6679,4874),(6680,7216),(5337,6684),(6687,5338),
 (5803,6688),(6690,5201),(6691,7262),(6694,4886),(6696,4886),(6698,4886),
 (5360,6700),(6700,4886),(2755,6704),(4385,6704),(6708,4886),(6198,6712),(6716,6204),(6300,6720),
 (4941,6726),(6729,4942),(5534,6730),(6733,5535),(1214,6734),(6735,1241),(6736,6740),
 (6737,1241),(6739,1222),(2587,6772),(2510,6786),(6790,2523),(2569,6792),(6794,1480),
 (6803,2523),(5306,6804),(6807,6740),(1503,6810),(6814,6740),(6816,2941),(6818,1504)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('Two scalar measures, alternate chunk, frame, worker slots and formatting verified')

# Width bytes are consumed only during schema binding. Every integer comparison
# must leave its width at zero, even when it is the sixteenth term.
assert 0x6b8+16==0x6c8 and 0x6f0+16==0x700
for i,s in {
 6318:'add x17, sp, #0x6f0',6332:'ldrb w12, [x17]',6333:'strb wzr, [x17], #1',
 6334:'subs x9, x10, x12',6338:'str x11, [x14], #0x10',6829:'cmp w11, #0x2e',
 6837:'cmp x17, #0x12',6841:'cmp x15, #0x100',6844:'add x14, x14, x15, lsr #4',
 6845:'strb w17, [x14]',6850:'str x9, [sp, #0x6b8]',6851:'str x10, [sp, #0x6c0]',
 6873:'add x14, sp, #0x500',6874:'ldr x15, [sp, #0x470]',6875:'add x17, sp, #0x6b8'
}.items():check(i,s)
for i,target in [(916,6826),(1857,6829),(6831,934),(6834,939),(6838,934),(6842,934),
 (5060,6848),(4908,6856),(6863,4886),(6203,6866),(6869,6204),(6207,6210),
 (6306,6870),(6876,6332),(6335,6255),(6337,6322),(6340,6332)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('Fractional literal bounds, both predicate scales and signed overflow guards verified')

# The value cursor on optional pages advances by the number of valid rows.
for i,s in {
 1708:'ldrb w15, [x13], #1',1714:'ldur x16, [x0, #-8]',1722:'add x9, x9, #1',
 6880:'cmp x11, #8',6882:'ldur x14, [x13, #-1]',6884:'add x13, x13, #7',
 6885:'sub x11, x11, #7',6887:'ldr x14, [x17], #8',6891:'and x14, x14, #0xff',
 6892:'add x0, x0, x14, lsl #3',6894:'add x0, x0, #0x40'
}.items():check(i,s)
for i,target in [(1709,6880),(1713,1726),(1727,1708),(1728,1732),(6881,6896),
                 (6883,6896),(6886,6894),(6893,1726),(6895,1726),(6896,6900),
                 (6899,1726),(6901,1726)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('Page-bounded mask skips and optional physical cursor advances verified')

# DOUBLE values share the INT64 payload width only after role validation.
# Bound decimal expansion including the longest subnormal significand.
assert len(str((2**53-1)*5**1074)) <= 768 < 0x340
assert 0x700+64==0x740 and 0x740+8==0x748 and 0x748+7*8==0x780
# Each table has its own NULL slot, index and compact worker records.
mib=1<<20
assert 16*mib+64 <= 24*mib and 2*24*mib==48*mib
assert (131072+1)*64 < 12*mib and 2*mib+2*12*mib<=32*mib
for i,s in {
 6917:'str x12, [sp, #0x6a8]',6929:'str x12, [sp, #0x660]',
 6936:'cmp x12, #0xa',6938:'csel x12, x5, x12, eq',
 6976:'fadd d5, d0, d4',6982:'fadd d1, d1, d7',6986:'fcsel d1, d1, d7, vc',
 7001:'fminnm d2, d2, d4',7002:'fmax d3, d3, d4',7005:'stp d0, d1, [x2, #0x18]',
 7075:'fadd d0, d0, d1',7078:'fdiv d0, d0, d1',
 7119:'sub sp, sp, #0x340',7185:'add sp, sp, #0x340',
 3003:'mov x1, #0x3000000',7214:'str xzr, [sp, #0x740]',
 7257:'add x13, sp, #0x700',7293:'mov x2, #0x1800000',7302:'mov x5, #0x1800000',7303:'add x30, x30, x5',
 7317:'mov x5, #0x1800000',7319:'mov x6, #0xc00000',7329:'mov x5, #0xc00000',
 7331:'mov x6, #0x1800000',7344:'mov x15, #0x1800000',7346:'mov x15, #0xc00000',
 7350:'mov x15, #0xc00000',7363:'mov x14, #0x1800000'
}.items():check(i,s)
for i,target in [(6906,4886),(6909,4886),(6924,4886),(6926,4886),(6928,4886),
 (7003,6976),(7054,6976),(7056,6976),(7080,7100),(7105,7200),(7110,7196),
 (7243,4886),(7251,4886),(7258,1200),(7266,4886),(7268,4886),(7269,6693),(7270,4886),(7271,6693),(7275,7283),(7285,4886),(7316,3101),(7328,3050)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('DOUBLE compensation, formatting stack, paired group offsets and null slots verified')

# CRC over the stored payload, including the tail. The permutation lookup
# owns n+1 buckets, n+1 records and n+1 remapped ordinals.
assert 8+32+8==3*16
for i,s in {
 7382:'str xzr, [sp, #0x748]',7397:'str x2, [sp, #0x748]',7427:'cmp x4, x5',
 7431:'cmp x4, #8',7434:'crc32x w15, w15, x2',7439:'crc32b w15, w15, w2',
 7444:'cmp x14, x15',7465:'str x0, [sp, #0x750]',7471:'str x6, [sp, #0x778]',
 7476:'add x1, x9, #1',7477:'add x1, x1, x1, lsl #1',7478:'lsl x1, x1, #4',
 7487:'str x10, [sp, #0x758]',7489:'add x15, x10, x11, lsl #3',
 7490:'add x19, x15, x11, lsl #5',7538:'str xzr, [x1, #0x18]',
 7539:'str x3, [x19, x11, lsl #3]',7556:'str xzr, [sp, #0x760]',
 7559:'str x19, [sp, #0x768]',7562:'ldr x19, [x9, x19, lsl #3]',7564:'ldr x19, [sp, #0x768]'
}.items():check(i,s)
for i,target in [(7407,7426),(7413,7426),(7419,7426),(7424,73),(7428,73),(7432,7437),
 (7437,7442),(7445,73),(7461,73),(7485,73),(7522,73),(7527,7536),(7532,7536),
 (1088,7558),(1171,7564),(7563,1089),(7566,1172)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('Checksum bounds, schema permutation allocation, equality and ordinal restoration verified')

for i,s in {7568:'str xzr, [sp, #0x708]',7574:'cmp w5, #0x3a',7589:'str x11, [sp, #0x700]',
            7590:'str x1, [sp, #0x708]',7599:'str x5, [sp, #0x648]',
            7604:'add x4, x4, #1',7605:'str x4, [x3, #8]'}.items():check(i,s)
for i,target in [(5949,7570),(7572,5950),(7575,5950),(7581,6527),(7583,6527),(7585,6527),
                 (7587,6527),(7592,6468),(7597,5950),(6622,7601),(7602,7606),(7607,6623)]:
    assert op(i).operands[-1].imm==4*target,(i,op(i).op_str)
print('Grouped distinct partition guards, child allocation and zero-cardinality groups verified')

# Both numeric loops must advance through exactly the same mask and
# validity bytes. Only their continuation branches differ.
check(6956,'ldur d4, [x0, #-8]')
for i,goal in [(6951,7608),(6952,6958),(6955,6963),(6957,6959)]:
    assert op(i).operands[-1].imm==goal*4
for i in range(22):
    if i in (13,15,19,21):
        assert op(7608+i).mnemonic=='b' and op(7608+i).operands[0].imm==6963*4
    else:
        assert op(7608+i).bytes==op(6880+i).bytes
print('DOUBLE mask skips, compact NULL guard and physical advances verified')

# FLOAT uses one extra register spill in the scan frame. The compact
# physical value count bounds both the conversion and the sortable keys.
assert 0x780 + 8 == 0x788 and 0x788 + 8 == 0x790
assert 32*mb + 8*(1<<24) == 160*mb
for i,s in {
 7630:'cmp x16, #8',7634:'cmp x12, #8',7635:'mov x5, #2',7637:'str x12, [x13, #0x28]',
 7639:'lsr x5, x4, #1',7640:'str x5, [sp, #0x780]',7643:'ldr x5, [sp, #0x780]',
 7647:'mov x15, x24',7649:'ldr s0, [x14]',7650:'fcvt d0, s0',7651:'str d0, [x14], #8',
 7662:'add x14, x0, x24, lsl #3',7663:'str x14, [sp, #0x60]',7665:'mov x15, #0x2000000',
 7667:'mov x15, x24',7671:'fcmp d0, #0.0',7672:'csel x9, xzr, x9, eq',
 7673:'mov x2, #0x7fffffffffffffff',7674:'csel x9, x2, x9, vs',
 7676:'eor x9, x9, x2, lsr #1',7677:'str x9, [x14], #8',7693:'str x19, [sp, #0x628]',
 7696:'add x17, sp, #0x6f0',7707:'add x17, sp, #0x6b8',7717:'strb wzr, [x17], #1',
 7730:'fdiv d0, d0, d1',7733:'fcvt s0, d0',7734:'fcvt d0, s0',7737:'eor x11, x11, x13, lsr #1',
 7763:'mov x13, #0x7ff0000000000000',7767:'mov x13, #0x7fffffffffffffff',
 7769:'mov x17, #0x13',7779:'mov x2, #0x20000000000000',
 7903:'add x13, x13, x11',7909:'ldr d4, [x0], #8',7910:'fcmp d4, d16',
 7911:'cset x10, mi',7912:'cinc x10, x10, ls',7919:'subs x24, x24, #1',
 7926:'cmp x11, x24',7934:'strb w14, [x13], #1'
}.items():check(i,s)
for i,target in [(48,7643),(4417,7639),(6939,7634),(7274,7630),(7631,7283),(7648,49),
 (7653,7649),(7654,7658),(7657,49),(7658,49),(7659,7876),(7661,7664),(7679,7669),
 (7287,7682),(7686,4886),(7688,4886),(7692,4886),(7697,7716),(7704,4886),(7708,7716),
 (921,7744),(7749,934),(7752,934),(7755,934),(7759,934),(7762,934),(7772,6839),(7774,7738),
 (7781,4886),(7877,7940),(7879,7940),(7883,7940),(7886,7940),(7890,7940),
 (7896,7926),(7898,7926),(7902,7926),(7908,7921),(7914,7919),(7918,6976),
 (7920,7909),(7925,3150),(7927,7940),(7937,7928),(7938,525),(7940,49),(7941,7660)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('FLOAT promotion, signed order, coefficient bounds and fused comparison guards verified')

# Composite counts are in the final eight bytes of a 32-byte pair. The
# output path may not load the larger, ordinary group format at +32.
assert (1024-260)*mb//32==25034752
for i,s in {
 7784:'str xzr, [sp, #0x788]',7794:'str x11, [sp, #0x788]',
 7810:'mov x15, #0',7818:'mov x15, #1',7823:'ldr x14, [x14]',
 7830:'add x10, x1, x10, lsr #32',7831:'add x10, x10, #0x18',7832:'ldxr x5, [x10]',
 7834:'stxr w12, x5, [x10]',7843:'mov x3, #0x10400000',7845:'cmp x2, x1',
 7847:'ldr x3, [x2, #0x18]',7851:'str x5, [x2, #0x18]',7852:'str x3, [x2, #8]',
 7854:'add x2, x2, #0x20',7867:'ldr x0, [x21, #0x18]',7869:'ldr x0, [x21, #0x10]'
}.items():check(i,s)
for i,target in [(7789,4886),(7791,4886),(7793,4886),(7796,4886),(7798,5950),(7802,6646),
 (2066,7812),(7813,2088),(7814,2088),(7824,5975),(5994,7825),(6020,7828),(7829,6124),
 (7835,7832),(5592,7837),(7839,5593),(7846,5640),(7849,7854),(7853,5616),(7855,7845),
 (5602,8329),(7857,7854),(2170,7860),(7861,1480),(5491,7863),(7868,2196),(7870,2179),
 (6305,7871),(7872,4886),(7874,6306)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Composite pair counts, NULL distinction, record scan and ranked output verified')

# A byte slot contains a nonzero high-word arena offset and a low-word
# length. A length match still takes the full equality comparison path.
assert 0 < 132*mb < 1024*mb < (1<<32)
for i,s in {
 5409:'cmp w15, w9',5411:'ldr x14, [sp, #0x630]',5430:'add x15, x14, x15, lsr #32',
 5432:'ldr x14, [sp, #0x630]',5433:'sub x14, x15, x14',5434:'lsl x14, x14, #0x20',
 5435:'bfxil x14, x9, #0, #0x20',5450:'stlxr w5, x14, [x13]'
}.items():check(i,s)
for i,target in [(5410,5422),(5412,5430),(5431,5704),(5443,5432),(5436,5448)]:
    assert op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Byte length tags, full equality checks and release publication verified')

# *a counts hash buckets in the unused parent slot array while children
# use their own arenas. The reference format points one word past a count.
assert 4*mb + 8*(1<<22) == 36*mb < 132*mb
assert 32+8 <= 4096
for i,s in {
 7942:'cmp w12, #0x61',7945:'ldr x14, [sp, #0x688]',7946:'cmp x14, #0x30',
 7950:'lsr x2, x2, #0x2a',7951:'ldr x14, [x5, #8]',7952:'add x14, x14, #0x400, lsl #12',
 7953:'add x15, x14, x2, lsl #3',7954:'ldr x14, [sp, #0x690]',7956:'add x15, x15, #8',
 7958:'ldr x2, [x15]',7959:'ldr x14, [x5, #0x10]',7960:'cmp x2, x14',
 7963:'ldr x2, [sp, #0x688]',7964:'cmp x2, #0x30',7966:'ldr x2, [sp, #0x690]',
 7968:'add x2, x1, #0x400, lsl #12',7969:'mov x3, #0x2000000',7970:'mov x4, #0',
 7971:'ldr x6, [x2], #8',7972:'add x4, x4, x6',7973:'subs x3, x3, #8',
 7975:'lsr x4, x4, #0x10',7976:'str x4, [x8, #0x10]',7978:'ldr x3, [x8, #0x10]',
 7980:'cmp x4, x3',7982:'str x25, [x8, #0x18]',7985:'ldr x2, [x1]',
 7987:'cmp x2, #0x30',7989:'cmp x1, #1',7991:'ldr x2, [sp, #0x680]',
 7992:'ldr x2, [x2, #0x18]',7995:'cmp x1, x2',7997:'mov x2, #7',
 7998:'str x2, [sp, #0x688]',7999:'str xzr, [sp, #0x690]',
 8002:'cmp x2, #0x30',8005:'ldr x2, [x2, #0x20]',8013:'str x2, [x5, #0x20]'
}.items():check(i,s)
for i,branch,target in [
 (6511,'b',7987),(6553,'b',7945),(6619,'b',7963),(7943,'b.ne',5284),(7944,'b',6574),
 (7947,'b.eq',7950),(7949,'b',6554),(7955,'cbnz',7958),(7957,'b',5578),
 (7961,'b.ls',6560),(7962,'b',6156),(7965,'b.ne',7985),(7967,'cbnz',7978),
 (7974,'b.ne',7971),(7977,'b',6641),(7979,'cbz',7985),(7981,'b.hs',7985),
 (7983,'b',6641),(7986,'b',6620),(7988,'b.ne',7995),(7990,'b.eq',6482),
 (7993,'cbnz',7997),(7994,'b',6513),(7996,'b',6512),(8000,'b',6482),
 (8003,'b.ne',6527),(8006,'cbnz',7997),(8007,'b',6527),(8009,'cbz',4886),
 (8012,'b.ne',4886),(8014,'b',4886)]:
    assert op(i).mnemonic==branch and op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Adaptive bucket bounds, Kth-count certificate and partition retries verified')

# Possible comparison outcomes at signed min/max. Never exclude a group
# solely because its extrema do not describe NULLs. Cross-column OR must
# bypass per-field rejection. Keep x10/x11 live for the chunk bounds.
for i,s in {
 2667:'ldr x9, [sp, #0x458]',2668:'cmp x19, x9',2703:'cmp x16, x15',
 2705:'ldr x9, [sp, #0xa8]',2708:'add x1, sp, #0x280',2709:'ldr x12, [sp, #0x270]',
 8388:'add x1, sp, #0x500',2713:'ldr x12, [sp, #0x470]',2717:'str x19, [sp, #0x3c0]',
 8022:'sub x9, x12, x1',8023:'sub x9, x9, #1',8024:'cmp x9, #0xff',
 8026:'mov x4, #1',8027:'ldp x2, x3, [x1], #0x10',8028:'cmp x15, x2',
 8029:'cset x14, gt',8030:'cmp x16, x2',8031:'cset x9, lt',
 8032:'ccmp x15, x2, #8, le',8033:'cset x5, ge',8034:'orr x14, x14, x9, lsl #2',
 8035:'orr x14, x14, x5, lsl #1',8036:'orr x14, x14, #8',8037:'tst x14, x3',
 8038:'cset x9, ne',8039:'orr x14, x4, x9',8040:'and x4, x4, x9',
 8041:'tst x3, #0x10',8042:'csel x4, x14, x4, ne',8043:'cmp x1, x12'
}.items():check(i,s)
for i,branch,target in [(5186,'b.eq',2715),(2666,'b.eq',2674),(2669,'b.ne',8372),
 (2670,'b',2674),(2704,'b.gt',2718),(2707,'b.ne',2712),(2710,'b',8022),(2714,'b',8022),
 (8025,'b.hi',2718),(8044,'b.lo',8027),(8045,'cbz',2717),(8046,'b',2718)]:
    assert op(i).mnemonic==branch and op(i).operands[-1].imm==target*4,(i,op(i).op_str)
print('Compound min/max pruning, secondary ranges, OR bypass and NULL possibility verified')
