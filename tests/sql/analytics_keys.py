"""Exercise the exact packed routines with dictionary, cache and page guards."""

import random
import sys
from pathlib import Path
from struct import pack, unpack

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / ".tools/proof-python"), str(ROOT / "benchmarks/analytics")]

import unicorn as uc
from qa_native import verify
from unicorn import arm64_const as arm

MIB = 1 << 20
IMAGE, HEAP = 0x400000, 0x100000000
STATE = HEAP + 8192
PENDING = STATE + 0x500
GROUP = HEAP + 2 * MIB
LABELS = HEAP + 109 * MIB
ARENA = 113 * MIB
PLAN = HEAP + 146 * MIB
STACK = 0x200000
LEFT, RIGHT = 0x101000, 0x111000  # end of each readable page
REG = [getattr(arm, f"UC_ARM64_REG_X{i}") for i in range(31)]


def code(n):
    return IMAGE + 176 + n * 4


def record(label):
    assert len(label) <= 56
    return pack("<Q56s", len(label) + 1, label)


def token(n):
    return pack("<QQ48x", 64, n)


class Reader:
    def __init__(self):
        path = ROOT / ".build/vm-input/analytics"
        verify(path)
        m = self.cpu = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
        image = (path / "qa-exec").read_bytes()
        m.mem_map(IMAGE, (len(image) + 4095) & ~4095, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
        m.mem_write(IMAGE, image)
        for address, size in (
            (LEFT - 4096, 4096),
            (RIGHT - 4096, 4096),
            (HEAP, 16384),
            (GROUP, 4096),
            (STACK, 4096),
            (LABELS, 3 * MIB),
            (HEAP + 112 * MIB, 512 * 1024),
            (PLAN, 4096),
            (PLAN + 2 * MIB, 4096),
            (HEAP + ARENA, 16384),
            (HEAP + 29 * MIB, 4096),
        ):
            m.mem_map(address, size, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
        for end in (900, 901):
            m.hook_add(
                uc.UC_HOOK_CODE,
                lambda m, *_: m.emu_stop(),
                begin=code(end),
                end=code(end),
            )
        m.reg_write(REG[18], PLAN)
        m.reg_write(arm.UC_ARM64_REG_SP, STACK)
        self.put(HEAP + 0x100, 1)  # first projected column
        self.put(STATE + 0x78, 1)
        self.put(STATE + 48, ARENA)

    def put(self, p, n):
        self.cpu.mem_write(p, pack("<Q", n))

    def get(self, p):
        return unpack("<Q", self.cpu.mem_read(p, 8))[0]

    def run(self, start, values, stop=0, error=0):
        m = self.cpu
        for i, v in {19: HEAP, 20: STATE, 30: code(stop), **values}.items():
            m.reg_write(REG[i], v)
        try:
            m.emu_start(code(start), code(stop), count=60000)
        except uc.UcError as exc:
            pc = (m.reg_read(arm.UC_ARM64_REG_PC) - code(0)) // 4
            raise AssertionError(f"entry {start} faulted at instruction {pc}") from exc
        pc = (m.reg_read(arm.UC_ARM64_REG_PC) - code(0)) // 4
        assert pc == (error or stop), (start, pc, stop, error)
        return m.reg_read(REG[0])

    def string_in(self, value, terms, null=False):
        # Both the left side and final literal end at guard pages.
        m = self.cpu
        where, desc = HEAP + 1024, HEAP + 2048
        lhs = LEFT - len(value) - 4
        m.mem_write(lhs, pack("<I", len(value)) + value)
        right = HEAP + 16384 - sum(map(len, terms))
        for i, literal in enumerate(terms):
            if literal:
                m.mem_write(right, literal)
            m.mem_write(desc + i * 16, pack("<QQ", right - HEAP, len(literal)))
            right += len(literal)
        self.put(where + 56, int(null))
        saved = {7: where, 10: 3, 11: 17, 15: code(0), 16: 3, 17: 7, 21: 19}
        got = self.run(731, {**saved, 12: desc, 13: len(terms), 14: lhs})
        want = 1 if value in terms else 8 if null else 0
        assert got == want, (value, terms, null, got, want)
        for k, v in saved.items():
            assert m.reg_read(REG[k]) == v, k

    def key(self, label, *, end=LEFT, mask=2, error=0):
        # Deliberately end the payload at an unmapped page. Using RIGHT with
        # the same length aliases a direct-mapped memo slot, but not its tag.
        p = end - len(label) - 4
        self.cpu.mem_write(p, pack("<I", len(label)) + label)
        self.cpu.mem_write(PENDING, bytes(64) + b"!" * 8)
        self.put(STATE + 0xB0, mask)
        self.run(837, {0: p, 22: HEAP + 0x100, 23: PENDING, 24: 1}, 851, error)
        assert self.cpu.mem_read(PENDING + 64, 8) == b"!" * 8
        return bytes(self.cpu.mem_read(PENDING, 64))


def check_strings():
    m = Reader()
    rng = random.Random(1136)
    checks = 0
    for n in (*range(57), 63, 64, 255, 1024):
        a = rng.randbytes(n)
        cases = [a, a[:-1], a + b"\0"]
        for j in {0, 1, 7, 8, 15, 16, n // 2, n - 1}:
            if 0 <= j < n:
                # An opposite difference in the last byte must not win.
                cases.append(
                    a[:j] + bytes([a[j] ^ 128]) + bytes(255 - x for x in a[j + 1 :])
                )
        for b in cases:
            x, y = LEFT - len(a), RIGHT - len(b)
            if a:
                m.cpu.mem_write(x, a)
            if b:
                m.cpu.mem_write(y, b)
            actual = m.run(640, {0: x, 1: len(a), 2: y, 3: len(b)})
            assert actual == (1 if a < b else 4 if a > b else 2)
            checks += 1
    for n in range(57):
        label = rng.randbytes(n)
        assert m.key(label, mask=0) == record(label)
    # The first extended label must be interned independently of the
    # dictionary memo. The byte after the payload is unmapped.
    pos = ARENA
    for n in (57, 58, 255, 256, 4092):
        value = rng.randbytes(n)
        key = m.key(value, mask=0)
        assert key == pack("<QQ48x", 58, pos + 8)
        assert m.get(HEAP + pos + 8) == n
        assert m.cpu.mem_read(HEAP + pos + 16, n) == value
        assert m.key(value, end=RIGHT) == key
        pos += 16 + n
        assert m.get(STATE + 48) == pos
    print(checks, "guarded lexical comparisons, inline and extended labels up to the guard page")


def check_packing():
    """Exercise complete and partial continuations, including consecutive keys."""
    rng = random.Random(7441)
    checks = 0
    # A pair has room for 112 label bytes per continuation. A triple
    # has room for 176, with inline fields omitted from that byte stream.
    for lengths in ((57,), (96,), (97,), (111, 0), (112, 56), (113, 2),
                    (57, 58), (66, 0, 110), (66, 1, 111), (500, 57, 400),
                    (57, 57, 57), (58, 59, 59), (58, 59, 60), (0, 1, 56)):
        row = Reader()
        stride = 64 * len(lengths)
        # Put garbage in unfilled bytes. They must never be transmitted.
        for base in (PLAN - 2*MIB, PLAN + 8*MIB, PLAN + 10*MIB):
            row.cpu.mem_map(base, 4096, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
            row.cpu.mem_write(base, b"!" * 4096)
        row.put(HEAP+24, len(lengths))
        row.put(STATE+80, stride)
        original = expected = labels = b""
        for length in lengths:
            text = rng.randbytes(length)
            original += row.key(text, mask=0)
            if length > 56:
                expected += pack("<QQ48x", 58, length)
                labels += text
            else:
                expected += record(text)
        row.cpu.mem_write(GROUP, original)
        row.run(3992, {1: GROUP, 2: stride})
        assert row.cpu.mem_read(GROUP, stride) == original
        frames = []
        for start in range(0, len(labels), stride-16):
            payload = labels[start:start+stride-16]
            frames.append((pack("<QQ", 59, len(payload)) + payload).ljust(stride, b"\0"))
        wanted = b"".join(frames) + expected
        assert row.get(STATE+128) == len(wanted)
        assert row.cpu.mem_read(PLAN - 2*MIB, len(wanted)+1) == wanted + b"!", lengths
        checks += 1
    print(checks, "packed text rows, exact boundaries, private offsets and padding checked")


def check_interning():
    m = Reader()
    a, b, c = b"long-value-A", b"long-value-B", b"long-value-C"
    assert m.key(a) == m.key(a) == token(1)
    assert m.key(b, end=RIGHT) == token(2)
    assert m.key(a) == token(1)
    m.put(STATE + 0x78, 2)
    assert m.key(c, mask=0) == token(3)  # same address, fresh frame, PLAIN
    assert m.get(STATE + 0x88) == 3
    for i, value in enumerate((a, b, c)):
        assert m.cpu.mem_read(LABELS + i * 64, 64) == record(value)
    plain = Reader()
    assert plain.key(a, mask=0) == record(a)
    assert plain.key(a) == record(a)  # no switch to a second representation
    assert plain.get(STATE + 0x88) == 0

    # A new merge context must independently assign b before a. It must
    # emit the sender-independent bytes for either order of the IDs.
    m.put(HEAP + 24, 2)
    m.put(STATE + 80, 128)
    m.put(STATE + 96, 1)
    m.cpu.mem_write(GROUP, token(1) + token(2))
    m.run(3752, {})
    assert m.cpu.mem_read(GROUP, 128) == record(a) + record(b)
    for bad in (0, 4, 1 << 63):
        m.cpu.mem_write(GROUP, token(bad) + token(2))
        m.run(3752, {}, error=900)
    receiver = Reader()
    receiver.put(HEAP + 24, 2)
    for left, right, i, j in ((b, a, 1, 2), (a, b, 2, 1)):
        receiver.cpu.mem_write(GROUP, record(left) + record(right))
        receiver.run(1192, {0: GROUP})
        assert receiver.cpu.mem_read(GROUP, 128) == token(i) + token(j)
    # Continuations carry bytes in order. The row itself may carry only
    # the length, never the sender's private offset or trailing bytes.
    for kind, length, stage, error in ((3, 57, 57, 0), (3, 57, 56, 900),
                                       (3, 57, 58, 900), (1, 57, 57, 900),
                                       (3, 56, 56, 900), (3, 1 << 63, 57, 900)):
        destination = Reader()
        destination.put(HEAP + 24, 1)
        destination.put(PLAN + 48, kind)
        destination.put(STATE + 56, stage)
        destination.cpu.mem_write(HEAP + 29 * MIB, b"x" * stage)
        destination.cpu.mem_write(GROUP, pack("<QQ", 58, length) + b"!" * 48)
        destination.run(1192, {0: GROUP, 21: GROUP}, error=error)
        if not error:
            assert destination.cpu.mem_read(GROUP, 64) == pack("<QQ48x", 58, ARENA + 8)
            assert destination.cpu.mem_read(HEAP + ARENA + 16, 57) == b"x" * 57
            assert destination.get(STATE + 56) == destination.get(STACK + 0x170) == 0
    # Check the last available ID and repeated inline fallback. Full
    # dictionary and hash collision behavior are exercised in the guest.
    full = Reader()
    full.put(STATE + 0x88, 32767)
    assert full.key(a) == token(32768)
    assert full.cpu.mem_read(LABELS + (2 << 20) - 64, 64) == record(a)
    assert full.key(b, end=RIGHT) == record(b)
    assert full.key(a) == token(32768)
    assert full.get(STATE + 0x88) == 32768
    print(
        "Pointer collisions, frame reuse, fixed policy, local IDs, malformed and saturated IDs checked"
    )


def check_policy():
    m = Reader()
    mask = STATE + 0xB0
    m.run(3672, {}, 456)
    assert m.get(mask) == 0
    # Both sides of the reuse estimate, and the last join and single-table fields.
    for rows, entries, col, enabled in (
        (3, 1, 1, False),
        (4, 1, 1, True),
        (65535, 16384, 62, False),
        (65536, 16384, 62, True),
        (65536, 16384, 63, True),
        (1048576, 16385, 2, False),
        (11, 3, 3, False),
        (12, 3, 3, True),
    ):
        before = m.get(mask)
        m.run(3677, {2: rows, 5: entries, 24: col}, 517)
        assert m.get(mask) == (before | (int(enabled) << col))
    m.put(HEAP + 0x100, 63)
    assert m.key(b"last field", mask=1 << 63) == token(1)
    m.run(3672, {}, 456)
    assert m.get(mask) == 0
    # Projection, unlike grouping, must always send the label bytes.
    m = Reader()
    m.put(HEAP + 104, 1)
    assert m.key(b"unaligned payload") == record(b"unaligned payload")
    assert m.get(STATE + 0x88) == 0
    print("Dictionary-entry and reuse boundaries, last column, frame reset, projection")


def check_probe_wrap():
    # Force collision with the last hash slot to check wraparound, including
    # the last byte of a 56-byte value. Start after hashing the input.
    m = Reader()
    labels = [b"x" * 55 + b"a", b"x" * 55 + b"b"]
    table = HEAP + 111 * MIB
    for index in (0, 1, 1, 0):
        m.cpu.mem_write(PENDING, record(labels[index]))
        m.run(3696, {0: PENDING, 3: 65535, 10: table, 11: LABELS - 64})
        assert m.cpu.mem_read(PENDING, 64) == token(index + 1)
    assert m.get(STATE + 0x88) == 2
    assert m.cpu.mem_read(table + 4 * 65535, 4) == pack("<I", 1)
    assert m.cpu.mem_read(table, 4) == pack("<I", 2)
    print("Collision across the last hash slot and full-width labels")


def check_membership():
    reader = Reader()
    cases = 0

    def trial(value, terms, null=False):
        nonlocal cases
        reader.string_in(value, terms, null)
        cases += 1

    rng = random.Random(7131)
    for n in (*range(65), 127, 128, 255, 256, 511, 1024):
        value = rng.randbytes(n)
        for null in (False, True):
            trial(value, [value], null)
            trial(value, [value + b"\0"], null)
            trial(value, [b"_", value, value], null)
            if n:
                trial(value, [value[:-1]], null)
                for i in sorted(
                    {0, n // 2, n - 1} | (set(range(n)) if n < 10 else set())
                ):
                    other = value[:i] + bytes([value[i] ^ 128]) + value[i + 1 :]
                    trial(value, [other], null)
                    trial(value, [other, value[:1], value], null)
    # Exercise every position up to the inline threshold. Change lengths
    # across the fast and general comparison paths within the same list.
    for size in (15, 16):
        literals = [bytes([i]) * i for i in range(size)]
        for value in (*literals, b"missing"):
            trial(value, literals, null=size == 15)
    print(cases, "guarded string IN comparisons")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    check_strings()
    check_membership()
    check_packing()
    check_interning()
    check_policy()
    check_probe_wrap()
