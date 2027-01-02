"""Inspect the packed external SQL reader and the seams with its pinned parent."""

import csv
import re
import sys
from hashlib import sha256
from pathlib import Path
from struct import iter_unpack, unpack_from

import capstone as cs
from adaptive_layout import A, B, R, S, changed
from kernel_offsets import (
    ADAPTIVE,
    ADAPTIVE_SIZE,
    EXTERNAL,
    EXTERNAL_SIZE,
    ROOT,
    Kernel,
)
from layout import validate

X = 19804
MIB = 1 << 20
DIR = ROOT / "engine/sql/external"
FILES = [
    "order",
    "runs",
    "merge",
    "finish",
    "input",
    "labels",
    "scan",
    "start",
    "fixed",
    "radix",
    "tree",
]
CONTROL_SITES = {
    "bytes": {5704},
    "canonical": {11130, 11131},
    "pairs": {11091, 6047},
    "rank": {11868, 11871},
    "union": {3097},
}
# Absolute image sites below X use the original source's section offsets.
ENTRY = {
    R + i: X + j
    for i, j in {
        5395: 748,
        10009: 756,
        11936: 761,
        11466: 766,
        5829: 772,
        6080: 812,
        8306: 824,
        4675: 848,
        4979: 852,
        1191: 928,
        6456: 1072,
        2100: 1080,
        9006: 1096,
        11040: 1100,
        10987: 1104,
        8919: 1116,
        5858: 1120,
        6005: 1120,
        8009: 1120,
        11097: 1120,
        11429: 1144,
    }.items()
}
ENTRY.update(
    {
        S + 1634: X + 960,
        B + 372: X + 988,
        B + 377: X + 996,
        B + 380: X + 1004,
        S + 1645: X + 1012,
        A + 76: X + 1108,
        A + 32: X + 1112,
        R + 11824: R + 11429,
        R + 11827: R + 11429,
    }
)
EXITS = {
    X + i: R + j
    for i, j in {
        490: 1520,
        503: 1520,
        510: 1788,
        527: 1788,
        750: 5676,
        752: 5529,
        759: 10010,
        760: 10037,
        764: 11937,
        765: 11981,
        769: 11467,
        770: 5236,
        775: 5830,
        785: 525,
        810: 525,
        815: 6081,
        826: 8415,
        845: 525,
        851: 4676,
        855: 4980,
        927: 525,
        931: 1192,
        957: 525,
        1014: 888,
        1068: 888,
        1077: 6664,
        1098: 9155,
        1099: 9032,
        1103: 11041,
        1106: 10988,
        1118: 8926,
        1132: 73,
        1280: 2114,
    }.items()
}
EXITS.update(
    {
        X + i: A + j
        for i, j in {
            0: 47,
            1: 256,
            2: 304,
            3: 320,
            4: 336,
            5: 352,
            6: 384,
            7: 276,
            478: 720,
            481: 720,
            492: 723,
            984: 6,
            1009: 48,
            1082: 96,
            1111: 77,
            1115: 37,
            1143: 35,
        }.items()
    }
)
EXITS.update({X + i: B + j for i, j in {991: 373, 999: 378, 1000: 382, 1011: 381, 1028: 382}.items()})


def literal_tail():
    buf = bytearray()
    for name in FILES:
        for line in (DIR / (name + ".hex")).read_text().splitlines():
            data, _, comment = line.partition(";")
            label = re.match(r" x(\d+)\.", comment)
            if label:
                assert len(buf) == 4 * int(label[1]), line
            buf.extend(bytes.fromhex(data))
    return buf


def layout(number, op):
    # Map half-open intervals back to instruction immediates. The sort winds
    # down before formatting. No page pointer is used as a persistent key.
    def n(i):
        return number(X + i)

    assert n(1060) == n(1022) == 1 << 20
    assert n(1452) == n(269) == n(637) == MIB
    assert n(129) == n(218) == n(369) == 32
    assert n(1046) == 256 * MIB and n(1047) == 3 and n(1048) == 0x22
    assert n(1204) == 8 and n(1206) == 17 and n(1237) == 3
    assert n(142) == n(469) == n(1284) == 40 * MIB
    assert n(136) == 2 * n(1286) == 64 * MIB and n(1286) == 32 * n(1060)
    assert n(145) == n(1273) == n(497) == n(484) == 24 * MIB
    assert n(1275) == 8 * n(1060) and n(1277) == 4096
    assert n(219) == 131072 and n(223) == 65536
    assert n(290) == n(678) == n(693) == 2 * MIB and n(364) == 18 * MIB
    assert n(875) == n(932) == 128 * MIB and n(862) == 16 * MIB and n(871) == 48 * MIB
    assert n(281) == n(1396) == 8192 and n(1228) == 16384 and n(1400) == 40960
    assert n(1380) == 256 and n(1381) == n(1216) == 65536 and n(1398) == 8 * 64
    assert n(640) == 104 * MIB and n(644) == 24 * MIB
    assert n(1155) == 8 and [n(i) // MIB for i in (1160, 1171, 1174, 1178, 1180)] == [
        656,
        520,
        1024,
        1284,
        1024,
    ]
    assert n(1074) == 0x3E0 and n(1075) == 0x3E8 and n(594) == n(1074) + 11 * 16
    assert n(1100) == 0x3F0 and n(1101) == 0x3F8
    assert [n(i) for i in (983, 960, 1054, 1027)] == [0x650, 0x658, 0x660, 0x668]
    assert all(
        int(r["end"]) <= 0x650 or int(r["offset"]) >= 0x670
        for r in csv.DictReader((DIR.parent / "memory.csv").read_text().splitlines())
    )
    count = n(1380)
    bound = MIB + 32
    used = dict(
        control=(0, 0x320),
        bins=(n(1277), 256 * 8),
        cursors=(n(281), count * 64),
        heads=(n(281) + n(1228), 64 * count),
        tree=(n(1400), count * 2 * 8),
        drain=(n(219), n(223) + bound),
        reads=(n(290), count * n(1381)),
        pinned=(n(364), bound),
        reverse=(n(1288), 2 * MIB + 96),
        primary=(n(145), n(1275)),
        secondary=(n(145) + n(1275), n(1275)),
        records=(n(142), n(136)),
        labels=(n(640), n(644)),
        keys=(n(875), n(862) * 8),
    )
    spec = list(csv.DictReader((DIR / "memory.csv").read_text().splitlines()))
    assert list(used) == [row["region"] for row in spec]
    previous = 0
    for row in spec:
        lo, end = int(row["offset"]), int(row["end"])
        start, width = used[row["region"]]
        assert previous <= lo == start and start + width <= end <= n(1046), row
        previous = end
    assert previous == n(1046) and n(497) == used["primary"][0]
    assert n(1381) * count == 16 * MIB and n(1381) * 32 >= bound
    for start, end in (([576, *range(584, 594)], 631), (range(120, 126), 168)):
        for i, site in enumerate(start):
            first, last = op(X + site), op(X + end - 1 - i)
            assert (first.mnemonic, last.mnemonic) == ("stp", "ldp")
            assert first.op_str.endswith("[sp, #-0x10]!") and last.op_str.endswith("[sp], #0x10")
            assert first.op_str.split("[")[0] == last.op_str.split("[")[0]
    assert op(X + 580).op_str == op(X + 576).op_str


def verify(image, controls=None):
    raw = image.read_bytes()
    assert len(raw) == EXTERNAL_SIZE == (X + 1460) * 4 and sha256(raw).hexdigest() == EXTERNAL
    assert unpack_from("<QQ", raw, 96) == (len(raw), len(raw))
    assert Kernel(image).offset(6621) == X * 4
    parent = (ROOT / ".build/zeroduck-adaptive").read_bytes()
    assert len(parent) == X * 4 == ADAPTIVE_SIZE and sha256(parent).hexdigest() == ADAPTIVE
    assert changed(parent, raw[: X * 4]) == {24, 26, *ENTRY}
    assert raw[X * 4 :] == literal_tail()
    assert raw[4 * (X + 572) : 4 * (X + 576)] == b"0123456789ABCDEF"
    digits = list(iter_unpack("<BBBB", raw[4 * (X + 1360) : 4 * (X + 1378)]))

    def signed(offset):
        return [(offset + i, 255, 128 if i == 7 else 0, 0) for i in range(8)]

    assert digits == signed(16) + [(28, 2, 0, 0)] + signed(0) + [(28, 1, 0, 0)]
    data = {X + i for i in (*range(572, 576), *range(1360, 1378))}
    decoder = cs.Cs(cs.CS_ARCH_ARM64, 0)
    decoder.detail = True

    def op(pc):
        (ins,) = decoder.disasm(raw[4 * pc : 4 * pc + 4], 4 * pc)
        return ins

    def number(pc):
        arg = op(pc).operands[-1]
        if arg.type == cs.CS_OP_MEM:
            return arg.mem.disp
        assert arg.type == cs.CS_OP_IMM, pc
        return arg.imm << arg.shift.value

    outside, syscalls, loads, returns = {}, {}, {}, set()
    for pc in (set(range(X, len(raw) // 4)) - data) | set(ENTRY):
        ins = op(pc)
        assert ins.mnemonic not in ("br", "blr", "brk", "udf", "adrp")
        if ins.group(cs.CS_GRP_JUMP) or ins.mnemonic == "bl":
            assert number(pc) % 4 == 0
            target = number(pc) // 4
            assert (
                44 <= target < len(raw) // 4 and target not in data and op(target).mnemonic != "nop"
            ), (pc, target)
            if pc < X or target < X:
                outside[pc] = target
        if ins.mnemonic == "svc":
            assert op(pc - 1).mnemonic == "mov" and op(pc - 1).op_str.startswith("x8, #")
            syscalls[pc - X] = number(pc - 1)
        if ins.mnemonic in ("adr", "ldr") and ins.operands[1].type == cs.CS_OP_IMM:
            loads[pc - X] = number(pc)
        if ins.mnemonic == "ret":
            returns.add(pc - X)
    assert outside == ENTRY | EXITS, outside.items() ^ (ENTRY | EXITS).items()
    assert syscalls == {495: 93, 739: 46, 1052: 222, 1126: 260, 1194: 215}
    assert loads == {557: 4 * (X + 572), 1064: 4 * (A + 144), 1290: 4 * (X + 1360)}
    assert returns == {
        22,
        71,
        119,
        168,
        210,
        227,
        277,
        279,
        319,
        338,
        390,
        458,
        556,
        571,
        631,
        667,
        746,
        992,
        1196,
        1241,
        1243,
        1283,
        1356,
        1390,
        1459,
    }
    assert op(R + 11428).mnemonic == "b"
    assert op(X + 1425).op_str == "x17, x18, [x11]"
    assert op(X + 1439).op_str == "x17, [x12, x14, lsl #3]"
    layout(number, op)
    validate(image, table=True, sql=True, external=True)
    if controls:
        assert {f.stem for f in (DIR / "controls").glob("*.hex")} == set(CONTROL_SITES)
        for name, sites in CONTROL_SITES.items():
            assert changed((controls / name).read_bytes(), raw) == sites, name


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(Path(sys.argv[1]), Path(sys.argv[2]) if len(sys.argv) > 2 else None)
    print(
        f"External SQL, {EXTERNAL_SIZE:,} bytes. Verified transfers, layout, wire widths and cursor bounds."
    )
