"""Check the exact scratch ELFs and every direct branch in the new code."""

from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from

from capstone import Cs, CS_ARCH_ARM64
from capstone.arm64 import ARM64_OP_IMM

ROOT = Path(__file__).resolve().parents[2]
HERE = ROOT / ".build/vm-input/tpch-small"
RESULTS = ROOT / "benchmarks/results/tpch"
LENGTHS = {
    "sql": 74204,
    "tree-sql": 75324,
    "tree-probe": 928,
    "tree-ids": 1312,
    "backfill64": 74572,
    "ingest64": 800,
    "tree-local": 75548,
}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check():
    images = {name: (HERE / name).read_bytes() for name in LENGTHS}
    proof = json.loads((RESULTS / "wide-proof.json").read_text())["images"]
    manifest = ""
    decoder = Cs(CS_ARCH_ARM64, 0)
    decoder.detail = True
    for name, data in images.items():
        size = LENGTHS[name]
        start = LENGTHS["sql"] if size >= LENGTHS["sql"] else 176
        require(len(data) == size and data[:6] == b"\x7fELF\x02\x01", name)
        require(unpack_from("<HH", data, 16) == (2, 183), name)
        require(unpack_from("<Q", data, 24)[0] == 0x400000 + (48816 if start > 176 else 176), name)
        require(unpack_from("<II", data, 64) == (1, 5), name)
        require(unpack_from("<QQ", data, 96) == (size, size), name)
        require(unpack_from("<II", data, 120) == (0x6474E551, 6), name)
        digest = sha256(data).hexdigest()
        if name in proof:
            require(proof[name] == "sha256:" + digest, "proof mismatch " + name)
        manifest += f"{digest}  {name}\n"
        insns = list(decoder.disasm(data[start:], start))
        require(len(insns) * 4 == size - start, name + " decode")
        # The existing backfill adapter branches back into the shared SQL
        # reader. Pin the complete list of allowed return and error targets.
        back_edges = (
            {
                18560: 13817,
                18581: 13842,
                18599: 10503,
                18601: 117,
                18611: 1285,
                18612: 4984,
                18641: 2236,
                18642: 117,
            }
            if name == "backfill64"
            else {}
        )
        for op in insns:
            if op.mnemonic in ("b", "bl", "cbz", "cbnz", "tbz", "tbnz") or op.mnemonic.startswith("b."):
                dest = op.operands[-1]
                target = back_edges.pop(op.address // 4, None)
                valid = dest.imm == target * 4 if target is not None else start <= dest.imm < size
                require(
                    dest.type == ARM64_OP_IMM and valid and dest.imm % 4 == 0,
                    (name, op.address, op.op_str),
                )
        require(not back_edges, name + " missing reader edges")
    require(manifest == (RESULTS / "images.sha256").read_text(), "binary identity")
    sql, tree = images["sql"], images["tree-sql"]
    changes = [i // 4 for i in range(0, len(sql), 4) if tree[i : i + 4] != sql[i : i + 4]]
    require(changes == [24, 26, 13808], "unrelated change to SQL")
    call = next(decoder.disasm(tree[13808 * 4 :], 13808 * 4, count=1))
    require(call.mnemonic == "bl" and call.operands[0].imm == len(sql), "binder hook")
    walk = images["tree-probe"][176 + 64 * 4 :]
    require(len(walk) == 124 * 4 and tree.endswith(walk), "different SQL walk")
    # The ID variant accepts ZDP1 in place of ZDT1 to avoid type confusion.
    ids = images["tree-ids"][176 + 64 * 4 : 176 + (64 + 124) * 4]
    require([i for i, (a, b) in enumerate(zip(ids, walk)) if a != b] == [30 * 4], "list walk")
    local = images["tree-local"]
    require(local[len(sql) + 156 * 4 : len(sql) + 280 * 4] == ids, "different SQL list walk")
    # Two count checks bracket parsing. A stale limit at either site silently
    # disables selection on large windows even if the final sum looks right.
    for number, expected in ((6, "3ffd0ff1"), (83, "3f0110f1"), (94, "020880d2")):
        start = len(sql) + number * 4
        require(local[start : start + 4].hex() == expected, "window bound")
    print("Seven exact images, ELF layouts, direct branches, binder hooks and shared walks checked")


if __name__ == "__main__":
    check()
