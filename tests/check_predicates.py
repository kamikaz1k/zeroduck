"""Review the packed predicate vector, row masks and frequency arena transitions."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64

def body(name, words):
    elf=Path('.build',name).read_bytes()
    assert len(elf)==120+words*4==int.from_bytes(elf[96:104],'little')==int.from_bytes(elf[104:112],'little')
    return elf[120:]

old=body('v28',8047)
code=body('v32',8784)
assert {i for i in range(8047) if old[4*i:4*i+4]!=code[4*i:4*i+4]}=={
    1251,1252,1287,1308,1323,1326,4553,93,96,1599,4616,888,1064,2669,2712,2782,2803,2827,2851,4856,4857,4978,5016,5032,5071,5088,5096,
    5106,5113,5127,5137,5144,5150,5159,5167,5184,5240,5248,5260,5263,5264,
    5521,5541,5578,5597,5602,5603,5646,5647,5656,5657,5669,6623,6245,6702,6868}
cs=Cs(CS_ARCH_ARM64,0)
cs.detail=True

def op(i):
    return next(cs.disasm(code[4*i:4*i+4],4*i))

assert len(list(cs.disasm(code[8047*4:8714*4],8047*4)))==8714-8047
# The first extra prefix allocates for all remaining argv words. Every later
# archive consumes four argv entries. Min argc also covers the first archive.
assert 4*128>=400 and 9*128>=400
assert 56+16<=80 and 80+64==144 and 144+16*16==400
assert 0x790+10*8==0x7e0 and 0x7e0%16==0
for i,s in {
  5030:'cmp x22, #9',5038:'add x21, x21, #0x20',5039:'sub x22, x22, #4',
  8061:'lsl x1, x22, #7',8062:'mov x2, #3',8063:'mov x3, #0x22',8066:'mov x8, #0xde',
  8070:'str x0, [sp, #0x790]',8082:'stp x9, x10, [x0, #0x38]',
  8085:'add x3, x0, #0x90',8087:'stp x9, x10, [x3], #0x10',8090:'str x3, [x0, #0x28]',
  8091:'add x0, x0, #0x190',8092:'str x0, [sp, #0x798]',8107:'str x19, [x2, #0x18]',
  8144:'add x13, x2, #0x50',8169:'add x14, x3, #0x90',8171:'add x17, x3, #0x38',
  8209:'add x3, x3, #0x190',8225:'str x9, [x10, #0x30]',8226:'add x10, x10, #0x190',
  8243:'add x13, x10, #0x50',8246:'str xzr, [sp, #0x7a0]',8250:'str x10, [sp, #0x678]',
  8299:'str x10, [sp, #0x7c0]',8300:'str x10, [x10, #0x10]',8415:'sub x24, x11, x24',
  8307:'ldrb w1, [x13], #1',8309:'ldrb w14, [x12], #1',8312:'ldr x15, [x0], #8',
  8314:'sub x15, x15, #8',8316:'ldxr x2, [x15]',8318:'stxr w3, x2, [x15]',
  8325:'ldr x3, [x22, #8]',8337:'cmp x10, #1',8341:'cmp x10, x11',
  8343:'str x10, [sp, #0x7d8]',8351:'ldr x14, [sp, #0x508]',8364:'add x15, x5, #0x20',
  8368:'str xzr, [sp, #0x7d8]',8370:'str x10, [sp, #0x78]',8386:'add x1, x1, #0x90',
  8409:'str x8, [sp, #0x7b8]',8411:'str x8, [sp, #0x7b8]',8413:'ldr x8, [sp, #0x7b8]',
  8390:'cmp x11, x24',8398:'ldr x8, [sp, #0x30]',8400:'mov x8, xzr',8406:'ldrb w14, [x8], #1'
}.items():
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==s,(i,ins.mnemonic,ins.op_str)
for i,branch,target in [
 (2782,'bl',8409),(2803,'bl',8411),(5031,'b.lo',4886),(5032,'b',8056),
 (8069,'b.lt',4886),(8089,'b.lo',8086),(8106,'cbnz',4886),(8118,'cbz',4886),
 (8132,'cbz',4886),(8145,'bl',1200),(8202,'bl',6332),(8204,'bl',7716),
 (8223,'cbz',8366),(8231,'cbnz',8238),(8237,'b.eq',8246),(8294,'cbnz',2715),
 (8308,'cbz',8312),(8319,'cbnz',8316),(8321,'b.ne',8307),(8322,'b',8442),
 (8324,'b.hi',5638),(8330,'b.eq',5638),(8338,'b.ne',8344),(8342,'b.ne',8344),
 (8363,'cbz',8320),(8371,'b',1241),(8377,'b.eq',2674),(8387,'b',8022),
 (8391,'b.ne',8400),(8405,'cbz',5384),(8407,'cbnz',5384),(8408,'b',5528),(2851,'b',8413),(8410,'b',8390),(8412,'b',8400)]:
    ins=op(i)
    assert ins.mnemonic==branch and ins.operands[-1].imm==4*target,(i,ins.mnemonic,ins.op_str)
print('Predicate vector layout, binding, pruning, shared counters and PLAIN mask guards verified')
