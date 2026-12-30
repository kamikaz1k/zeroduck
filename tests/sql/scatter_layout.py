"""Audit both literal overlays against the checked stream reader and proof receipts."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from capstone import CS_ARCH_ARM64, Cs
from capstone.arm64 import ARM64_OP_IMM
from remote_layout import BASE, BASE_PIN, ROOT, START
from stream_layout import check, words

SRC = ROOT / "engine/sql/scatter"
PROOFS = ROOT / "benchmarks/results/scatter/proofs.json"
# All departures from the stream reader, and every branch in both extensions.
BRANCHES = {
    "partial": {
        577: ("cbz", 800),
        621: ("b", 816),
        654: ("b", 828),
        668: ("b", 678),
        804: ("cbnz", 806),
        812: ("bl", 723),
        813: ("b", 748),
        817: ("cbz", 819),
        824: ("b", 640),
        832: ("b.lo", 640),
        833: ("bl", 720),
        834: ("b", 640),
    },
    "gather": {
        29: ("b.eq", 800),
        158: ("b", 896),
        803: ("b.ne", 900),
        810: ("cbnz", 900),
        812: ("bl", 904),
        813: ("cbz", 884),
        815: ("b.mi", 900),
        817: ("b.ne", 900),
        819: ("bl", 904),
        820: ("cbnz", 844),
        822: ("b.ne", 900),
        823: ("cbnz", 900),
        825: ("b.ne", 900),
        826: ("bl", 904),
        828: ("b.hi", 900),
        830: ("b.hs", 900),
        832: ("b.hs", 900),
        834: ("bl", 904),
        835: ("cbnz", 840),
        837: ("cbnz", 900),
        842: ("b.vs", 900),
        843: ("b", 812),
        845: ("b.ne", 900),
        847: ("b.lo", 900),
        850: ("b.ne", 900),
        853: ("b.ne", 900),
        854: ("bl", 904),
        855: ("cbnz", 900),
        860: ("b.hs", 900),
        862: ("bl", 904),
        864: ("cbnz", 900),
        865: ("cbz", 812),
        867: ("b", 872),
        869: ("b.eq", 812),
        872: ("bl", 904),
        873: ("cbz", 900),
        875: ("b.eq", 878),
        877: ("b.le", 900),
        881: ("b", 134),
        885: ("b.ne", 900),
        887: ("cbnz", 32),
        894: ("b", 32),
        897: ("b.ne", 900),
        898: ("b", 868),
        900: ("b", 47),
        907: ("b.lo", 912),
        917: ("b.ne", 924),
        918: ("bl", 100),
        919: ("cbz", 900),
        922: ("b", 924),
        927: ("b.lo", 916),
    },
}


def audit(folder):
    base = BASE.read_bytes()
    check(sha256(base).hexdigest() == BASE_PIN, "unreviewed base")
    proofs = json.loads(PROOFS.read_text())
    check(proofs["negative_control"]["verdict"] == "REFUTED", "missing negative control")
    for name, size, contracts in (("partial", 60352, 6), ("gather", 60736, 13)):
        data = (folder / name).read_bytes()
        check(len(data) == size and unpack_from("<QQ", data, 96) == (size, size), "ELF load size")
        expect = bytearray(base + words(SRC / (name + ".hex")))
        changed = set()
        for line in (SRC / (name + ".patch")).read_text().splitlines():
            if not line or line.startswith(";"):
                continue
            word, _, position, old, *_ = line.split()
            i = int(position) * 4
            check(i not in changed and expect[i : i + 4].hex() == old, "unexpected patch")
            changed.add(i)
            expect[i : i + 4] = bytes.fromhex(word)
        check(
            data == expect and data[:96] == base[:96] and data[112:176] == base[112:176],
            "modified layout or extra bytes",
        )
        check("sha256:" + sha256(data).hexdigest() == proofs["images"][name], "wrong executable")
        decoder = Cs(CS_ARCH_ARM64, 0)
        decoder.detail = True

        # SP+0x630 stays NULL. Reuse the no-byte-group path, including its
        # original type guards. Do not shrink a mapping under byte operations.
        def instruction(pc, decoder=decoder, data=data):
            place = 176 + pc * 4
            return next(decoder.disasm(data[place : place + 4], pc * 4))

        check(instruction(5336).op_str == "xzr, [sp, #0x630]", "byte arena initialization")
        for pc, op, target in (
            (5337, "b", 6684),
            (6687, "b", 5338),
            (5338, "b", 5351),
            (5351, "b", 4877),
            (6700, "cbz", 4886),
            (13585, "b.eq", 13448),
        ):
            inst = instruction(pc)
            check(inst.mnemonic == op and inst.operands[-1].imm == 4 * target, "byte grouping path")
        code = data[176 + 4 * START :]
        ops = list(decoder.disasm(code, 0))
        check(len(ops) * 4 == len(code), "undecodable instruction")
        branches = {}
        for pc in range(800, len(ops)):
            inst = ops[pc]
            if inst.mnemonic.startswith(("b", "tb", "cb")):
                check(pc in BRANCHES[name], "unreviewed branch")
        for pc in BRANCHES[name]:
            inst = ops[pc]
            dest = inst.operands[-1]
            check(dest.type == ARM64_OP_IMM and dest.imm % 4 == 0, "bad branch")
            branches[pc] = inst.mnemonic, dest.imm // 4
        check(branches == BRANCHES[name], "unreviewed branch target")
        # Reuse the control page for one 48-byte header or one split pair.
        # The stats/format area ends below +1024 and paths begin at +4096.
        check(1024 + 48 <= 4096 and 65536 % 16 == 48 % 16 == 0, "scratch overlap")
        if name == "partial":
            check(ops[579].mnemonic == "mov" and ops[579].op_str == "x0, #0", "local top-K")
            check(
                ops[807].op_str == "x1, x28, #0x400" and ops[811].op_str == "x2, #0x30", "header buffer"
            )
            check(ops[831].op_str == "x26, #0x10, lsl #12", "worker output extent")
        else:
            check(
                ops[913].op_str == "x12, x28, #0x400" and ops[915].op_str == "x13, x12, #0x10",
                "split reader extent",
            )
            check(ops[880].op_str == "x17, #2" and ops[896].op_str == "x17, #2", "group continuation")
        proved = [r for r in proofs["local"] if r["image"] == name]
        check(len(proved) == len({r["name"] for r in proved}) == contracts, "missing contract")
        for r in proved:
            frag = data[r["offset"] : r["offset"] + r["bytes"]]
            check(
                "sha256:" + sha256(frag).hexdigest() == r["code_sha256"]
                and r["verdict"] == "PROVED"
                and r["conditions"] == r["second_solver_agreed"],
                "receipt mismatch",
            )
        print(name, size, "bytes,", len(branches), "branches,", contracts, "proved contracts")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
