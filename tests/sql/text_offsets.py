"""Differential execution of the installed SQL page loops, including mixed pages.

Compare the two ELFs with separate Python bytes, rank and count expectations.
Memory hooks check all reads and writes during the hybrid ID gather. The full
page test follows published record addresses and runs the actual queues.
"""

import collections
import random
import struct
import sys
from hashlib import sha256

from kernel_offsets import COMPACT, ROOT, TEXT

sys.path.insert(0, str(ROOT / ".tools/proof-python"))
import unicorn as uc
from unicorn import arm64_const as a


def image(variant):
    raw = (ROOT / ".build" / ("zeroduck-" + variant)).read_bytes()
    assert sha256(raw).hexdigest() == (TEXT if variant == "text" else COMPACT[74204][1])
    return raw


assert uc.__version__ == "2.1.4"
BASE = 0x400000
SP = 0x1000000
IN = 0x2100000
SCR = 0x4000000
TEMP = SCR + (32 << 20)
DIC = SCR + (416 << 20)
GROUP = SCR + (544 << 20)
OUT = GROUP + (48 << 20)
X = [getattr(a, "UC_ARM64_REG_X" + str(i)) for i in range(31)]


def pack(xs, fmt="Q"):
    return struct.pack("<" + fmt * len(xs), *xs)


def head(n):
    raw = bytearray()
    while n >= 128:
        raw.append(128 | (n & 127))
        n >>= 7
    raw.append(n)
    return bytes(raw)


def rle(w, n, i):
    return head(n * 2) + int(i).to_bytes((w + 7) // 8, "little")


def packed(w, vs, pad=0):
    vs = list(vs) + [pad] * ((-len(vs)) % 8)
    return head(1 + 2 * (len(vs) // 8)) + b"".join(
        sum(v << (j * w) for j, v in enumerate(vs[i : i + 8])).to_bytes(w, "little")
        for i in range(0, len(vs), 8)
    )


class Machine:
    def __init__(self, variant):
        self.elf = image(variant)
        self.entry = BASE + 176
        self.u = u = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        u.mem_map(BASE, 0x20000, 5)
        u.mem_write(BASE, self.elf)
        for ptr, size in (
            (SP, 4096),
            (IN, 1 << 19),
            (DIC, 1 << 19),
            (SCR, 1 << 18),
            (TEMP, 1 << 20),
            (OUT - 4096, 1 << 19),
        ):
            u.mem_map(ptr, size)
        self.counts = collections.Counter()
        for pc in [
            73,
            628,
            4886,
            2219,
            403,
            52,
            470,
            540,
            6059,
            4488,
            808,
            829,
            9115,
            12103,
            11982,
        ]:
            u.hook_add(
                uc.UC_HOOK_CODE, self.hook, begin=self.address(pc), end=self.address(pc)
            )
        u.hook_add(uc.UC_HOOK_MEM_WRITE | uc.UC_HOOK_MEM_READ, self.access)

    def address(self, pc):
        return self.entry + pc * 4

    def access(self, m, kind, address, size, value, data):
        if SP <= address and address + size <= SP + 0x800:
            return
        if kind == uc.UC_MEM_READ:
            assert any(
                lo <= address and address + size <= hi for lo, hi in self.readable
            ), (self.pc(), hex(address), size, self.readable)
        elif kind == uc.UC_MEM_WRITE:
            assert any(
                lo <= address and address + size <= hi for lo, hi in self.writable
            ), (self.pc(), hex(address), size, self.writable)
            if OUT <= address:
                self.nwrite += size
            if TEMP <= address < DIC:
                self.neph += size

    def pc(self):
        return (self.u.reg_read(a.UC_ARM64_REG_PC) - self.entry) // 4

    def hook(self, m, adr, size, d):
        pc = (adr - self.entry) // 4
        self.counts[pc] += 1
        if pc in [73, 628, 4886, 2219]:
            m.emu_stop()

    def run(
        self,
        width,
        ids,
        payload,
        refs,
        arena,
        valid=None,
        prior=29,
        comp=0,
        expect_error=False,
    ):
        u = self.u
        self.nwrite = self.neph = 0
        n = len(ids)
        if valid is None:
            valid = [1] * n
        logical = len(valid)
        assert sum(valid) == n
        src = bytes([width]) + payload
        begin = IN + 13
        mask = SCR + 0x2000
        out = OUT + prior * 4
        span = [(TEMP, TEMP + 8 * n), (out, out + 4 * logical)]
        self.writable = span
        self.readable = span + [
            (begin, begin + len(src)),
            (DIC, DIC + len(refs) * 8),
            (mask, mask + logical),
        ]
        u.mem_write(begin, src)
        u.mem_write(DIC, pack(refs))
        u.mem_write(mask, bytes(valid))
        u.mem_write(out - 8, b"\xa5" * (4 * logical + 16))
        frame = bytearray(2048)
        for off, val in {
            0x10: SCR,
            0x30: SCR + prior,
            0x50: DIC,
            0x58: len(refs),
            0x68: mask + logical,
            0x70: logical,
            0x78: GROUP,
            0x98: 5,
            0xC0: 12,
            0x240: SCR,
            0x600: 1,
            0x608: arena,
            0x630: arena,
            0x648: 0x800000000,
            0x780: 12,
            0x788: comp,
        }.items():
            struct.pack_into("<Q", frame, off, val)
        u.mem_write(SP, bytes(frame))
        u.reg_write(a.UC_ARM64_REG_SP, SP)
        for i, r in enumerate(X):
            u.reg_write(r, 0x12345000 + i)
        for i, v in {
            0: begin,
            6: begin + len(src),
            18: IN + 0x80000,
            19: 0,
            22: logical + 11,
            24: n,
        }.items():
            u.reg_write(X[i], v)
        before = self.counts[403]
        try:
            u.emu_start(self.address(747), self.address(525), count=2000000)
        except Exception:
            print(
                "pc",
                self.pc(),
                "w",
                width,
                "logical",
                logical,
                "n",
                n,
                "regs",
                [hex(u.reg_read(r)) for r in X],
            )
            raise
        if expect_error:
            assert self.pc() in [73, 628, 4886, 2219], (self.pc(), width, logical)
            return
        assert self.pc() == 525, (width, logical, self.pc())
        assert (
            u.reg_read(X[13]) == SCR + prior + logical
            and u.reg_read(X[22]) == 11
            and u.reg_read(X[19]) == 0
            and u.reg_read(X[6]) == IN + 0x80000
        )
        visible = u.mem_read(out - 8, 4 * logical + 16)
        it = iter(ids)
        offsets = [max(0, refs[next(it)] - arena - 16) if b else 0 for b in valid]
        assert visible == b"\xa5" * 8 + pack(offsets, "I") + b"\xa5" * 8, (
            width,
            logical,
            visible[:80],
            offsets[:20],
        )
        assert self.nwrite == 4 * logical
        if self.counts[403] != before:
            assert self.neph == 0
        else:
            assert self.neph == 8 * n
        return bytes(visible)


def byte_ids():
    rng = random.Random(0x47)
    old = Machine("shared")
    fast = Machine("text")
    valid_n = invalid = 0
    for width in range(1, 25):
        cap = min((1 << width) - 1, 97)
        if width == 1:
            cap = 2
        for k in range(8):
            arena = 0x400000000 + ([0, 0x8000, 0xF0000000, 0xFFFFF000][k % 4])
            refs = [
                0
                if i % 4 == 0
                else arena + 16 + ((132 << 20) + 32 * rng.randrange(0, 21000000))
                for i in range(cap)
            ]
            ids = []
            s = b""
            for sz in (1, 8, 15, 16, 39, 200):
                v = rng.randrange(cap)
                s += rle(width, sz, v)
                ids.extend([v] * sz)
                vs = [rng.randrange(cap) for _ in range(24)]
                s += packed(width, vs)
                ids += vs
            vs = [rng.randrange(cap) for _ in range(1 + k)]
            s += packed(width, vs, (1 << width) - 1)
            ids += vs
            for defs in (None, [0, 1] * len(ids)):
                case = (width, ids, s, refs, arena, defs, k, k % 2)
                assert old.run(*case) == fast.run(*case)
                valid_n += 1
        for sz in [0, 1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 65, 127, 128, 129]:
            payload = rle(width, sz, 1) if sz else b""
            args = width, [1] * sz, payload, refs, arena
            assert old.run(*args) == fast.run(*args)
            valid_n += 1
        tests = [
            (8, b"\0"),
            (8, head(16)),
            (8, rle(width, 9, 1)),
            (8, rle(width, 8, 1) + b"\0"),
            (8, head(3) + bytes(width - 1)),
            (8, b"\x80" * 8),
            (8, head(1)),
            (0, head(3)),
        ]
        if width > 1:
            tests.append((8, rle(width, 8, cap)))
            for lane in range(16):
                vals = [1] * 16
                vals[lane] = cap
                tests.append((16, packed(width, vals)))
            for tail in range(1, 8):
                tests.append((tail, packed(width, [1] * (tail - 1) + [cap])))
        for n, payload in tests:
            args = width, [1] * n, payload, refs, arena
            for m in (old, fast):
                m.run(*args, expect_error=True)
            invalid += 1
    for w in [0, 25, 255]:
        for m in (old, fast):
            m.run(w, [0], b"\x02", refs, arena, expect_error=True)
        invalid += 1
    assert (valid_n, invalid) == (744, 747)
    assert all(fast.counts[pc] for pc in (470, 540, 52, 403))
    print(valid_n, "text matches,", invalid, "rejections", flush=True)


class Legacy(Machine):
    def run(self, width, ids, payload, values, col, role=0, expect_error=False):
        u = self.u
        self.nwrite = self.neph = 0
        n = len(ids)
        src = bytes([width]) + payload
        begin = IN + 13
        actual = 2 if col in (2, 8) else 4
        span = [(TEMP, TEMP + 8 * n)]
        self.writable = span
        self.readable = span + [
            (begin, begin + len(src)),
            (DIC, DIC + len(values) * actual * 2),
        ]
        u.mem_write(begin, src)
        u.mem_write(DIC, pack(values, "i" if actual == 2 else "q"))
        u.mem_write(TEMP, b"\xf5" * (8 * n + 16))
        frame = bytearray(2048)
        for off, val in {
            0x10: SCR,
            0x30: SCR + 13,
            0x50: DIC,
            0x58: len(values),
            0x68: SCR + n,
            0x70: n,
            0x78: GROUP,
            0x98: 5,
            0xC0: actual,
            0x240: SCR,
            0x600: 0,
            0x608: 0,
            0x630: 0,
            0x648: 0,
            0x780: col,
        }.items():
            struct.pack_into("<Q", frame, off, val)
        u.mem_write(SP, bytes(frame))
        u.reg_write(a.UC_ARM64_REG_SP, SP)
        for i, r in enumerate(X):
            u.reg_write(r, 0x12345000 + i)
        for i, v in {
            0: begin,
            6: begin + len(src),
            18: IN + 0x80000,
            19: role,
            22: n + 11,
            24: n,
        }.items():
            u.reg_write(X[i], v)
        before = self.counts[403]
        try:
            u.emu_start(self.address(747), self.address(837), count=2000000)
        except Exception:
            print(
                "pc",
                self.pc(),
                "w",
                width,
                "n",
                n,
                "regs",
                [hex(u.reg_read(r)) for r in X],
            )
            raise
        assert self.counts[403] == before
        if expect_error:
            assert self.pc() in [73, 628, 4886, 2219], (self.pc(), width, n)
            return
        assert self.pc() == 837, (width, n, self.pc())
        assert u.reg_read(X[19]) == role and u.reg_read(X[12]) == SCR + n
        visible = u.mem_read(TEMP, 8 * n + 16)
        assert visible == pack([values[i] for i in ids], "q") + b"\xf5" * 16, (
            width,
            n,
            visible[:80],
        )
        assert self.neph == 8 * n
        return bytes(visible)


def numeric_ids():
    rng = random.Random(1337)
    old = Legacy("shared")
    fast = Legacy("text")
    valid_n = invalid = 0
    for width in range(1, 25):
        cap = max(2, min((1 << width) - 1, 97))
        for col in (2, 4, 8, 10):
            lim = 1 << (31 if col in (2, 8) else 63)
            values = [-lim, lim - 1] + [
                rng.randrange(-lim, lim) for _ in range(cap - 2)
            ]
            for role in (0, 1):
                ids = []
                s = b""
                for sz in (1, 8, 17, 128):
                    v = rng.randrange(cap)
                    s += rle(width, sz, v)
                    ids.extend([v] * sz)
                    vs = [rng.randrange(cap) for _ in range(32)]
                    s += packed(width, vs)
                    ids += vs
                vs = [rng.randrange(cap) for _ in range(1 + width % 7)]
                s += packed(width, vs, (1 << width) - 1)
                ids += vs
                case = (width, ids, s, values, col, role)
                assert old.run(*case) == fast.run(*case)
                valid_n += 1
                if width > 1:
                    for lane in range(8):
                        vals = [1] * 16
                        vals[lane] = cap
                        broken = (width, vals, packed(width, vals), values, col, role)
                        for m in (old, fast):
                            m.run(*broken, expect_error=True)
                        invalid += 1
    assert (valid_n, invalid) == (192, 1472)
    assert all(fast.counts[pc] for pc in (808, 829, 4488))
    print(valid_n, "numeric matches,", invalid, "rejections", flush=True)


ARENA = 0x3FF000000
RETURN = 0x41FFF8


def plain(values):
    return b"".join(struct.pack("<I", len(v)) + v for v in values)


class Pages:
    def __init__(self, variant, mode, cursor):
        self.variant, self.mode, self.start = variant, mode, cursor
        self.output = {}
        self.allvalues = collections.Counter()
        self.route = collections.Counter()
        self.elf = image(variant)
        self.entry = BASE + 176
        self.u = u = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        u.mem_map(BASE, 0x20000, 5)
        u.mem_write(BASE, self.elf)
        for ptr, size in (
            (SP, 4096),
            (IN, 2 << 20),
            (DIC, 1 << 19),
            (SCR, 1 << 18),
            (TEMP, 1 << 20),
            (SCR + (589 << 20), 4096),
            (OUT - 4096, 1 << 20),
            (ARENA, 1 << 20),
            (ARENA + (4 << 20), 16 << 20),
            (ARENA + cursor, 4 << 20),
        ):
            u.mem_map(ptr, size)
        u.mem_write(ARENA, pack([cursor]))
        u.mem_write(SCR, b"ne\x00\x00")
        u.reg_write(a.UC_ARM64_REG_SP, SP)
        for off, val in {
            0x10: SCR,
            0x78: GROUP,
            0x98: 5,
            0xC0: 12,
            0x240: SCR,
            0x3C8: SCR + 3,
            0x418: SCR,
            0x600: 1,
            0x608: ARENA,
            0x630: ARENA,
            0x648: 0x800000000 if mode != 13 else 0,
            0x780: 12,
            0x788: int(mode == 15),
        }.items():
            self.put(off, val)
        for pc in (
            73,
            628,
            2219,
            4886,
            8008,
            470,
            540,
            52,
            403,
            5917,
            5928,
            5932,
            6345,
            10538,
            11483,
            12103,
            9914,
            2812,
            5407,
            5422,
            5448,
            12122,
            10094,
        ):
            u.hook_add(
                uc.UC_HOOK_CODE, self.hook, begin=self.address(pc), end=self.address(pc)
            )
        self.prior = 7

    def put(self, off, val):
        self.u.mem_write(SP + off, pack([val]))

    def get(self, at, n=8):
        return int.from_bytes(self.u.mem_read(at, n), "little")

    def address(self, pc):
        return self.entry + pc * 4

    def pc(self):
        return (self.u.reg_read(a.UC_ARM64_REG_PC) - self.entry) // 4

    def hook(self, u, ptr, size, d):
        pc = (ptr - self.entry) // 4
        self.route[pc] += 1
        if pc in [73, 628, 2219, 4886, 8008]:
            u.emu_stop()

    def drive(self, kind, values, source, expected_good=True):
        u = self.u
        begin = IN + 13
        valid = bytes(int(v is not None) for v in values)
        n = valid.count(1)
        logical = len(valid)
        mask = SCR + 0x2000
        assert logical <= 0x20000 and logical + self.prior <= 0x30000
        u.mem_write(begin, source)
        if valid:
            u.mem_write(mask, valid)
        for off, val in {
            0x30: SCR + self.prior,
            0x68: mask + logical,
            0x70: logical,
        }.items():
            self.put(off, val)
        for i, r in enumerate(X):
            u.reg_write(r, 0x12345000 + i)
        for i, v in {
            0: begin,
            1: DIC,
            4: n,
            6: begin + len(source),
            7: 17,
            8: 91,
            11: logical,
            12: mask + logical,
            18: IN + 0x200000,
            19: 0,
            22: logical + 11,
            24: n,
            25: len(source),
            30: RETURN,
        }.items():
            u.reg_write(X[i], v)
        end = RETURN if kind == "dictionary" else self.address(525)
        entry = {"dictionary": 8411, "ids": 747, "plain": 2774}[kind]
        try:
            u.emu_start(self.address(entry), end, count=3000000)
        except Exception:
            print(
                "error",
                kind,
                self.mode,
                self.variant,
                self.pc(),
                [hex(u.reg_read(r)) for r in X],
            )
            raise
        if not expected_good:
            assert self.pc() in [73, 628, 2219, 4886, 8008], (
                self.pc(),
                kind,
                self.variant,
            )
            return
        assert u.reg_read(a.UC_ARM64_REG_PC) == end, (
            kind,
            self.pc(),
            self.mode,
            self.variant,
            logical,
        )
        if kind == "dictionary":
            assert u.reg_read(X[0]) == DIC
            self.put(0x50, DIC)
            self.put(0x58, n)
            for i, v in enumerate(values):
                ref = self.get(DIC + 8 * i)
                self.reference(v, ref - ARENA - 16 if ref else 0)
            return
        assert (
            u.reg_read(X[13]) == SCR + self.prior + logical
            and u.reg_read(X[22]) == 11
            and u.reg_read(X[19]) == 0
            and u.reg_read(X[6]) == IN + 0x200000
        )
        assert u.reg_read(X[8]) == 91
        if self.mode != 13:
            for i, v in enumerate(values):
                self.reference(v, self.get(OUT + 4 * (self.prior + i), 4))
        self.prior += logical
        self.allvalues.update(x for x in values if x)
        if self.mode == 13:
            cursor = self.start
            counts = {}
            while cursor < self.get(ARENA):
                ptr = ARENA + cursor
                length = self.get(ptr + 16, 4)
                count = self.get(ptr + 8)
                if count:
                    key = bytes(u.mem_read(ptr + 20, length))
                    assert key not in counts
                    counts[key] = count
                cursor += (max(length, 12) + 27) & ~7
            assert counts == self.allvalues, (counts, self.allvalues)

    def reference(self, key, offset):
        if not key:
            assert offset == 0, (key, offset)
            return
        assert self.start <= offset < (1 << 30) and offset % 8 == 0, (key, offset)
        ptr = ARENA + offset
        assert self.get(ptr + 16, 4) == len(key)
        assert bytes(self.u.mem_read(ptr + 20, len(key))) == key
        assert self.output.setdefault(key, offset) == offset


def mixed_pages():
    rng = random.Random(123)
    keys = [
        b"",
        b"\0\xff\x00",
        b"\x00",
        b"\xf1",
        b"cat",
        b"cat",
        b"artist",
        b"logical",
    ] + [
        rng.randbytes(n)
        for n in (
            7,
            8,
            9,
            12,
            13,
            15,
            16,
            17,
            23,
            31,
            32,
            33,
            63,
            64,
            65,
            127,
            256,
            1023,
            4096,
        )
    ]
    routes = collections.Counter()
    success = failure = 0
    for mode in (13, 14, 15):
        for cursor in [132 << 20, 300 << 20]:
            controls = [Pages(v, mode, cursor) for v in ("shared", "text")]

            def run(kind, values, source, good=True, controls=controls):
                nonlocal success, failure
                for m in controls:
                    m.drive(kind, values, source, good)
                if good:
                    assert controls[0].output == controls[1].output
                    success += 1
                else:
                    failure += 1

            for order in [keys, keys[::-1]]:
                run("dictionary", order, plain(order))
                for width in (5, 9, 14, 16, 17, 24):
                    seq = [rng.randrange(len(order)) for _ in range(64)]
                    ids = [0] * 33 + seq + [3] * 128 + seq[:5]
                    stream = (
                        bytes([width])
                        + rle(width, 33, 0)
                        + packed(width, seq)
                        + rle(width, 128, 3)
                        + packed(width, seq[:5], (1 << width) - 1)
                    )
                    values = [order[i] for i in ids]
                    run("ids", values, stream)
                    run("ids", [None, *values, None], stream)
                    for n in (0, 1, 15, 16, 17, 31, 32, 33):
                        v = [order[i % len(order)] for i in range(n)]
                        run("plain", v, plain(v))
                    run("ids", values, stream)
            for vals in [
                [b""] * 35,
                [None, b"cat", None, b"", b"\0\xff\0"],
                [b""] * 8192 + [b"cat"] * 11,
            ]:
                run("plain", vals, plain(x for x in vals if x is not None))
            for src in [b"\0", b"\x01\0\0\0", plain([b""]) + b"!", b"\xff" * 4]:
                run("plain", [b""], src, False)
            routes.update(controls[1].route)

    for pc in (
        10538,
        11483,
        12103,
        9914,
        5407,
        5448,
        12122,
        10094,
        470,
        540,
        52,
        403,
        5917,
        5928,
        5932,
        6345,
    ):
        assert routes[pc], (pc, routes)
    assert (success, failure) == (822, 24)
    print(success, "mixed page matches,", failure, "rejections", flush=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Assertions required")
    byte_ids()
    numeric_ids()
    mixed_pages()
