"""Offline audit of the stream overlay, bounds, stack saves and proof identities."""

import csv
from hashlib import sha256
import json
from pathlib import Path
import re
from struct import unpack_from
import sys

from capstone import CS_ARCH_ARM64, Cs
from capstone.arm64 import ARM64_OP_IMM

ROOT = Path(__file__).resolve().parents[2]
SQL = ROOT / "engine/sql"
STREAM = SQL / "stream"
HEADER, START, WORDS = 176, 14208, 800
MIB = 1 << 20
BASE_SHA = "4de0bc974a0ce1ee0512e68441bd04331fee748b6222476e6bde294371e7d8ca"
# Positions are counted after the ELF header, including the frontend.
ENTER = {
    1153: 780,
    1507: 723,
    1639: 796,
    1649: 24,
    1991: 128,
    2001: 152,
    2100: 576,
    2192: 748,
    4693: 128,
    9121: 131,
    12180: 736,
    12181: 0,
    12205: 788,
    13380: 124,
    13764: 792,
}
RESUME = {
    23: 12182,
    31: 1581,
    37: 1652,
    47: 12220,
    125: 12754,
    126: 13381,
    159: 2033,
    160: 9113,
    218: 2114,
    577: 5560,
    679: 2192,
    693: 1520,
    698: 1788,
    759: 1520,
    776: 1512,
    786: 1154,
    790: 12206,
    794: 13765,
    798: 1640,
}
CALLS = {104: 63, 266: 56, 293: 68, 363: 67, 388: 83, 395: 46, 726: 64, 766: 64}


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def words(path):
    return bytes.fromhex(" ".join(line.partition(";")[0] for line in path.read_text().splitlines()))


def check_ranges(regions):
    capacities = {"control": 2 * MIB, "plan": 2 * MIB, "group": 112 * MIB}
    spaces = {k: [] for k in capacities}
    for r in list(csv.DictReader((SQL / "memory.csv").read_text().splitlines())):
        spaces["plan"].append((int(r["offset"]), int(r["end"])))
    for row in regions:
        start, end = int(row["offset"], 0), int(row["end"], 0)
        spaces[row["area"]].append((start, end))
    for area, entries in spaces.items():
        limit = 0
        for start, end in sorted(entries):
            check(limit <= start < end <= capacities[area], f"{area} overlap or overflow at {start}")
            limit = end


def audit(data):
    size = HEADER + 4 * (START + WORDS)
    check(len(data) == size, "image length")
    check(data[:6] == b"\x7fELF\x02\x01" and unpack_from("<HH", data, 16) == (2, 183), "ELF type")
    check(unpack_from("<Q", data, 24)[0] == 0x400000 + 48816, "entry")
    check(unpack_from("<II", data, 64) == (1, 5) and unpack_from("<QQ", data, 96) == (size, size), "RX")
    check(unpack_from("<II", data, 120) == (0x6474E551, 6), "stack")
    raw = words(SQL / "reader.hex") + words(SQL / "frontend.hex")
    check(sha256(raw).hexdigest() == BASE_SHA, "single-table image changed")
    patches = {}
    for line in (STREAM / "hooks.hex").read_text().splitlines():
        if not line.strip() or line.startswith(";"):
            continue
        word, _, position, was, *_ = line.split()
        pc = int(position)
        at = HEADER + 4 * pc
        check(pc not in patches and raw[at : at + 4].hex() == was, f"old word {pc}")
        patches[pc] = word
    check(
        set(patches) == set(ENTER) | {-20, -18, 1508, 2159, 12170, 13520, 13583, 13585, 13612, 13904},
        "unexpected overlay",
    )
    for at in range(0, len(raw), 4):
        pc = (at - HEADER) // 4
        check(data[at : at + 4].hex() == patches.get(pc, raw[at : at + 4].hex()), f"overlay {pc}")
    extra = data[len(raw) :]
    parts = bytearray()
    for name in ("manifest", "groups", "scratch", "merge", "finish", "output", "stats", "empty"):
        for line in (STREAM / (name + ".hex")).read_text().splitlines():
            if m := re.match(r"; w([0-9]+)\.", line):
                check(len(parts) == 4 * int(m[1]), f"{name} stale label {line}")
            parts.extend(bytes.fromhex(line.partition(";")[0]))
    check(parts == extra, "extension layout")
    decoder = Cs(CS_ARCH_ARM64, 0)
    decoder.detail = True
    ins = list(decoder.disasm(extra, START * 4))
    check(len(ins) == WORDS, "extension decode")

    def target(op):
        arg = op.operands[-1]
        check(arg.type == ARM64_OP_IMM and arg.imm % 4 == 0, f"transfer {op.address}")
        return arg.imm // 4

    for pc, dest in ENTER.items():
        at = HEADER + 4 * pc
        op = next(decoder.disasm(data[at : at + 4], pc * 4))
        check(target(op) == START + dest, f"incoming transfer {pc}")
    exits = {}
    syscalls = {}
    for i, op in enumerate(ins):
        if op.mnemonic in ("b", "bl", "cbz", "cbnz", "tbz", "tbnz") or op.mnemonic.startswith("b."):
            pc = target(op)
            if not START <= pc < START + WORDS:
                exits[i] = pc
            else:
                check(ins[pc - START].mnemonic != "nop", f"transfer to padding from {i}")
        check(op.mnemonic not in ("br", "blr"), f"indirect jump at {i}")
        if op.mnemonic == "svc":
            prev = ins[i - 1]
            check(prev.mnemonic == "mov" and prev.op_str.startswith("x8, #"), f"dynamic call at {i}")
            syscalls[i] = prev.operands[1].imm
    check(exits == RESUME and syscalls == CALLS, (exits, syscalls))
    # Check both register identity and SP deltas on the cold save path.
    saves = [ins[161], *ins[176:190]]
    for entry, back in zip(saves, reversed(ins[196:211]), strict=True):
        check(
            entry.mnemonic == "stp"
            and back.mnemonic == "ldp"
            and entry.op_str.endswith("[sp, #-0x10]!")
            and back.op_str.endswith("[sp], #0x10")
            and entry.op_str.split("[")[0] == back.op_str.split("[")[0],
            "register spill",
        )

    def imm(pc, reg):
        op = ins[pc]
        check(
            op.operands[-1].type == ARM64_OP_IMM and op.op_str.startswith(reg + ", "),
            f"immediate at {pc}",
        )
        return op.operands[-1].imm << op.operands[-1].shift.value

    check(imm(4, "x13") == 131072 and imm(412, "x11") == 8 and imm(456, "x5") == 65536, "limits")
    check(imm(25, "x28") == imm(193, "x28") == imm(580, "x28") == imm(751, "x28") == 2 * MIB, "context")
    check(
        imm(317, "x26") == imm(713, "x2") == imm(102, "x2") == imm(436, "x12") == 65536, "block lengths"
    )
    check(imm(167, "x5") == imm(212, "x19") == imm(540, "x19") == 17 * MIB, "occupied list")
    check(imm(313, "x2") == imm(322, "x1") == 0x20000, "write buffer")
    check(ins[192].op_str == "x28, [sp, #0x8f8]" and ins[195].op_str == "xzr, [sp, #0x470]", "frame")
    regions = list(csv.DictReader((STREAM / "memory.csv").read_text().splitlines()))
    check_ranges(regions)
    path = imm(69, "x12")
    first = imm(418, "x12")
    cursors = imm(409, "x9")
    block = imm(456, "x5")
    primary = imm(212, "x19")
    shadow = primary + imm(214, "x21")
    histogram = shadow + imm(216, "x23")
    check(
        {r["name"]: (int(r["offset"], 0), int(r["end"], 0)) for r in regions}
        == {
            "stream-settings": (0x600, 0x628),
            "counters": (0, cursors),
            "run-cursors": (cursors, cursors + 8 * 64),
            "format": (0x300, imm(689, "x10")),
            "path": (path, path + imm(71, "x15") + 1),
            "list": (imm(101, "x1"), imm(101, "x1") + block),
            "run-output": (imm(313, "x2"), imm(313, "x2") + block),
            "run-inputs": (first, first + 8 * block),
            "csv-output": (imm(619, "x25"), imm(619, "x25") + block),
            "hash-or-dense": (0, 2 * 131072 * 16),
            "null": (imm(586, "x2"), imm(586, "x2") + 16),
            "primary": (primary, primary + 131072 * 8),
            "shadow": (shadow, shadow + 131072 * 8),
            "bins": (histogram, histogram + 256 * 8),
            "row-offsets": (48 * MIB, 48 * MIB + 4 * (1 << 24)),
        },
        "memory map disagrees with instructions",
    )
    # Exercise the validator with a deliberately overlapping input block.
    bad = [{**r, "offset": "0x20000"} if r["name"] == "run-inputs" else r for r in regions]
    try:
        check_ranges(bad)
    except ValueError as exc:
        check("overlap" in str(exc), "wrong negative control")
    else:
        raise AssertionError("accepted overlapping buffers")
    reports = ROOT / "benchmarks/results/stream"
    proof = json.loads((reports / "proofs.json").read_text())
    check(proof["images"]["stream"] == "sha256:" + sha256(data).hexdigest(), "stale proof image")
    check(len(proof["local"]) >= 12 and proof["negative_control"]["verdict"] == "REFUTED", "proof set")
    for r in proof["local"]:
        code = data[r["offset"] : r["offset"] + r["bytes"]]
        check(
            r["code_sha256"] == "sha256:" + sha256(code).hexdigest()
            and r["verdict"] == "PROVED"
            and r["conditions"] == r["second_solver_agreed"],
            r["name"],
        )
    print(
        f"Stream ELF {size} bytes, {len(regions)} regions, {len(patches)} redirects/settings, {len(proof['local'])} local contracts"
    )


if __name__ == "__main__":
    audit(Path(sys.argv[1]).read_bytes())
