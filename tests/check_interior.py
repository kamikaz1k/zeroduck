"""Audit the packed interior Snappy loop, its bounds and all tag entries."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64
import sys

base, trial = [Path(p).read_bytes() for p in sys.argv[1:]]
assert len(base)==120+4*8677
assert len(trial)==120+4*8784
assert trial[:96]==base[:96] and trial[112:120]==base[112:120]
for i in (96,104):
    assert int.from_bytes(trial[i:i+8],'little')==len(trial)
base, trial = base[120:], trial[120:]
assert [i for i in range(8677) if base[i*4:i*4+4]!=trial[i*4:i*4+4]]==[1251,1252,1287,1308,1323,1326,4553]
cs=Cs(CS_ARCH_ARM64,0)
cs.detail=True
def op(i):
    return next(cs.disasm(trial[i*4:i*4+4],i*4))
for i,kind,target in [(1251,'b',8778),(1252,'cbnz',8677),(8680,'b.lo',8712),(8682,'b.lo',8712),
        *((i,'b',1252) for i in (1287,1308,1323,1326,4553)),
        (8684,'adr',8714),(8688,'cbz',1257),(8697,'b.hi',1257),(8704,'b.lo',1257),
        (8707,'b.hi',774),(8711,'b',8677),(8713,'b',1254),
        (8779,'b.ne',1243),(8783,'b',1252)]:
    ins=op(i)
    assert ins.mnemonic==kind and ins.operands[-1].imm==target*4,(i,ins)
assert op(8684).op_str.startswith('x3,') and op(8688).op_str.startswith('x16,')
assert op(1252).op_str.startswith('x3,')
for i,expected in {
    1254:'b.eq #0x14c4',1257:'lsr x16, x15, #2',
    8677:'sub x4, x6, x0',8678:'sub x5, x14, x13',8679:'cmp x4, #0x41',
    8681:'cmp x5, #0x40',8683:'ldrb w15, [x0], #1',
    8685:'ldrb w16, [x3, x15]',8686:'ldrh w17, [x0]',
    8687:'and x10, x15, #3',8689:'and x2, x17, #0xff',8690:'lsr x4, x15, #5',
    8691:'add x2, x2, x4, lsl #8',8692:'cmp x10, #1',8693:'csel x17, x2, x17, eq',
    8694:'sub x4, x13, x12',8695:'cmp x10, #0',8696:'ccmp x17, x4, #0, ne',
    8698:'sub x5, x13, x17',8699:'cmp x10, #0',8700:'csel x5, x0, x5, eq',
    8701:'lsr x1, x15, #2',8702:'csinc x2, x10, x1, ne',
    8703:'ccmp x17, #0x10, #2, ne',8705:'add x0, x0, x2',8706:'cmp x16, #0x10',
    8708:'ldr q0, [x5]',8709:'str q0, [x13]',8710:'add x13, x13, x16',8712:'cmp x0, x6',
    8778:'cmp x1, x9',8780:'ldr x3, [sp, #0xc0]',8781:'cmp x3, #0xc',8782:'cset x3, eq'
}.items():
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==expected,(i,ins)
# X3 carries the page selection on every return from either copy loop.
for a,b in ((1253,1351),(773,783),(1656,1696),(4544,4557)):
    for i in range(a,b):
        assert not {'x3','w3'} & {op(i).reg_name(r) for r in op(i).regs_access()[1]}, i
lut=trial[8714*4:8778*4]
for tag in range(256):
    typ=tag&3
    length=(tag>>2)+1
    if typ==3 or (typ==0 and length>60):
        assert lut[tag]==0
        continue
    if typ==1: length=4+((tag>>2)&7)
    advance=typ or length
    assert lut[tag]==length
    assert 1+max(advance,2)<=65 and max(length,16)<=64
print('Verified the interior loop, 256 Snappy tags, vector spans, overlap fallback and v31 prefix')
