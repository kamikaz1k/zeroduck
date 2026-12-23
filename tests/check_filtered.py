"""Audit masked combining and every consumer of the variable-size byte records."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64

before,code=[Path('.build',n).read_bytes()[120:] for n in ('v29','v30')]
assert len(before)==8415*4 and len(code)==8465*4
assert {i for i in range(8415) if before[i*4:i*4+4]!=code[i*4:i*4+4]}=={
    5603,5646,5647,5656,5657,5669,6623,8306,8315,8322}
cpu=Cs(CS_ARCH_ARM64,0)
cpu.detail=True
def op(i):
    return next(cpu.disasm(code[4*i:4*i+4],4*i))

# The unused reference area is private to a worker in byte COUNT(*) mode.
assert 0x25000000==592<<20
assert 0x25000000+16*(1<<13)<656<<20
assert 0x20<<12==16*(1<<13)
for i,s in {
    8416:'mov x4, xzr',8417:'cmp x11, #2, lsl #12',8419:'ldr x4, [sp, #0x240]',
    8420:'mov x14, #0x25000000',8421:'add x4, x4, x14',8422:'add x14, x4, #0x20, lsl #12',
    8424:'stp xzr, xzr, [x1], #0x10',8425:'cmp x1, x14',
    8430:'ubfx x14, x15, #6, #0xd',8431:'add x1, x4, x14, lsl #4',
    8432:'ldp x2, x16, [x1]',8434:'cmp x2, x15',8436:'add x16, x16, #1',
    8437:'str x16, [x1, #8]',8440:'stp x15, x16, [x1]',
    8443:'add x5, x4, #0x20, lsl #12',5748:'ldp x15, x16, [x4], #0x10',
    5751:'add x2, x2, x16',5754:'cmp x4, x5',
    8445:'mov x2, #0x2c',8446:'cmp x9, x2',8447:'csel x2, x9, x2, hs',
    8448:'add x2, x15, x2',8455:'mov x5, #0x2c',8456:'cmp x3, x5',
    8457:'csel x3, x3, x5, hs',8460:'mov x6, #0x2c',8461:'cmp x4, x6',
    8462:'csel x4, x4, x6, hs',5604:'and x3, x3, #0xfffffffffffffff8',
    5648:'and x2, x2, #0xfffffffffffffff8',5658:'and x2, x2, #0xfffffffffffffff8'
}.items():
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==s,(i,ins.mnemonic,ins.op_str)
assert code[8445*4:8449*4]==code[8450*4:8454*4]
for i,kind,target in [
    (8306,'b',8415),(8315,'b',8428),(8322,'b',8442),(8418,'b.lo',8307),
    (8426,'b.lo',8424),(8427,'b',8307),(8428,'cbz',8320),(8429,'cbz',8316),
    (8433,'cbz',8439),(8435,'b.ne',8316),(8438,'b',8320),(8441,'b',8320),
    (8442,'cbz',525),(8444,'b',5748),(5755,'b.lo',5748),(5756,'b',525),
    (5646,'b',8445),(8449,'b',5647),(5656,'b',8450),(8454,'b',5657),
    (5603,'b',8455),(8459,'b',5604),(6623,'b',8460),(8464,'b',6624)]:
    ins=op(i)
    assert ins.mnemonic==kind and ins.operands[-1].imm==target*4,(i,ins.mnemonic,ins.op_str)
def stride(n):
    return (max(n,44)+27)&~7
for n in range((1<<20)+1):
    size=stride(n)
    assert size>=64 and size>=n+20 and size%8==0 and size<=n+71
for tail in range(64,65537,8):
    assert stride(tail-20)==tail
print('Masked worker counters, collision fallback, byte strides and padding bounds verified')
