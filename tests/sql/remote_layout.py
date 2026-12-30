"""Static audit of the two remote overlays, in addition to the base layout check."""

import json
import sys
from hashlib import sha256
from pathlib import Path
from struct import unpack_from

from capstone import CS_ARCH_ARM64, Cs
from capstone.arm64 import ARM64_OP_IMM
from stream_layout import check, words

ROOT = Path(__file__).resolve().parents[2]
REMOTE = ROOT / "engine/sql/remote"
BASE = ROOT / ".build/zeroduck-stream"
REPORT = ROOT / "benchmarks/results/remote_stream"
BASE_PIN = "c89e1968a6212250c6bc318fa65f87fb22bdaeffcf0b0c1dc909fd59b4c33f33"
START = 14208


def audit(folder):
    base = BASE.read_bytes()
    check(sha256(base).hexdigest() == BASE_PIN, "base changed")
    proofs = json.loads((REPORT / "proofs.json").read_text())
    for name, tag, n, begin in [("reader", "stream", 60288, 14208), ("plan", "planner", 62192, 15008)]:
        data = (folder / name).read_bytes()
        check(
            len(data) == n and data[:96] == base[:96] and data[112:176] == base[112:176],
            "entry point or load layout",
        )
        check(unpack_from("<QQ", data, 96) == (n, n), "image size")
        expected = bytearray(base)
        if name == "plan":
            for part in ("bind", "plan", "ranges", "empty"):
                expected.extend(words(ROOT / f"engine/index/native-{part}.hex"))
        expected.extend(words(REMOTE / f"{name}.hex"))
        touched = set()
        for line in (REMOTE / f"{name}.patch").read_text().splitlines():
            if not line or line.startswith(";"):
                continue
            new, _, pos, old, *_ = line.split()
            start = 4 * int(pos)
            check(start not in touched and expected[start : start + 4].hex() == old, "unexpected patch")
            touched.add(start)
            expected[start : start + 4] = bytes.fromhex(new)
        check(expected == data, "packed bytes or base changed")
        check("sha256:" + sha256(data).hexdigest() == proofs["images"][tag], "proof pin changed")
        decoder = Cs(CS_ARCH_ARM64, 0)
        decoder.detail = True

        def ins(pc):
            start = 176 + 4 * (pc + begin)
            return next(decoder.disasm(data[start : start + 4], pc * 4))

        def branch(pc, op, target):
            i = ins(pc)
            check(
                i.mnemonic == op
                and i.operands[-1].type == ARM64_OP_IMM
                and i.operands[-1].imm == target * 4,
                (name, pc, op, target),
            )

        if name == "reader":
            for pc, op, target in [
                (14, "b", 19),
                (26, "b", 800),
                (802, "b.mi", 47),
                (806, "bl", 723),
                (807, "bl", 68),
                (810, "b.ne", 31),
                (812, "bl", 48),
                (815, "b.ne", 47),
                (816, "b", 32),
            ]:
                branch(pc, op, target)
            check(
                ins(800).op_str == ins(803).op_str == ins(813).op_str == "x9, [x28, #0x38]", "serial offset"
            )
            check(ins(804).op_str == "x1, x28, #0x38" and ins(805).op_str == "x2, #8", "ACK extent")
        else:
            for pc, op, target in [
                (2, "cbnz", 464),
                (14, "b", 472),
                (198, "cbnz", 480),
                (222, "b", 223),
                (368, "b.mi", 104),
                (465, "b.ne", 104),
                (467, "cbnz", 104),
                (468, "b", 7),
                (474, "b", 15),
                (476, "b", 40),
                (481, "b.eq", 199),
                (483, "b.eq", 199),
                (484, "b", 212),
            ]:
                branch(pc, op, target)
            check(ins(367).op_str == "x10, #0" and ins(413).op_str == "x16, x10, #1", "wide file ID")
            # Separate input and output windows in the 2 MiB SQL arena.
            check(16384 * 40 <= 1 << 20 and (1 << 20) + 16384 * 24 <= 2 << 20, "frame overlap")
            check(ins(358).op_str == "x4, x19, #0x100, lsl #12", "range output origin")
            # The last file ordinal and transfer balances must survive
            # both selection loops. No new directory frame resets a budget.
            for pc in [*range(224, 247), *range(252, 282)]:
                i = ins(pc)
                modified = {i.reg_name(r) for r in i.regs_access()[1]}
                check(
                    not modified.intersection({"x16", "x25", "x26", "x27", "w16", "w25", "w26", "w27"}),
                    "selection clobber",
                )
        contracts = [p for p in proofs["local"] if p["image"] == tag]
        check(len(contracts) == (13 if tag == "stream" else 11), "missing local proofs")
        for r in contracts:
            code = data[r["offset"] : r["offset"] + r["bytes"]]
            check(
                "sha256:" + sha256(code).hexdigest() == r["code_sha256"]
                and r["verdict"] == "PROVED"
                and r["conditions"] == r["second_solver_agreed"],
                "proof mismatch",
            )
        print(name, n, "bytes,", len(touched), "fixed changes,", len(contracts), "proved contracts")
    check(proofs["negative_control"]["verdict"] == "REFUTED", "missing counterexample")


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
