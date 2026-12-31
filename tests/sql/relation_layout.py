"""Bind the peer operators to reviewed byte ranges and immutable source overlays."""

from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from sys import argv

from capstone import CS_ARCH_ARM64, CS_GRP_CALL, CS_GRP_JUMP, Cs
from capstone.arm64_const import ARM64_OP_IMM


def image(name, sha):
    raw = (Path(argv[1]) / name).read_bytes()
    assert sha256(raw).hexdigest() == sha
    assert raw[:7] == b"\x7fELF\x02\x01\x01"
    entry = 0x40BEB0 if name == "ordered" else 0x4000B0
    assert unpack_from("<HHIQQ", raw, 16) == (2, 183, 1, entry, 64)
    assert unpack_from("<II6Q", raw, 64) == (
        1,
        5,
        0,
        0x400000,
        0x400000,
        len(raw),
        len(raw),
        4096,
    )
    assert unpack_from("<II6Q", raw, 120) == (0x6474E551, 6, 0, 0, 0, 0, 0, 16)
    return raw


def jumps(raw, start, stop):
    ds = Cs(CS_ARCH_ARM64, 0)
    ds.detail = True
    code = list(ds.disasm(raw[start:stop], start))
    assert len(code) * 4 == stop - start
    for op in code:
        assert op.size == 4
        if op.group(CS_GRP_JUMP) or op.group(CS_GRP_CALL):
            dst = op.operands[-1]
            assert (
                dst.type == ARM64_OP_IMM and 176 <= dst.imm < stop and dst.imm % 4 == 0
            )
    return code


rel = image(
    "relations", "2a76b1dfd4d81ce9e25f601cf6327eb3773185c294730deeb3168d187ec7f043"
)
end = 176 + 4 * 956
code = jumps(rel, 176, end)
assert [i for i, w in enumerate(code) if w.mnemonic == "svc"] == [4, 18, 51, 62, 67]
assert [w.operands[-1].imm for w in code if w.mnemonic == "adr"] == [end, end + 128]
assert rel[end : end + 6] == b"SELECT" and rel[-2:] == b"\0\0"
assert len(rel) == end + 656
for pc, target in (
    (411, 860),
    (478, 870),
    (861, 916),
    (863, 447),
    (865, 412),
    (867, 412),
    (868, 447),
    (872, 479),
    (874, 482),
    (793, 876),
    (808, 880),
    (878, 794),
    (881, 888),
    (883, 900),
    (885, 798),
    (886, 852),
    (888, 896),
    (891, 798),
    (893, 852),
    (895, 798),
    (897, 798),
    (898, 852),
    (901, 798),
    (903, 852),
    (905, 798),
    (42, 908),
    (409, 914),
    (487, 924),
    (494, 936),
    (801, 944),
    (910, 45),
    (913, 45),
    (914, 447),
    (915, 672),
    (917, 920),
    (919, 447),
    (921, 447),
    (922, 412),
    (926, 524),
    (930, 523),
    (934, 468),
    (938, 517),
    (943, 517),
    (945, 948),
    (947, 802),
    (949, 798),
    (951, 852),
    (954, 852),
    (955, 798),
):
    assert code[pc].operands[-1].imm == 176 + 4 * target
assert rel[end : end + 128].split(b"\0")[:21][-3:] == [b"U", b"VALUE_COUNT", b"DESC"]
productions = [line for line in rel[end + 128 :].split(b"\0") if line]
assert [line[0] for line in productions] == list(range(1, 16))
for prod in productions:
    assert prod[1:].count(b"\x16") == (prod[0] >= 4)
    assert prod[1:].count(b"\x04") == 1 + (prod[0] >= 4 and prod[0] not in (5, 7))
external = image(
    "external", "eaa8aa783c05e6082bebcd062b732c4e5a2f387905517b2f6119392d713eec2e"
)
assert len(external) == 176 + 4 * 900
ops = jumps(external, 176, len(external))
assert [i for i, op in enumerate(ops) if op.mnemonic == "svc"] == [4, 18, 51, 62, 67]
assert not any(w.mnemonic == "adr" for w in ops)
assert [i for i in range(672) if code[i].bytes != ops[i].bytes] == [
    7, 31, 42, 314, 315, 316, 331, 374, 375, 409, 411, 478, 487, 494, 496
]
for pc, target in {
    315: 736, 316: 320, 331: 740, 375: 744, 409: 447, 411: 672,
    478: 684, 487: 704, 494: 716, 673: 692, 675: 447, 677: 412, 679: 412,
    680: 447, 686: 479, 688: 482, 693: 447, 695: 698, 697: 447, 699: 447,
    700: 412, 706: 524, 712: 468, 713: 728, 718: 517, 721: 64, 727: 517,
    730: 64, 732: 468, 737: 324, 738: 320, 739: 317, 741: 332, 742: 384,
    743: 332, 745: 60, 746: 380, 747: 377, 496: 748,
    749: 60, 751: 60, 757: 60, 758: 872, 761: 60, 768: 789, 771: 60, 775: 60,
    778: 564, 780: 60, 781: 786, 788: 768, 790: 60, 792: 800, 794: 844,
    796: 793, 800: 892, 807: 820, 809: 60, 811: 816, 815: 820, 818: 844,
    819: 804, 820: 880, 826: 800, 827: 839, 830: 64, 836: 517, 841: 64, 843: 800,
    850: 868, 854: 862, 858: 862, 863: 868, 867: 870, 871: 848,
    873: 60, 874: 876, 875: 60, 876: 878, 878: 760, 882: 800, 887: 524,
    890: 800, 892: 828, 894: 898, 897: 460, 899: 512,
}.items():
    assert ops[pc].operands[-1].imm == 176 + 4 * target, pc
assert ops[7].operands[-1].imm == 512 << 20
assert ops[42].operands[-1].imm == 131072
assert ops[760].operands[-1].imm == 1152
assert ops[762].op_str == 'x25, x27, #0x10, lsl #12'
assert ops[783].op_str == 'x6, x25, x26, lsl #4'
assert ops[825].op_str == ops[711].op_str
assert ops[864].op_str == 'x9, x10, [x6]'
assert ops[708].op_str == "x2, x3, [x6]"
assert ops[709].operands[-1].imm == 16
assert ops[711].op_str == "x28, #0x10, lsl #12"
print("External merge layout verified. 128 KiB workspace, 1,152 streams, 512 MiB file limit.")
ordered = image(
    "ordered", "6ca031326dedfbbf929cf9c4146cc3e0bd2700145c8865ede7a1bd4b05567ae8"
)
gather = (Path(argv[2]) / "gather").read_bytes()
assert (
    sha256(gather).hexdigest()
    == "f190744074f0c417c89bf61b0bb8d846dfee3342903477de6f56bdb76fe39da5"
)
diff = [
    j
    for j in range(len(gather) // 4)
    if ordered[4 * j : 4 * j + 4] != gather[4 * j : 4 * j + 4]
]
assert diff == [24, 26, 14831, 14873, 14906, 14920] and len(ordered) - len(gather) == 80
tail = jumps(ordered, len(gather), len(ordered))
assert not any(i.mnemonic == "svc" for i in tail)
for word, target in (
    (14873, 15184),
    (14906, 15196),
    (14920, 14930),
    (15192, 14892),
    (15200, 14892),
    (15201, 14972),
    (15202, 14892),
):
    ds = Cs(CS_ARCH_ARM64, 0)
    ds.detail = True
    (op,) = ds.disasm(ordered[word * 4 : word * 4 + 4], word * 4)
    assert op.group(CS_GRP_JUMP) and op.operands[-1].type == ARM64_OP_IMM
    assert op.operands[-1].imm == 4 * target
print(
    "S18 layout verified. 956 instructions, 656 bytes of grammar data, bounded ordered overlay +80 bytes."
)
