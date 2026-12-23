"""Verify the timing control, diagnostic hook and narrow-type change separately."""
from pathlib import Path
import capstone as cs
def code(name,words):
    raw=(Path('.build')/name).read_bytes()
    assert len(raw)==120+4*words==int.from_bytes(raw[96:104],'little')==int.from_bytes(raw[104:112],'little')
    return raw[120:]
def changes(a,b):
    return {i//4 for i in range(0,len(a),4) if a[i:i+4]!=b[i:i+4]}
baseline=code('length',7942)
bucket=code('bucket',8015)
audit=code('bucket-audit',8029)
narrow=code('narrow',8022)
release=code('v28',8047)
assert changes(baseline,bucket)=={5662,6501,6511,6553,6573,6619}
assert changes(bucket,narrow)=={4421}
assert changes(narrow,release)=={*range(2666,2674),*range(2705,2715),2716,}
assert changes(bucket,audit)=={6641}
cpu=cs.Cs(cs.CS_ARCH_ARM64,0)
cpu.detail=True
def instruction(i):
    return next(cpu.disasm(audit[i*4:i*4+4],i*4))
for i,j in [(6641,8015),(8028,6642)]:
    op=instruction(i)
    assert op.mnemonic=='b' and op.operands[-1].imm==j*4
assert audit[8015*4:8016*4]==bucket[6641*4:6642*4]
for i,s in {8023:'add x1, x8, #0x10',8024:'mov x2, #0x30',8025:'mov x0, #2',
            8026:'mov x8, #0x40',8027:'svc #0'}.items():
    op=instruction(i)
    assert op.mnemonic+' '+op.op_str==s
print('Bucket timing control and diagnostic hook verified')
