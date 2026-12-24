"""Verify the grouped join as a bounded extension of the checked scalar join."""
from pathlib import Path
import capstone as cs
from check_layout import validate
base=Path('.build/join').read_bytes()
path=Path('.build/join-by')
validate(path,compact_join=True)
b=path.read_bytes()
assert len(b)==120+5016*4==int.from_bytes(b[96:104],'little')==int.from_bytes(b[104:112],'little')
assert base[:96]==b[:96] and base[112:120]==b[112:120]
assert {i for i in range(4880) if base[120+4*i:124+4*i]!=b[120+4*i:124+4*i]}=={0,51,52,53,*range(1193,1197),1950,2963,2968,2980,2981,2982,2985,2992,2993,2994,2995,2996,2997,3083,4785,4791,*range(4821,4827),4854}
decoder=cs.Cs(cs.CS_ARCH_ARM64,0)
decoder.detail=True
def at(i):
    return next(decoder.disasm(b[120+i*4:124+i*4],4*i))
for i,m,target in [(0,'b',4880),(1193,'b',4893),(4785,'b',4890),(4791,'cbnz',4923),
                   (4895,'b',2061),(4909,'cbz',4919),(4911,'tbnz',4919),
                   (4913,'b.hs',4774),(4936,'tbnz',4774),(4942,'cbz',5014),
                   (2981,'b',2101),(2993,'cbz',2101),(2995,'b',3084),(3083,'b',2980),
                   (4826,'b',2025),(4948,'cbz',5012),(4949,'b',4960),(4988,'b.hs',4774),(4994,'b.hs',4774),(5015,'b',2992)]:
    ins=at(i)
    assert ins.mnemonic==m and ins.operands[-1].imm==4*target,(i,ins.op_str)
for i,s in {106:'mov x1, #0x25000000',1971:'mov x10, #0x22000000',
            1950:'mov x13, #-1',2963:'mov x13, #-1',
            4896:'mov x4, #0x1400000',4912:'cmp x5, #0x100, lsl #12',
            4914:'add x1, x4, x5, lsl #4',4915:'orr x2, x2, x14, lsl #32',
            4916:'stp x2, x16, [x1, #0x10]',4925:'mov x19, #0x1400000',
            4929:'mov x1, #0x1800000',2980:'mov x22, x21',2992:'ldr x10, [sp, #0x3a8]',
            2994:'mov x11, x21',4821:'str x15, [x1]',4945:'add x26, x25, w2, uxtw #2',
            4946:'sub x26, x26, #4',4947:'ldr x0, [x26, #8]',
            4966:'and x2, x2, #0x3ffff',4987:'cmp x4, #0x20, lsl #12'}.items():
    ins=at(i)
    assert ins.mnemonic+' '+ins.op_str==s,(i,ins.op_str)
assert (544+20)*2**20+16+16*2**20 <= 592*2**20
print('Grouped join frame, scratch capacity, hash masks and checked merge verified')
