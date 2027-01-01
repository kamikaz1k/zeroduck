"""Check the text reader as a bounded delta to the audited shared layout."""

import sys
from hashlib import sha256
from pathlib import Path

import capstone
from kernel_offsets import COMPACT, ROOT, TEXT
from layout import BASE, ENTRY, WORDS, validate

# Reader PCs. Half-open regions for code islands, formerly unreferenced
# padding. The fourth numeric dispatch island follows a 108-byte constant.
ISLANDS = (
    (52, 61),
    (119, 128),
    (216, 224),
    (397, 407),
    (469, 479),
    (493, 499),
    (539, 543),
    (571, 575),
    (5915, 5936),
    (6058, 6061),
    (6342, 6349),
)
SITES = {
    836,
    *range(1447, 1452),
    *range(1454, 1459),
    *range(4273, 4299),
    4476,
    *range(4481, 4487),
    4488,
    10016,
    10057,
    10059,
    10531,
    *range(10540, 10544),
    10546,
    10560,
    11939,
}
TARGETS = {
    60: 4489,
    121: 11981,
    124: 11981,
    126: 11981,
    127: 397,
    223: 763,
    398: 11981,
    400: 11981,
    402: 11981,
    406: 216,
    474: 493,
    477: 475,
    478: 493,
    494: 763,
    497: 495,
    498: 763,
    542: 809,
    572: 808,
    574: 829,
    836: 6058,
    1447: 571,
    1449: 808,
    1450: 539,
    1454: 573,
    1456: 829,
    1457: 469,
    4277: 4284,
    4281: 4278,
    4283: 3491,
    4285: 3487,
    4287: 3487,
    4292: 4288,
    4297: 3491,
    4476: 4483,
    4481: 4487,
    4482: 52,
    5916: 10081,
    5927: 10047,
    5930: 10541,
    5931: 5934,
    5933: 10060,
    5935: 5392,
    6058: 11982,
    6060: 9115,
    6342: 10066,
    6346: 10554,
    6347: 9883,
    6348: 10107,
    10016: 10019,
    10057: 5931,
    10059: 6342,
    10531: 5915,
    10540: 5928,
    10543: 10060,
    10546: 6347,
    10560: 6347,
    11939: 119,
}


def verify(old, new):
    # No header, SQL parser, plan, join kernel or constant changes.
    assert len(new) == len(old) == 74204
    assert sha256(old).hexdigest() == COMPACT[len(old)][1]
    assert new[:BASE] == old[:BASE] and new[ENTRY:] == old[ENTRY:]
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    cs.detail = True

    def word(image, pc):
        return image[BASE + pc * 4 : BASE + pc * 4 + 4]

    def dec(image, pc):
        (ins,) = cs.disasm(word(image, pc), pc * 4)
        return ins

    def control(ins):
        return ins.group(capstone.CS_GRP_JUMP) or ins.group(capstone.CS_GRP_CALL)

    patches = {i for i in range(WORDS) if word(old, i) != word(new, i)}
    islands = {i for a, b in ISLANDS for i in range(a, b)}
    assert patches == SITES | islands and len(patches) == 147
    assert all(word(old, i) == bytes.fromhex("1f2003d5") for i in islands)
    for a, b in ISLANDS:
        if a != 571:
            prev = a - 1
            while dec(old, prev).mnemonic == "nop":
                prev -= 1
            assert dec(old, prev).mnemonic in ("b", "ret")
        assert dec(new, b - 1).mnemonic == "b"
    # Decode one word at a time to avoid stopping at embedded constant pools.
    for i in range(WORDS):
        ins = next(cs.disasm(word(old, i), i * 4), None)
        if ins and (control(ins) or ins.mnemonic == "adr"):
            assert ins.operands[-1].imm // 4 not in islands
    destinations = {}
    for pc in patches:
        ins = dec(new, pc)
        assert ins.mnemonic not in (
            "svc",
            "ret",
            "br",
            "blr",
            "brk",
            "adr",
            "adrp",
            "udf",
        )
        if control(ins):
            target = ins.operands[-1].imm
            assert 0 <= target < 4 * WORDS and not target % 4
            destinations[pc] = target // 4
    assert destinations == TARGETS
    # No change to the four checked ID loads or the input page-end check.
    for pc in (806, 827, 4474, 835):
        assert dec(old, pc).bytes == dec(new, pc).bytes
    assert dec(new, 475).op_str == "q0, q0, [x12], #0x20"
    assert dec(new, 59).op_str == "q0, [x12], #0x10"
    assert dec(new, 4488).op_str == "x1, x2, [x12], #0x20"
    # Sixteen eight-byte addresses fit after the 256-byte interning queue.
    assert dec(new, 5928).operands[1].mem.disp == 256 - 16
    assert 256 + 16 * 16 <= 512
    assert sha256(new).hexdigest() == TEXT


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    path = Path(sys.argv[1])
    verify((ROOT / ".build/zeroduck-shared").read_bytes(), path.read_bytes())
    validate(path, table=True, sql=True)
    print(
        "Text SQL, 74,204 bytes, 147 changed words, unchanged parser and join layout",
        TEXT,
    )
