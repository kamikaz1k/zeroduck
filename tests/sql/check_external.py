"""Exercise the actual external reduction instructions with independent keys."""

import errno
import gc
import struct
import sys
from collections import Counter
from pathlib import Path
from random import Random

from machine import BASE, REGISTER, ROOT, STACK, PlanMachine, words

sys.path.insert(0, str(ROOT / "verification"))
import stream_io

X = 19804
CTRL = 0x10000000
MIB = 1 << 20
TOP = (1 << 64) - 1


def pc(site):
    return BASE + 4 * (X + site)


def packed(k, n, measure, label, flags):
    return struct.pack("<QQQII", k & TOP, n, measure & TOP, len(label), flags) + label


def key(record):
    k, _, m, label, flags = record
    end = len(label) & -8
    whole = tuple(int.from_bytes(label[i : i + 8], "little", signed=True) for i in range(0, end, 8))
    return flags & 1, k, len(label), whole, label[end:], flags, m


def check_order(image):
    q = PlanMachine("", executable=image)
    for off in [0, 24, 32, 40]:
        q.map(CTRL + (off << 20), 1 << 16)
    base = CTRL + (40 << 20)
    q.m.reg_write(REGISTER[28], CTRL)
    rng = Random(5003107)
    tests = 0
    for count in (1, 2, 3, 4, 7, 8, 9, 15, 16, 17, 33, 257, 511):
        labels = [b"", b"x", b"\0", b"x\0", b"", b"a" * 7, b"a" * 8, b"a" * 8 + b"b"]
        labels += [rng.randbytes(i) for i in range(2, 45)]
        integers = [-(1 << 63), -5, 0, 1, 7, (1 << 63) - 1]
        data = [
            (
                rng.choice(integers),
                rng.choice([0, 1, 5, TOP]),
                rng.choice(integers),
                rng.choice(labels),
                rng.choice(range(4)),
            )
            for _ in range(count)
        ]
        if count >= 8:
            data[:8] = [(0, i % 3, 0, b"a" * 16 + bytes([i % 2, 0]), 0) for i in reversed(range(8))]
        ptrs = []
        where = base
        for record in data:
            ptrs.append(where)
            raw = packed(*record)
            q.m.mem_write(where, raw)
            where += len(raw)
        for mode in range(3):

            def order(i, data=data, mode=mode):
                r = data[i]
                if mode == 2:
                    return key(r)[:-2]
                if mode:
                    return (-r[1], key(r))
                return key(r)

            expected = words(*(ptrs[i] for i in sorted(range(count), key=order)))
            q.m.mem_write(CTRL + 24 * MIB, words(*ptrs))
            for bank in (24, 32):
                q.m.mem_write(CTRL + bank * MIB + count * 8, words(0x516))
            q.m.reg_write(REGISTER[29], mode)
            q.m.reg_write(REGISTER[20], count)
            q.m.reg_write(REGISTER[30], pc(0))
            q.m.emu_start(pc(72), pc(0), count=4_000_000)
            assert q.pc == pc(0) and q.sp == STACK
            assert q.m.mem_read(q.x(9), count * 8) == expected, (count, mode)
            for bank in (24, 32):
                assert q.u64(CTRL + bank * MIB + count * 8) == 0x516
            tests += 1
    print(tests, "bounded pointer sorts checked including duplicate and NULL flags")


class Scratch(PlanMachine):
    def __init__(self, image, kind=4, capacity=7, limit=TOP, budget=64 * MIB, short=None):
        self.files = {4: bytearray(), 5: bytearray()}
        self.peak = self.written = self.read = 0
        self.short = short
        self.answer = bytearray()
        self.budget = budget
        super().__init__("", executable=image)
        self.map(CTRL, 256 * MIB)
        self.map(CTRL - MIB * 4, MIB * 2)
        self.m.mem_write(CTRL, words(CTRL + 0x10000, kind, capacity, limit, budget, 0, 0))
        self.m.mem_write(CTRL + 128, words(4, 5))
        self.m.mem_write(STACK + 0x3E0, words(CTRL))
        self.m.reg_write(REGISTER[28], CTRL)

    def syscall(self, m, interrupt, _):
        nr = self.x(8)
        a, b, c, d = [self.x(j) for j in range(4)]
        self.calls.append(nr)
        assert interrupt == 2
        if nr == 93:
            self.status = a
            m.emu_stop()
            return
        if self.short:
            c = min(c, self.short)
        if nr == 64:
            assert a == 1
            self.answer += m.mem_read(b, c)
        elif nr == 68:
            f = self.files[a]
            assert d + c <= self.budget
            f.extend(bytes(max(0, d + c - len(f))))
            f[d : d + c] = m.mem_read(b, c)
            self.peak = max(self.peak, sum(map(len, self.files.values())))
            assert self.peak <= self.budget
            self.written += c
        elif nr == 67:
            raw = bytes(self.files[a][d : d + c])
            assert len(raw) == c
            self.read += c
            m.mem_write(b, raw)
        elif nr == 46:
            assert not b
            self.files[a].clear()
            c = 0
        else:
            assert nr == 83
            c = 0
        m.reg_write(REGISTER[0], c)

    def call(self, start, *args, fail=False):
        end = pc(-2)
        self.m.reg_write(REGISTER[30], end)
        for j, v in enumerate(args):
            self.m.reg_write(REGISTER[j], v)
        try:
            self.m.emu_start(pc(start), end, count=30_000_000)
        except Exception:
            print("stopped", start, (self.pc - pc(0)) // 4, self.calls[-20:], file=sys.stderr)
            raise
        if fail:
            assert self.status == 2 and not self.answer
        elif start == 392:
            assert self.status == 0 and self.sp == STACK, (self.status, self.pc, self.calls[-8:])
        else:
            assert self.pc == end and self.sp == STACK, (
                start,
                (self.pc - pc(0)) // 4,
                self.status,
                self.calls[-12:],
            )
        return self.x(0)

    def append(self, item):
        p = CTRL - 4 * MIB
        self.m.mem_write(p, packed(*item))
        self.call(120, p, p + 32)

    def run_keys(self):
        self.call(172)
        self.call(340)
        while p := self.call(320):
            k, n, v, length, flags = struct.unpack("<QQQII", self.m.mem_read(p, 32))
            yield k, n, v, bytes(self.m.mem_read(p + 32, length)), flags


def check_radix(image):
    rng = Random(81124)
    checked = 0
    for mode in (2, 4, 5):
        for size in (255, 256, 257, 1024):
            for pattern in range(4):
                q = Scratch(image, kind=mode)
                data = []
                rank = mode == 5
                base = CTRL + 40 * MIB
                ptrs = []
                end = base

                def val(pattern=pattern):
                    if pattern == 0:
                        return 0
                    if pattern == 1:
                        return rng.randint(-2, 2)
                    if pattern == 2:
                        return rng.choice([0, 257, -(1 << 63), (1 << 63) - 1])
                    return rng.randint(-(1 << 63), (1 << 63) - 1)

                for i in range(size):
                    flags = rng.randrange(4) if mode == 4 else 0
                    label = i.to_bytes(8, "little") if rank else b""
                    r = (
                        0 if rank or flags & 1 else val(),
                        val() & TOP if rank else 1,
                        val() if mode == 4 and not flags & 2 else 0,
                        label,
                        flags,
                    )
                    data.append(r)
                    ptrs.append(end)
                    raw = packed(*r)
                    q.m.mem_write(end, raw)
                    end += len(raw)
                q.m.mem_write(CTRL + 24 * MIB, words(*ptrs))
                q.m.reg_write(REGISTER[29], int(rank))
                q.m.reg_write(REGISTER[20], size)
                q.call(1264)
                batch = struct.unpack(f"<{size}Q", q.m.mem_read(q.x(9), size * 8))
                expected = sorted(data, key=(lambda r: -r[1]) if rank else key)
                for pos, item in zip(batch, expected, strict=True):
                    raw = packed(*item)
                    assert q.m.mem_read(pos, len(raw)) == raw, (mode, size, pattern, pos, item)
                checked += 1
    print(checked, "signed radix and stable count orders, including both sides of dispatch.")


def check_runs(image):
    rng = Random(5135)
    for count, cap in [(1, 7), (7, 7), (8, 7), (56, 7), (57, 7), (449, 7), (600, 3)]:
        q = Scratch(image, kind=9, capacity=cap, short=23)
        rows = [
            (i % 11, 1, i % 7, rng.choice([b"", b"x", b"\0", b"b" * 19]), i % 3) for i in range(count)
        ]
        want = Counter(rows)
        for r in rows:
            q.append(r)
        assert not q.written if count <= cap else q.written
        batch = list(q.run_keys())
        assert [key(r) for r in batch] == sorted(key(r) for r in batch)
        assert sum(r[1] for r in batch) == len(rows)
        got = Counter()
        for k, n, m, s, f in batch:
            got[k, 1, m, s, f] += n
        assert got == want and q.u64(CTRL + 96) == q.written
        assert q.read == q.u64(CTRL + 88) and q.u64(CTRL + 80) == q.peak
        del q
    print("Seven merge boundaries checked with positive short I/O and up to 200 runs.")


def check_labels(image):
    q = Scratch(image, kind=5, capacity=5, short=65521, budget=96 * MIB)
    p = CTRL - 4 * MIB
    # One full row group of fresh decoded pointers. Reuse the SAME page
    # for every label, then invalidate it before reading the measure.
    lengths = [0, 2, 7, 8, 9, 65530] + [MIB - i for i in range(28)]
    for i, n in enumerate(lengths):
        q.m.mem_write(p, struct.pack("<I", n) + bytes([i]) * n)
        q.m.reg_write(REGISTER[15], p)
        q.call(580)
    q.m.mem_write(p, b"x" * (MIB + 4))
    assert 23 * MIB < q.written <= 24 * MIB
    for i, n in enumerate(lengths):
        raw = struct.pack("<I", n) + bytes([i]) * n
        q.call(672)
        assert q.m.mem_read(q.x(1), len(raw)) == raw, i
    assert q.written <= q.read and not q.files[4]
    assert not any(q.m.mem_read(CTRL + 0x300, 32))
    assert q.u64(CTRL + 0x90) == 0 and q.u64(CTRL + 0x88) == 5
    q.call(672, fail=True)
    for kind in (1, 2, 3, 4, 5, 9):
        q = Scratch(image, kind=kind, capacity=3)
        label = b'a"bcd\n\0'
        q.m.mem_write(p, struct.pack("<I", len(label)) + label)
        q.m.reg_write(REGISTER[15], p)
        if kind in (5, 9):
            q.call(580)
            q.m.reg_write(REGISTER[15], 0)
        q.m.reg_write(REGISTER[14], 0)
        q.m.reg_write(REGISTER[16], 42)
        q.call(576)
        row = packed(0 if kind & 1 else p, 1, 42, label if kind & 1 else b"", 0)
        assert q.m.mem_read(CTRL + 40 * MIB, len(row)) == row
    print("Cross-column label staging checked across 24 MiB and page reuse.")


def check_compact(image):
    for kind, width in ((2, 8), (4, 17)):
        for n in (1, 2, 8, 9, 65, 511):
            q = Scratch(image, kind=kind, capacity=1, short=5)
            rows = [(i % 13, 1, i % 3 if kind == 4 else 0, b"", 0) for i in range(n)]
            for r in rows:
                q.append(r)
            q.call(172)
            assert q.written == (8 + width) * n
            got = set()
            for k, _, m, b, f in q.run_keys():
                got.add((k, 1, m, b, f))
            assert got == set(rows)
        for bad in ("short", "trailing", "bad-flags"):
            if kind == 2 and bad == "bad-flags":
                continue
            q = Scratch(image, kind=kind)
            q.append((1, 1, 0, b"", 0))
            q.call(172)
            target = q.files[5]
            if bad == "bad-flags":
                target[-1] = 4
            else:
                if bad == "trailing":
                    target.append(1)
                else:
                    del target[-1:]
                target[:8] = words(len(target) - 8)
                q.m.mem_write(CTRL + 0x98, words(len(target)))
            q.call(392, fail=True)
    print("Compact wire widths checked with short I/O, damaged flags and partial records.")


def check_tree(image):
    # Independently generate signed pairs. Keep every original value and
    # NULL flag so equality of the final row count cannot hide a lost key.
    rng = Random(357891)
    vals = [None, 0, -1, 1, -(1 << 63), (1 << 63) - 1]
    checked = 0
    for kind in (2, 4):
        for runs in (7, 8, 9, 13, 127, 128, 129, 255, 256, 257, 513):
            q = Scratch(image, kind=kind, capacity=3, short=11)
            q.m.mem_write(CTRL + 0xB000, words(TOP))
            want = set()
            for _ in range(3 * runs):
                value = rng.choice(vals + [rng.randint(-239, 239)])
                if kind == 2:
                    value, measure = value or 0, 0
                else:
                    measure = rng.choice(vals + [rng.randint(-239, 239)])
                r = (value or 0, 1, measure or 0, b"", (value is None) + 2 * (measure is None))
                want.add(key(r))
                q.append(r)
            initial = q.written

            def signed(v):
                return v - (1 << 64) if v >> 63 else v

            items = [key((signed(k), 1, signed(m), b, f)) for k, _, m, b, f in q.run_keys()]
            assert sorted(items) == items and set(items) == want, (kind, runs)
            assert q.u64(CTRL + 0xB000) == TOP
            # A single final batch streams without rewriting an entire result.
            assert (q.written - initial <= 8 + 3 * 17) == (runs <= 256)
            assert q.peak == q.u64(CTRL + 80) and q.peak <= q.budget
            checked += 1
    print(checked, "ordered cursor tournaments and rewrite boundaries up to 513 runs.")


def check_barrier(image):
    capacity = 64 << 8

    class Reaper(PlanMachine):
        def __init__(self, events, parent=False, fail=None):
            self.events = list(events)
            self.unmapped = []
            self.fail = fail
            super().__init__("", executable=image)
            self.map(CTRL, 2 * MIB)
            self.m.mem_write(STACK + 0x3E8, words(int(parent), CTRL + MIB, 256 * MIB))
            self.m.mem_write(STACK + 0x808, words(CTRL))
            self.m.mem_write(CTRL + 0x630, words(64 * MIB, 0, 0, 1, 2, 0, 0, 0))
            self.m.mem_write(STACK + 0x630, words(0x50000000, 0, 0x50000000))
            self.m.mem_write(CTRL + MIB + 0x298, words(CTRL + 0x10000))
            self.m.mem_write(CTRL + 0x10240, words(0x78000000))
            self.m.emu_start(pc(1120), pc(1032), count=5000)
            assert not self.events

        def syscall(self, m, interrupt, _):
            a, b, c, d = (self.x(i) for i in range(4))
            assert interrupt == 2
            if self.x(8) == 260:
                assert a == TOP and b in (0, STACK - 16) and c == d == 0
                status = self.events.pop(0)
                if b and status >= 0:
                    m.mem_write(b, struct.pack("<I", status))
                m.reg_write(REGISTER[0], (42 if status >= 0 else status) & TOP)
            elif self.x(8) == 215:
                assert not self.events
                self.unmapped.append((a, b))
                m.reg_write(REGISTER[0], (-errno.EINVAL if self.fail == len(self.unmapped) else 0) & TOP)
            else:
                assert self.x(8) == 93
                self.status = a
                m.emu_stop()

    for events in ([], [0, capacity], [capacity, 0, capacity], [-errno.EINTR, 0, -errno.EINTR]):
        drained = [*events, -errno.ECHILD]
        child = Reaper(drained)
        assert child.status == 64 and not child.unmapped
        owner = Reaper(drained, True)
        assert owner.pc == pc(1032) and owner.sp == STACK + 0x800
        assert owner.unmapped == [
            (0x78000000, 656 * MIB),
            (CTRL + MIB, 256 * MIB),
            (0x50000000, 1024 * MIB),
        ]
        assert not any(owner.m.mem_read(STACK, 0x800))
    for events in (
        [9, 0, capacity, -errno.ECHILD],
        [capacity, 2 << 8, 0, -errno.ECHILD],
        [137 << 8, -errno.EINTR, capacity, -errno.ECHILD],
        [0, -errno.EINVAL, -errno.ECHILD],
    ):
        for parent in (False, True):
            failed = Reaper(events, parent)
            assert failed.status == 2 and not failed.unmapped
    for failure in (1, 2, 3):
        bad = Reaper([-errno.ECHILD], True, failure)
        assert bad.status == 2 and len(bad.unmapped) == failure
    for cap in (1, 2):
        q = Scratch(image, kind=1, capacity=cap)
        for n in (TOP, 1):
            q.append((0, n, 0, b"a", 0))
        q.call(392, fail=True)
    print("Wait barrier, hard error precedence, mapping release and count overflow checked.")


def check_widths(image):
    # Check both sides of every doubling and the largest legal physical
    # record. A long final key can change the fan-in after earlier flushes.
    q = Scratch(image, kind=3)
    for boundary in [1 << i for i in range(16, 21)]:
        for width in (boundary - 1, boundary, boundary + 1):
            q.m.mem_write(CTRL + 0x68, words(width))
            q.call(1380)
            stride = boundary if width <= boundary else 2 * boundary
            assert q.x(13) == q.u64(CTRL + 0x70) == stride
            assert q.x(11) * stride == 16 * MIB and 8 <= q.x(11) <= 256
    for width in (65536, 65537, 1 << 20, (1 << 20) + 32):
        q = Scratch(image, kind=3, capacity=1, short=65521)
        for i in range(8):
            q.append((0, 1, 0, bytes([i]), 0))
        q.append((0, 1, 0, b"q" * (width - 32), 0))
        q.call(172)
        assert q.u64(CTRL + 0x68) == width
        prior = q.written
        q.call(392)
        assert q.answer == b"9\n"
        assert (q.written > prior) == (width > 1 << 20)
    q = Scratch(image, kind=1)
    p = CTRL - 4 * MIB
    q.m.mem_write(p, packed(0, 1, 0, b"z" * (MIB + 1), 0))
    q.call(120, p, p + 32, fail=True)
    assert not q.written
    print("Variable-width fan-in and a late maximum key verified through the one MiB guard.")


def check_finish(image):
    rng = Random(9818)
    checked = 0
    for kind in (1, 2, 3, 4, 5, 9):
        for count, limit in ((0, TOP), (1, TOP), (79, 10), (451, TOP), (85, 1)):
            q = Scratch(image, kind, capacity=3, limit=limit, short=23)
            hexmode = limit == 10
            q.m.mem_write(CTRL + 0x100C0, words(hexmode))
            labels = [None, b"", b"\0", b"x", b'he"l,\n', b"1" * 16 + b"\x01", b"\xc3\xa9", b"2" * 18]
            numbers = [None, 0, -1, 1, -(1 << 63), (1 << 63) - 1, -874, 10000]
            ref = {}
            data = {}
            for i in range(count):
                k = rng.choice(labels if kind & 1 else numbers)
                if kind & 2 and k is None:
                    continue
                m = rng.choice(numbers) if kind & 12 else 0
                if kind & 4 and (k == b"" or k == 1):
                    m = None
                group = (k, m) if kind == 9 else k
                ref.setdefault(group, [])
                if kind == 9 or m is not None:
                    ref[group].append(m)
                flags = (k is None) + 2 * (m is None)
                r = (0 if kind & 1 else k or 0, 1, m or 0, (k or b"") if kind & 1 else b"", flags)
                q.append(r)
                data[group] = r
            q.call(392)
            if kind & 2:
                expected = f"{len(ref)}\n".encode()
            else:
                lines = []

                def render(v, hexmode=hexmode):
                    if v is None:
                        return b"NULL"
                    if isinstance(v, bytes):
                        if hexmode:
                            return b"0x" + v.hex().upper().encode()
                        return b'"' + v.replace(b'"', b'""') + b'"'
                    return str(v).encode()

                for group, values in ref.items():
                    n = len(set(values)) if kind & 4 else len(values)
                    before = b",".join(map(render, reversed(group))) if kind == 9 else render(group)
                    lines.append((-n, key(data[group]), before + b"," + render(n) + b"\n"))
                expected = b"".join(line[-1] for line in sorted(lines)[:limit])
            assert q.answer == expected, (kind, count, q.answer, expected)
            assert q.written == q.u64(CTRL + 96) and q.read == q.u64(CTRL + 88)
            assert q.peak == q.u64(CTRL + 80)
            checked += 1
    print(checked, "exact finalizations checked against independent grouping and ranking.")


# Treat presentation ordering independently. Ascending group key is guaranteed on the
# signed paths. Byte and composite ties have unspecified cutoff membership.
def verify_multiset(image, rng, kind, count, span, run_size, limit, number):
    labels = [None, b"", b"NULL", b" \0 \n\r", b'"', b"\xff", b"01234567", b"\xf0" * 9]
    labels.extend(
        rng.randbytes(rng.choice((1, 2, 7, 8, 9, 15, 16, 17, 35, 43, 97))) for _ in range(span)
    )
    signed = [None, 0, 1, -1, -(1 << 63), (1 << 63) - 1, -(1 << 32), 1 << 32] + [
        rng.getrandbits(64) - (1 << 63) for _ in range(span)
    ]
    groups = {}
    members = set()
    q = Scratch(image, kind, capacity=run_size, limit=limit, short=rng.choice((None, 17, 257, 4096)))
    q.m.mem_write(CTRL + 0x100C0, words(1))
    for i in range(count):
        k = rng.choice(labels if kind & 1 else signed)
        m = rng.choice(signed) if kind in (4, 5, 9) else 0
        if (i + number) % 7 == 0 and kind in (4, 5):
            m = None
        if kind in (2, 3):
            if k is None:
                continue
            members.add(k)
        else:
            group = (m, k) if kind == 9 else (k,)
            record = groups.setdefault(group, [])
            if kind not in (4, 5) or m is not None:
                record.append(m)
        q.append(
            (
                0 if kind & 1 else k or 0,
                1,
                m or 0,
                (k or b"") if kind & 1 else b"",
                int(k is None) + 2 * int(m is None),
            )
        )
    q.call(392)
    assert q.read == q.u64(CTRL + 88) and q.written == q.u64(CTRL + 96)
    if kind in (2, 3):
        assert bytes(q.answer) == f"{len(members)}\n".encode()
    else:

        def wire(v):
            if v is None:
                return "NULL"
            if isinstance(v, bytes):
                return "0x" + v.hex().upper()
            return str(v)

        counts = {
            tuple(map(wire, k)): len(set(v)) if kind in (4, 5) else len(v) for k, v in groups.items()
        }
        result = [s.split(",") for s in q.answer.decode("ascii").splitlines()]
        assert len(result) == min(len(counts), limit)
        assert len({tuple(x[:-1]) for x in result}) == len(result)
        assert [int(x[-1]) for x in result] == sorted(counts.values(), reverse=True)[:limit]
        assert all(counts[tuple(x[:-1])] == int(x[-1]) for x in result)
        if kind == 4:
            assert [x[0] for x in result] == [
                wire(k[0])
                for k in sorted(groups, key=lambda k: (-len(set(groups[k])), k[0] is None, k[0] or 0))[
                    :limit
                ]
            ]


def check_multisets(image):
    """Vary cardinality, run size, label width and LIMIT independently of the physical sort order."""
    rng = Random(73140917)
    for i in range(240):
        scenario = (
            (1, 2, 3, 4, 5, 9)[i % 6],
            rng.choice([0, 1, 6, 123, 255, 257, 516, 789, 1024]),
            rng.choice([1, 9, 70, 256, 513]),
            rng.choice([1, 2, 3, 7, 8, 9, 17, 47, 255, 256, 257, 1048576]),
            rng.choice([TOP, 1, 2, 33, 127, 257]),
            i,
        )
        try:
            verify_multiset(image, rng, *scenario)
        except Exception:
            print("Failed multiset scenario", scenario, file=sys.stderr)
            raise
        if i % 5 == 0:
            gc.collect()  # Release Unicorn callbacks and their mappings.
    print("240 independent multiset checks including unordered ties and late LIMIT.")


def check_faults(image):
    raw = image.read_bytes()
    counts = 0
    files = {b"a": (ROOT / "examples/orders.parquet").read_bytes()}
    sql = "select region,count(distinct amount) n from t group by 1 order by 2 desc"
    expected = b'"CA",2\n"US",2\n'

    def check(fail=False, options="0/1", status=0, **kw):
        nonlocal counts
        q = stream_io.run(
            raw, files, sql=sql, direct_options=options, direct_wait=status, trace=True, **kw
        )
        assert (q.status, q.out) == ((2, b"") if fail else (0, expected)), (options, status, kw, q)
        assert q.calls["wait"] == q.calls["clone"] and q.max_fd <= 5
        counts += 1
        return q

    normal = check()
    assert normal.calls["temp"] == 2 and normal.reads > 0 and normal.writes > 0
    check(short=3)
    for op in ("read", "write", "truncate", "sync"):
        check(fault=(op, 1, -errno.EINTR))
        check(True, fault=(op, 1, -errno.EIO))
    for failure in (
        ("temp", 1, -errno.EOPNOTSUPP),
        ("temp", 2, -errno.ENOSPC),
        ("read", 2, 0),
        ("write", 2, 0),
        ("write", 3, -errno.ENOSPC),
    ):
        check(True, fault=failure)
    for offset, n in ((0, 0), (0, 7), (0, 1 << 63), (32, 1 << 22), (32, 1 << 35)):
        check(True, first_run_change=(offset, n))
    # Simulate the wait status, never a successful partial. The same SQL
    # must run again from the bound file vector without any stale counts.
    capacity = 64 << 8
    after = check(options="1", status=capacity)
    assert after.calls["clone"] == 8 and after.calls["temp"] == 2
    for failures in ((capacity, 9), (2 << 8, capacity), (11, capacity)):
        assert not check(True, options="1", status=failures).calls["temp"]
    assert not check(True, options="0", status=capacity).calls["temp"]
    print(counts, "native SQL paths emulated with replay, I/O and malformed scratch headers.")


if __name__ == "__main__":
    image = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / ".build/zeroduck-external"
    check_order(image)
    check_radix(image)
    check_runs(image)
    check_finish(image)
    check_multisets(image)
    check_labels(image)
    check_compact(image)
    check_tree(image)
    check_barrier(image)
    check_widths(image)
    check_faults(image)
