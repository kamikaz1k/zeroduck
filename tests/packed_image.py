"""Read, disassemble and compare packed ZeroLang executables."""
from pathlib import Path
from capstone import Cs, CS_ARCH_ARM64

cs = Cs(CS_ARCH_ARM64, 0)
cs.detail = True


class Image:
    def __init__(self, name, length, base=None):
        self.raw = Path(name).read_bytes()
        self.body = self.raw[120:]
        assert len(self.body) == 4*length
        assert all(int.from_bytes(self.raw[k:k+8],'little') == len(self.raw) for k in (96,104))
        if base:
            assert self.raw[:96]==base.raw[:96] and self.raw[112:120]==base.raw[112:120]

    def op(self, pc):
        return next(cs.disasm(self.body[pc*4:pc*4+4],pc*4))

    def diff(self, base):
        return {i//4 for i in range(0,len(base.body),4) if self.body[i:i+4]!=base.body[i:i+4]}

    def targets(self, edges):
        for pc, target in edges.items():
            op = self.op(pc)
            assert op.mnemonic in ('b','bl','tbz','tbnz','cbz','cbnz','adr') or op.mnemonic.startswith('b.')
            assert op.operands[-1].imm==target*4, (pc,target,op.op_str)

    def expect(self, items):
        for pc, line in items.items():
            op = self.op(pc)
            assert op.mnemonic+' '+op.op_str == line, (pc,line,op.mnemonic,op.op_str)


