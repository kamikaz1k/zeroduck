"""Keep the original page boundary independent of normalized metadata."""
from pathlib import Path
from capstone import Cs,CS_ARCH_ARM64

prior,code=[Path('.build',f).read_bytes()[120:] for f in ('v30','v32')]
assert len(prior)==8465*4 and len(code)==8784*4
assert {i for i in range(8465) if prior[4*i:4*i+4]!=code[4*i:4*i+4]}=={
    1251,1252,1287,1308,1323,1326,4553,93,96,888,1599,4616,4856,4857}
cs=Cs(CS_ARCH_ARM64,0)
cs.detail=True
def op(i):
    return next(cs.disasm(code[4*i:4*i+4],4*i))
for i,expected in {
    888:'sub sp, sp, #0x800',4856:'ldr x22, [sp, #0x800]',4857:'add x21, sp, #0x810',
    8465:'str xzr, [sp, #0x7e0]',8466:'str xzr, [sp, #0x7e8]',8469:'str x21, [sp, #0x7f0]',
    8470:'mov x18, sp',8472:'mov x11, #0x10',8476:'mov sp, x18',8477:'str x8, [sp, #0x7f8]',
    8478:'sub x17, x6, x21',8479:'ldr x9, [sp, #0x7e0]',8480:'ldr x1, [sp, #0x7e8]',
    8481:'cmp x17, x1',8485:'mov x8, #0xd7',8489:'mov x1, x17',8490:'mov x2, #3',
    8491:'mov x3, #0x22',8494:'mov x8, #0xde',8498:'str x17, [sp, #0x7e8]',
    8499:'str x9, [sp, #0x7e0]',8500:'add x10, x9, x17',8502:'mov x21, x9',
    8503:'mov x11, #0x10',8506:'cmp x0, x6',8508:'mov x6, x9',8510:'ldr x8, [sp, #0x7f8]',
    8512:'str x21, [sp, #0x218]',8513:'str xzr, [sp, #0x7e0]',8514:'str xzr, [sp, #0x7e8]',
    8516:'ldr x21, [sp, #0x7f0]',8574:'sub sp, sp, #0x200',8589:'sub x2, x16, #1',
    8590:'cmp x2, #0x1e',8594:'tst x8, x1',8598:'add x2, x2, x16, lsl #4',
    8599:'stp x0, x12, [x2]',8608:'cmp x3, #0xf',8619:'cmp x9, x10',8623:'add sp, sp, #0x200',
    8649:'sub x1, x0, x14',8650:'sub x2, x10, x9',8651:'cmp x1, x2',
    8662:'cmp x9, x10',8667:'cmp x12, #3',8669:'sub x1, x6, x0',8670:'cmp x13, x1',
    8673:'cmp x0, x6'
}.items():
    ins=op(i)
    assert ins.mnemonic+' '+ins.op_str==expected,(i,ins.mnemonic,ins.op_str)
for i,kind,target in [
    (93,'b',8469),(96,'b',8516),(1599,'b',8512),(4616,'b',8465),(8468,'b',4617),
    (8473,'bl',8524),(8474,'b',8673),(8482,'b.ls',8499),(8487,'cbnz',73),
    (8496,'tbnz',8487),(8505,'bl',8565),(8507,'b.ne',73),(8511,'b',4619),
    (8515,'b',1600),(8517,'bl',76),(8518,'b',97),(8525,'b.lt',73),(8533,'cbz',8476),
    (8542,'b.lt',73),(8564,'b',8667),(8571,'b.lt',73),(8585,'tbnz',8627),
    (8591,'b.hi',73),(8595,'b.ne',73),(8609,'b.hi',73),(8620,'b.hs',73),
    (8629,'b.lt',73),(8652,'b.hi',73),(8663,'b.hs',73),(8668,'b.lo',73),
    (8671,'b.hi',73),(8674,'b.ne',73),(8676,'b',4619)]:
    ins=op(i)
    assert ins.mnemonic==kind and ins.operands[-1].imm==4*target,(i,ins.mnemonic,ins.op_str)
assert 31*16+16==512 and 16*(512+32)+16<=9*1024
print('Footer bounds, private scratch lifetime, field slots, depth and original page boundary verified')
