"""Trace the unmodified 1024-file binder after SQL parsing with bounded Unicorn I/O."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".tools/proof-python"))
import unicorn as uc  # noqa: E402 - use the pinned project copy
from unicorn import arm64_const as arm  # noqa: E402

INPUT = ROOT / ".build/vm-input/tpch-small"
RESULTS = ROOT / "benchmarks/results/tpch"
IMAGE, SP, CTX, ARGS = 0x400000, 0x700000, 0x800000, 0xC00000
HOOK = IMAGE + 74204
RETURN = IMAGE + 0x1FFFC
R = [getattr(arm, f"UC_ARM64_REG_X{n}") for n in range(31)]


def require(test, reason):
    if not test:
        raise ValueError(reason)


def execute(code, source, key=15, token="win-v001", count=1024, cut=0):
    m = uc.Uc(uc.UC_ARCH_ARM64, uc.UC_MODE_ARM)
    m.mem_map(IMAGE, 0x20000, uc.UC_PROT_READ | uc.UC_PROT_EXEC)
    m.mem_write(IMAGE, code)
    for pos, length in ((SP - 40960, 45056), (CTX, 1 << 21), (ARGS, 0x10000)):
        m.mem_map(pos, length, uc.UC_PROT_READ | uc.UC_PROT_WRITE)
    # Synthetic binder input is the established single-term equality ABI.
    # Actual SQL and correct return paths are checked in the native guest.
    term, symbols = ARGS + 0x5000, ARGS + 0x6000
    m.mem_write(ARGS, struct.pack(f"<{count}Q", *range(count)))
    m.mem_write(CTX, struct.pack("<QQ", ARGS, count))
    m.mem_write(term, struct.pack("<4Q", term + 128, symbols + 32, term + 256, 0))
    m.mem_write(term + 128, b"l_partkey\0")
    m.mem_write(term + 256, str(key).encode() + b"\0")
    m.mem_write(term + 512, f"l_partkey:{token}:window.zdp".encode() + b"\0")
    m.mem_write(SP + 32, struct.pack("<Q", term + 512))
    m.reg_write(arm.UC_ARM64_REG_SP, SP)
    saved = {19: CTX, 21: symbols, 26: 1, 27: term, 30: RETURN}
    for reg, value in saved.items():
        m.reg_write(R[reg], value)
    reads = []
    closed = []
    with source.open("rb") as stream:

        def syscall(cpu, _, __):
            fd, dest, size, offset, call = [cpu.reg_read(R[i]) for i in (0, 1, 2, 3, 8)]
            if call == 56:  # openat
                require(
                    not size and cpu.mem_read(dest, 11) == b"window.zdp\0", "expected read-only open"
                )
                cpu.reg_write(R[0], 11)
            elif call == 57:
                require(fd == 11 and not closed, "close")
                closed.append(True)
                cpu.reg_write(R[0], 0)
            else:
                require(call == 67 and fd == 11 and not closed, "pread only")
                require(0 < size <= 32832 and SP - 40960 <= dest <= SP - size, "I/O bounds")
                reads.append([offset, size])
                stream.seek(offset)
                data = stream.read(size - int(len(reads) == cut))
                cpu.mem_write(dest, data)
                cpu.reg_write(R[0], len(data))

        m.hook_add(uc.UC_HOOK_INTR, syscall)
        m.emu_start(HOOK, RETURN, count=60000)
    require(m.reg_read(arm.UC_ARM64_REG_PC) == RETURN, "instruction budget")
    require(m.reg_read(arm.UC_ARM64_REG_SP) == SP and bool(reads) == bool(closed), "stack or fd")
    require(all(m.reg_read(R[i]) == v for i, v in saved.items()), "callee-saved registers")
    where, n = struct.unpack("<QQ", m.mem_read(CTX, 16))
    require(0 < n <= count and where in (ARGS, CTX + 0x1F0000), "published vector")
    require(where == ARGS or n <= 1024, "capacity")
    slots = list(struct.unpack(f"<{n}Q", m.mem_read(where, n * 8)))
    require(m.mem_read(ARGS, count * 8) == struct.pack(f"<{count}Q", *range(count)), "changed inputs")
    return slots, reads, where == ARGS


def check():
    code = (INPUT / "tree-local").read_bytes()
    expected = json.loads((RESULTS / "wide-proof.json").read_text())["images"]["tree-local"]
    require("sha256:" + sha256(code).hexdigest() == expected, "wrong ELF")
    info = json.loads((INPUT / "window.json").read_text())
    folder = INPUT / "window"
    index = folder / "index.zdp"
    require(sha256(index.read_bytes()).hexdigest() == info["sha256"], "wrong index")
    want = [i for i, _ in info["part_15"]]
    selected, reads, scan = execute(code, index)
    require(not scan and selected == want, "part 15 slots")
    require([n for _, n in reads] == [32832] * 4 + [8256, 8224, 32, 8 * len(want)], "path")
    for i in range(1, len(reads) + 1):
        paths, ops, scan = execute(code, index, cut=i)
        require(scan and len(ops) == i and paths == list(range(1024)), ("short read", i))
    for args in [dict(key=200001), dict(token="win-v002"), dict(count=1023), dict(count=1025)]:
        paths, ops, scan = execute(code, index, **args)
        require(scan and paths == list(range(args.get("count", 1024))), args)
        if args.get("count") == 1025:
            require(not ops, "limit should precede I/O")
    for case in folder.glob("*.bad"):
        paths, _, scan = execute(code, case)
        require(scan and paths == list(range(1024)), case)
    require(execute(code, folder / "narrow.zdp")[0] == want, "high IDs")
    slots, _, scan = execute(code, folder / "all.zdp")
    require(not scan and slots == list(range(1024)), "maximum")
    return dict(
        elf=expected,
        sample_key=15,
        selected=len(selected),
        reads=reads,
        requested_bytes=sum(n for _, n in reads),
        short_reads=len(reads),
        malformed_maps=len(list(folder.glob("*.bad"))),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    report = check()
    if args.check:
        require(report == json.loads((RESULTS / "window-reads.json").read_text()), "read trace")
    print(json.dumps(report, indent=2))
