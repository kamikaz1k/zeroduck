"""Independent, bounded execution of unmodified ZeroLang bytes in Unicorn."""
from types import SimpleNamespace
import sys

from cases import FIRST, ROOT, STRIDE, U64, Case, cases, poison, words, I64_MAX, I64_MIN

sys.path.insert(0, str(ROOT/".tools/proof-python"))
import unicorn as uc
from unicorn import arm64_const as arm

IMAGE = 0x400000
ENTRY = IMAGE+120
RETURN = IMAGE+0x1fffc
STACK = 0x1000000
REGS = {f"x{i}": getattr(arm, f"UC_ARM64_REG_X{i}") for i in range(31)}


def check(condition, detail):
    if not condition:
        raise ValueError(detail)


def pc_address(pc):
    return RETURN if pc is None else ENTRY+pc*4


class Emulator:
    def __init__(self, o, code, *, ranges=None):
        self.o = o
        self.start = ENTRY+4*(o.start or 0)
        self.end = self.start+len(code)
        self.ranges_pc = ranges
        self.machine = m = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        m.mem_map(IMAGE, 0x20000, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
        m.mem_write(ENTRY if ranges else self.start, code)
        m.mem_map(FIRST & ~4095, STRIDE*3, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        m.hook_add(uc.UC_HOOK_MEM_READ | uc.UC_HOOK_MEM_WRITE, self.access)
        m.hook_add(uc.UC_HOOK_CODE, self.fetch)
        self.reads = self.writes = self.steps = 0

    def access(self, machine, kind, address, size, value, data):
        write = kind == uc.UC_MEM_WRITE
        if write:
            self.writes += 1
        else:
            self.reads += 1
        # Page protection alone would miss small overreads. Test the
        # individual logical spans, regardless of what the CPU mapped.
        check(any(lo <= address and address+size <= hi and (writable or not write)
                  for lo, hi, writable in self.ranges),
              f"out-of-span {'write' if write else 'read'} at {address:#x} for {size} bytes")

    def fetch(self, machine, address, size, data):
        pc = (address-ENTRY)//4
        valid = pc in self.ranges_pc if self.ranges_pc else self.start <= address < self.end
        check(valid and size == 4, f"unexpected exit to {pc}")
        self.steps += 1

    def execute(self, case, index, *, vary_scratch=False):
        o, m = self.o, self.machine
        state = {f"x{i}": poison(i) for i in range(30)}
        state["x30"] = RETURN
        entry = {k: v & U64 for k, v in case.inputs.items() if isinstance(v, int)}
        self.ranges = []
        for name, ptr, buf in case.buffers():
            check(len(buf) < STRIDE-3, "case buffer too large")
            entry[name] = ptr
            if buf:
                m.mem_write(ptr, buf)
            self.ranges.append((ptr, ptr+len(buf), name in case.post))
        bindings = o.hints["reg_bindings"]
        check(set(bindings) == set(entry), "case inputs differ from proof bindings")
        for label, r in bindings.items():
            if isinstance(r, str):
                state[r] = entry[label]
        for label, r in bindings.items():
            if isinstance(r, dict):
                state[r["reg"]] = (state[r["minus_reg"]]+entry[label]) & U64
        if vary_scratch:
            # These initial values are witnesses for the SMT span only.
            # Check the reader also works with unrelated scratch contents.
            for r in SCRATCH[o.name]:
                state[r] = poison(31+index)
        for r, val in state.items():
            m.reg_write(REGS[r], val)
        m.reg_write(arm.UC_ARM64_REG_SP, STACK)
        m.reg_write(arm.UC_ARM64_REG_NZCV, (index & 15) << 28)
        stop = pc_address(case.exit_pc)
        m.emu_start(self.start, stop, count=1000000 if self.ranges_pc else 30000)
        check(m.reg_read(arm.UC_ARM64_REG_PC) == stop, f"failed to reach {stop:#x}")
        check(m.reg_read(arm.UC_ARM64_REG_SP) == STACK, "stack pointer changed")
        check(m.reg_read(REGS["x30"]) == RETURN, "return address changed")
        check(set(o.hints["ret_bindings"]) == set(case.expected), "case has missing results")
        for name, binding in o.hints["ret_bindings"].items():
            if isinstance(binding, str):
                value = m.reg_read(REGS[binding])
            else:
                value = m.reg_read(REGS[binding["reg"]]) - entry[binding["minus_param"]]
            expected = case.expected[name] & U64
            check(value & U64 == expected, f"{name} got {value & U64:#x}, expected {expected:#x}")
        for label, ptr, buf in case.buffers():
            if buf:
                check(m.mem_read(ptr, len(buf)) == case.post.get(label, buf),
                      f"{label} differs after execution")

    def run(self, fixtures):
        check(uc.__version__ == "2.1.4", "install Unicorn 2.1.4")
        runs = 0
        exits = set()
        for i, case in enumerate(fixtures):
            try:
                self.execute(case, i)
                runs += 1
                if self.o.name in SCRATCH:
                    self.execute(case, i, vary_scratch=True)
                    runs += 1
            except (ValueError, uc.UcError) as exc:
                raise ValueError(f"{self.o.name} case {i} failed: {exc}") from exc
            exits.add(case.exit_pc)
        check(not set(self.o.exits).difference(exits), "an external exit was never exercised")
        return dict(cases=len(fixtures), executions=runs, steps=self.steps, reads=self.reads,
                    writes=self.writes, exits=sorted("ret" if v is None else str(v) for v in exits))


SCRATCH = {"count_ge": ("x2",), "name_equal": ("x10",), "direct_reload": ("x12",),
           "short_string": ("x5",), "long_string": ("x2", "x3")}


def key_cases():
    # Exercise the real branches between the length guard, the vector
    # path, the two-word path and scalar tail, including unequal lengths.
    def pair(a, b):
        return Case(dict(key=a, length=len(a), candidate=len(b).to_bytes(4, "little")+b),
                    {}, 5452 if a == b else 5422)
    for example in cases("long_string"):
        a, b = example.inputs["key"], example.inputs["candidate"][4:]
        yield pair(a, b)
        if a == b:
            yield pair(a, b+b"x")
            if a:
                yield pair(a, b[:-1])
    large = bytes(range(256))*4096
    yield pair(large, large)
    yield pair(large, large[:-1]+b"_")
    yield pair(large, b"_"+large[1:])


def key_dispatch(raw):
    ranges = set()
    for a, b in [(8989, 8993), (5704, 5705), (10143, 10158), (10561, 10574), (5413, 5422)]:
        ranges.update(range(a, b))
    block = SimpleNamespace(name="key_dispatch", start=8989, exits=(5452, 5422),
                            hints=dict(reg_bindings=dict(key="x0", length="x9", candidate="x15"),
                                       ret_bindings={}))
    return Emulator(block, raw[120:], ranges=ranges).run(list(key_cases()))


def vector_cases():
    # PC 9394 takes batches of eight defined values. Leave short tails
    # unmapped at the logical end to catch any premature access.
    extremes = [I64_MIN, I64_MAX, -1, 1, 1 << 32, -(1 << 32), 0, (1 << 32)-1]
    for i in range(288):
        nullable = i >= 280
        n = 8 if i < 256 else (8+i%8 if nullable else i-256)
        taken = 0 if nullable else (n//8)*8
        values = [extremes[(i+j) % 8] for j in range(taken)]
        mask = bytes((i >> (j % 8)) & 1 for j in range(taken))
        selected = [v for v, bit in zip(values, mask) if bit]
        lo, hi = U64-i, i-128
        value = ((hi << 64)+lo)+sum(selected)
        minimum, maximum = (I64_MAX, I64_MIN) if i < 256 else (-10, 10)
        args = dict(data=words(*values), mask=mask, rows=n, nullable=int(nullable),
                    lo=lo, hi=hi, minimum=minimum, maximum=maximum, count=3)
        expected = dict(advanced=8*taken, consumed=taken, left=n-taken,
                        low=value, high=value >> 64, total=3+len(selected),
                        least=min([minimum, *selected]), greatest=max([maximum, *selected]))
        yield Case(args, expected, 1732 if n and n == taken else 9488)


def vector_aggregate(raw):
    inputs = dict(data="x0", mask="x13", rows="x11", nullable="x17",
                  lo="x8", hi="x2", minimum="x3", maximum="x4", count="x9")
    outputs = dict(advanced=dict(reg="x0", minus_param="data"),
                   consumed=dict(reg="x13", minus_param="mask"), left="x11",
                   low="x8", high="x2", total="x9", least="x3", greatest="x4")
    block = SimpleNamespace(name="vector_aggregate", start=9394, exits=(1732, 9488),
                            hints=dict(reg_bindings=inputs, ret_bindings=outputs))
    return Emulator(block, raw[120+4*9394:120+4*9488]).run(list(vector_cases()))
