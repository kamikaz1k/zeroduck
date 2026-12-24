"""Exercise ARM64 SQL planning through the transfer into the v47 reader."""
from collections import deque
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / ".tools/proof-python"))
import unicorn as uc
from unicorn import arm64_const as arm

BASE = 0x400000
READER = BASE + 176
SQL = BASE + 0xbeb0
STACK = 0x1100000
REGISTER = [getattr(arm, f"UC_ARM64_REG_X{i}") for i in range(31)]


def words(*args):
    return struct.pack("<" + "Q"*len(args), *args)


class PlanMachine:
    """Only serve the bind pass. Stop before any actual query is executed."""
    def __init__(self, query, path=None, files=None, trace=False, executable=None, dimension=None):
        path = path or ROOT / "examples/orders.parquet"
        self.file = self.read_input(path)
        self.calls = []
        self.start = 0x2000000
        self.status = None
        self.trail = deque(maxlen=25)
        machine = self.m = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        if executable:
            raw = executable.read_bytes()
        else:
            raw = b"".join(bytes.fromhex(" ".join(line.split(";")[0] for line in
                         (ROOT / "engine/sql" / name).read_text().splitlines()))
                         for name in ("reader.hex", "frontend.hex"))
        self.map(BASE, len(raw), raw, const=True)
        self.map(STACK - 0x100000, 0x200000, b"\xa5" * 0x100000)
        argv = ["sql", "--sql", query, "", str(dimension or ""), *(files or [str(path)])]
        ptr = STACK+max(0x20000, (len(argv)+2)*8)
        addresses = []
        for arg in argv:
            text = arg.encode() + b"\0"
            addresses.append(ptr)
            machine.mem_write(ptr, text)
            ptr += len(text)
        self.paths = addresses[5:]
        self.dimension = addresses[4] if dimension else None
        self.inputs = {self.paths[0]: self.file}
        if dimension:
            self.inputs[self.dimension] = self.read_input(dimension)
        self.opened = []
        machine.mem_write(STACK, words(len(argv), *addresses, 0))
        machine.reg_write(arm.UC_ARM64_REG_SP, STACK)
        machine.hook_add(uc.UC_HOOK_INTR, self.syscall)
        if trace:
            machine.hook_add(uc.UC_HOOK_CODE, self.visit)

    @staticmethod
    def read_input(path):
        return path.read_bytes()

    def map(self, base, size, data=b"", const=False):
        length = (size + 4095) & ~4095
        self.m.mem_map(base, length, uc.UC_PROT_READ | (0 if const else uc.UC_PROT_WRITE)
                       | (uc.UC_PROT_EXEC if base == BASE else 0))
        if data:
            self.m.mem_write(base, data)

    def x(self, i):
        return self.m.reg_read(REGISTER[i])

    @property
    def pc(self):
        return self.m.reg_read(arm.UC_ARM64_REG_PC)

    @property
    def sp(self):
        return self.m.reg_read(arm.UC_ARM64_REG_SP)

    def u64(self, at):
        return int.from_bytes(self.m.mem_read(at, 8), "little")

    def text(self, at):
        out = bytearray()
        for i in range(131072):
            ch = self.m.mem_read(at+i, 1)[0]
            if not ch:
                return out.decode("utf-8")
            out.append(ch)
        raise AssertionError("unterminated argument")

    def visit(self, machine, pc, size, data):
        self.trail.append(("s" + str((pc-SQL)//4) if pc >= SQL else "r" + str((pc-READER)//4)))

    def syscall(self, machine, cause, data):
        assert cause == 2
        nr, result = self.x(8), 0
        self.calls.append(nr)
        if nr == 56:
            assert self.x(1) in self.inputs and self.x(2) == 0
            self.opened.append(self.x(1))
            self.file = self.inputs[self.x(1)]
            result = 3
        elif nr == 62:
            assert self.x(0) == 3
            result = len(self.file)
        elif nr == 222:
            result, size = self.start, self.x(1)
            assert 0 < size <= 64 << 20
            self.start += (size+8191) & ~4095
            if self.x(3) & 0x20:
                self.map(result, size)
            else:
                assert self.x(4) == 3 and self.x(5) == 0 and size == len(self.file)
                self.map(result, size, self.file, const=True)
        elif nr == 215:
            machine.mem_unmap(self.x(0), (self.x(1)+4095) & ~4095)
        elif nr == 260:
            result = (1 << 64) - 10
        elif nr == 93:
            self.status = self.x(0)
            machine.emu_stop()
        else:
            assert nr in (57, 223, 233), nr
        machine.reg_write(REGISTER[0], result)

    def run(self, start=SQL, until=READER + 888*4):
        try:
            self.m.emu_start(start, until, count=5000000)
            assert self.pc == until or self.status is not None
        except Exception:
            print(hex(self.pc), list(self.trail), self.calls, file=sys.stderr)
            raise
        return self

    def args(self):
        assert self.pc == READER + 888*4 and not self.sp % 16
        n = self.u64(self.sp)
        assert 5 <= n < 65536 and self.u64(self.sp+8+8*n) == 0
        args = [self.u64(self.sp+8+8*i) for i in range(1, n)]
        assert args[-len(self.paths):] == self.paths
        return [self.text(addr) for addr in args[:-len(self.paths)]]
