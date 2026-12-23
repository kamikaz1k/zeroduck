"""Check the packed counted-byte records, including both sides of the merge."""
import sys
from itertools import product

from packed_image import Image

base = Image(sys.argv[1],12155)
v, alloc, parent, rank, must, partial, failed = (Image(p,12245,base) for p in sys.argv[2:])
assert v.diff(base) == {5641,5646,6457,6458,8455,8458,11636,11747,11750}
v.targets({889:6456,6458:6664,5429:5644,5646:12155,11636:12203,
           12163:12237,12240:12164,12211:12241,12244:12212,
           6658:6606,6609:7598,7600:5580,6135:5580,5593:11636,
           12215:11637,11675:11716,7859:8455,8458:12216,12218:5604,
           11750:12219,12221:11751,5641:12222,12222:11270,12226:6616,
           12229:12235,12236:12225,6617:2163})
# The result pointer is cleared in the final partition pass. Only the mask
# identifies all partitioned records at that point, including adaptive ones.
v.expect({6456:'str xzr, [sp, #0x680]',6457:'str xzr, [sp, #0x688]',
          6468:'sub x12, x12, #0x31',6469:'str x12, [sp, #0x688]',
          6657:'str xzr, [sp, #0x680]',7997:'mov x2, #7',
          7998:'str x2, [sp, #0x688]',6606:'str x2, [sp, #0x278]',
          5580:'ldr x25, [sp, #0x278]',12155:'ldr x2, [sp, #0x278]',
          12203:'mov x24, #0',12213:'mov x24, #8',12214:'ldr x5, [x0, #0x28]'})
# Interpret both selectors from the actual image. A zero count-mode field is
# a named measure, whose independent grouping path keeps its original layout.
def select(pc,k,stack):
    regs={'x25':k,'x24':None}
    for _ in range(24):
        if pc in (12165,8445,12214):
            return regs['x24'] if pc==12214 else (8 if pc==12165 else 0)
        op=v.op(pc)
        code=op.mnemonic
        operands=op.operands
        pc+=1
        if code in ('b','b.hs','cbz','cbnz'):
            if code=='b' or (code=='b.hs' and hs) or (
                    code in ('cbz','cbnz') and bool(regs[op.reg_name(operands[0].reg)])==(code=='cbnz')):
                pc=operands[-1].imm//4
            continue
        dst=op.reg_name(operands[0].reg)
        assert dst in ('x2','x5','x24')
        if code=='mov':
            regs[dst]=operands[1].imm
        elif code=='sub':
            regs[dst]=(regs[op.reg_name(operands[1].reg)]-operands[2].imm) % (1<<64)
        elif code=='cmp':
            hs=regs[dst]>=operands[1].imm
        else:
            assert code=='ldr' and op.reg_name(operands[1].mem.base)=='sp'
            regs[dst]=stack[operands[1].mem.disp]
    raise AssertionError('selection did not terminate')
for k,mask,count,pairs,exact in product((0,1,2,10,63,64,65,131072,1<<24),(0,1,3,7,48),(0,8),(0,8),(0,8)):
    args={0x278:k,0x688:mask,0x600:count,0x648:pairs,0x640:exact}
    wanted=8 if 1<=k<=64 and count and not (mask or pairs or exact) else 0
    assert wanted==select(12155,k,args)==select(12203,k,args)
# A ranker uses the inherited register even after changing SP. Exercise
# all observed branch successors up to the non-small-K walk and output.
pending=[11637]
seen=set()
while pending:
    pc=pending.pop()
    # Composite ranking can loop back through the entire selector.
    if pc in seen or pc in (5308,11824,73,11270,6616,12222,11636): continue
    seen.add(pc)
    op=v.op(pc)
    assert not ({'x24','w24'} & {op.reg_name(r) for r in op.regs_access()[1]}),pc
    assert op.mnemonic not in ('br','blr','ret','bl')
    if pc==11757: continue
    if op.mnemonic!='b': pending.append(pc+1)
    if op.mnemonic in ('b','cbz','cbnz','tbz','tbnz') or op.mnemonic.startswith('b.'):
        pending.append(op.operands[-1].imm//4)
assert {11644,11716,11747,8455,12216,12219,5641}<=seen
# Both allocation paths advance exactly as the parent and child walks.
for a,b,n in [(12165,12178,6),(8455,11747,3),(12216,12219,2),(5604,11751,2)]:
    assert v.body[4*a:4*(a+n)]==v.body[4*b:4*(b+n)]
v.expect({12165:'mov x2, #0x14',12166:'cmp x9, x2',12167:'csel x2, x9, x2, hs',
          12168:'add x2, x15, x2',12169:'add x2, x2, #0x13',12170:'and x2, x2, #0xfffffffffffffff8',
          12171:'ldr x5, [sp, #0x610]',12172:'cmp x5, x2',12174:'sub x5, x5, x2',
          12175:'cmp x5, #0x40',12177:'ldxr x15, [x14]',12184:'add x2, x2, #0x18, lsl #12',
          12185:'mov x5, #0x40000000',12186:'cmp x2, x5',12188:'stxr w5, x2, [x14]',
          12197:'str x2, [sp, #0x638]',12198:'sub x5, x5, #0xc',12199:'add x2, x14, x2',
          12200:'str w5, [x2, #0x10]',12201:'add x15, x14, x15',5576:'add x15, x15, #0x10',
          8455:'add x5, x24, #0xc',8456:'cmp x3, x5',8457:'csel x3, x3, x5, hs',
          12216:'add x3, x3, #0x1b',12217:'sub x3, x3, x24',5604:'and x3, x3, #0xfffffffffffffff8',
          5605:'add x2, x2, x3'})
v.targets({12173:12177,12176:12197,12187:8008,12189:12177,12202:5576,5577:5439})
assert [v.op(i).mnemonic for i in [12173,12176,12187,12189]]==['b.lo','b.hs','b.hi','cbnz']
assert v.body[4*12190:4*12195]==v.body[4*11624:4*11629]
assert v.body[4*12195:4*12198]==v.body[4*5666:4*5669]
mib=1<<20
for adjust in (0,8):
    def stride(n):
        return (max(n,12+adjust)+27-adjust)&~7
    for n in (*range(128),65535,65536,98304,mib-1,mib):
        # The next write starts at +8 for a short record, +0 otherwise.
        assert 20+n<=stride(n)+adjust and stride(n)>=32
        assert stride(n)%8==0 and stride(n)+64>=20+n
    for remaining in range(64,96*1024+1,8):
        assert stride(remaining-20+adjust)==remaining
assert 892*mib//32 < 1<<25
# Writes for copied winners start after the child threshold and stop
# before even the first child. Always leave space to read fields 16 and 24.
v.expect({12223:'add x2, x19, #0x500',12224:'mov x1, #0',12225:'cmp x1, x20',
          12227:'ldr x5, [x19, x1, lsl #3]',12228:'cmp x5, x22',12230:'ldr x7, [x5, #8]',
          12231:'add x5, x5, #0x10',12232:'stp x5, x7, [x2]',12233:'str x2, [x19, x1, lsl #3]',
          12234:'add x2, x2, #0x20',12235:'add x1, x1, #1'})
assert 64*8<=1024<1024+8<=1280 and 1280+64*32<=4096
assert alloc.diff(v)=={12165} and parent.diff(v)=={12213}
alloc.targets({12165:4886})
parent.targets({12213:4886})
assert rank.diff(v)=={11637,11638,11641}
rank.expect({11637:'cmp x5, #0',11641:'mov x5, #0x8400000'})
assert rank.op(11638).mnemonic=='b.eq'
rank.targets({11638:11644,11643:11646})
assert must.diff(rank)=={11644,11698}
must.targets({11644:11703,11698:11703})
assert partial.diff(rank)=={11679} and failed.diff(rank)=={11755}
partial.expect({11679:'cmp x14, #3'})
failed.expect({11755:'mov x0, #2'})
print('Verified both count layouts, partition merge, child walks, padding and winner records')
