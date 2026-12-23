"""Pin the packed byte-probe path including the non-switch branch."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64
import sys

cs = Cs(CS_ARCH_ARM64, 0)
cs.detail = True
base = Path(sys.argv[1]).read_bytes()
for name in sys.argv[2:]:
    path = Path(name)
    bits = {'8m':20, '16m':21, '32m':22, 'local':21}[path.name.split('-')[-1]]
    probes = 16 if path.name.endswith('-local') else 4
    mix = path.name.startswith('mix-')
    data = path.read_bytes()
    assert len(data) == len(base) and data[:120] == base[:120]
    def op(i):
        return next(cs.disasm(data[120+4*i:124+4*i],4*i))
    def check(i, expected):
        ins = op(i)
        assert ins.mnemonic+' '+ins.op_str == expected, (name,i,ins.op_str)
    def branch(i, kind, target):
        assert op(i).mnemonic==kind and op(i).operands[-1].imm==4*target, (name,i)
    changed = {i for i in range(8784) if base[120+i*4:124+i*4]!=data[120+i*4:124+i*4]}
    expected = {5402,*range(6156,6162)} if mix else {6156}
    if bits<22:
        expected.update({6166,*range(6168,6175)})
    if probes==16:
        expected.update({6157,6167})
    assert expected==changed, (name, changed ^ expected)
    if mix:
        check(5402, 'mul x13, x13, x2')
        check(6156, 'eor x13, x13, x13, lsr #32')
    i = 6156+int(mix)
    check(i, f'and x13, x13, #{(1<<bits)-1:#x}')
    check(i+1,'add x5, x13, #4' if probes==4 else 'add x5, x13, #0x10')
    check(i+2,'lsl x5, x5, #3')
    check(i+3,'str x5, [sp, #0x618]')
    branch(i+4,'b',5404)
    check(6164,'ldr x5, [sp, #0x618]')
    check(6165,'cmp x5, x13')
    wrap = 6173 if bits<22 else 6172
    branch(6166,'b.ne',wrap)  # Only clear the marker upon switching.
    check(6167,f'sub x13, x13, #{8*probes:#x}')
    if bits<22:
        check(6168,f'lsl x5, x13, #{24-bits}')
        check(6169,'sub x13, x5, x13')
    else:
        check(6168,'add x13, x13, x13, lsl #1')
    check(wrap-3,f'mov x5, #{8<<bits:#x}')
    check(wrap-2,'add x13, x13, x5')
    check(wrap-1,'str xzr, [sp, #0x618]')
    check(wrap,'and x13, x13, #0x7ffffff')
    branch(wrap+1,'b',5427)
    count = 1<<bits
    stride = (1<<(24-bits))-1
    assert count+probes-1 < (1<<24) and count+(count-1)*stride < (1<<24)
    print(path.name, 'verified', probes, 'initial probes, overflow, reset and 128 MiB wrap')
