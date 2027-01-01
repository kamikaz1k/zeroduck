"""Audit only. No code generation and no claim of whole-program proof."""

import re
import subprocess
import sys
from pathlib import Path
from struct import unpack_from

from capstone import CS_ARCH_ARM64, CS_GRP_CALL, CS_GRP_JUMP, Cs
from capstone.arm64_const import ARM64_OP_IMM
from qa_native import verify

if not __debug__:
    raise RuntimeError("assertions required")
base = Path(sys.argv[1])
verify(base)
arm = Cs(CS_ARCH_ARM64, 0)
arm.detail = True


def body(src):
    return bytes.fromhex(" ".join(line.split(";", 1)[0] for line in src.splitlines()))


# Reader instruction numbers, exclusive end, executor instruction number.
DECODER = ((3176, 3762, 2588), (3766, 4010, 3178), (4623, 4635, 3422),
           (4068, 4196, 3434), (4259, 4332, 3562))
INLINE = set(range(3516, 3528)) | set(range(3712, 3746))
RELOCATE = {i: at + i - lo for lo, hi, at in DECODER for i in range(lo, hi)}


def check_decoder(words, code):
    """Every constant, register and control transfer comes from the direct reader."""
    original = body(subprocess.check_output(["bash", "engine/sql/join/source.sh", "--text"], text=True))[176:]
    locations = {**RELOCATE, 73: 16}  # bad input goes to exit(2)
    assert len(set(RELOCATE.values())) == len(RELOCATE) == 1043
    for src, dst in RELOCATE.items():
        a, b = original[4 * src:4 * src + 4], words[4 * dst:4 * dst + 4]
        if src in INLINE:
            assert a == b and dst not in code
            continue
        (before,) = arm.disasm(a, src * 4)
        after = code[dst]
        if before.group(CS_GRP_CALL) or before.group(CS_GRP_JUMP) or before.mnemonic == "adr":
            assert before.mnemonic == after.mnemonic
            assert before.op_str.rsplit("#", 1)[0] == after.op_str.rsplit("#", 1)[0]
            target = before.operands[-1].imm
            assert target % 4 == 0 and after.operands[-1].imm == 4 * locations[target // 4], (src, dst, before, after)
        else:
            assert a == b
        if before.mnemonic not in ("b", "ret"):
            assert RELOCATE[src + 1] == dst + 1 and dst + 1 in code
    # Decoder inputs must pass the width, input extent and heap bounds checks.
    assert code[501].op_str == "x4, #2" and code[502].mnemonic == "b.hi"
    assert code[508].operands[0].imm == 440 * 4
    assert code[513].operands[0].imm == 432 * 4
    assert code[515].mnemonic == "bl" and code[515].operands[0].imm == 3174 * 4
    assert code[3174].op_str == "x4, #1" and code[3175].mnemonic == "b.ne"
    assert code[3175].operands[0].imm == 2588 * 4
    assert code[3176].mnemonic == "b" and code[3176].operands[0].imm == 170 * 4


def check_keys(code):
    """Pin the arena layout, slot widths and nonlocal representation changes."""
    mib = 1 << 20
    codes = code[593].operands[1].imm
    labels = code[3692].operands[1].imm
    buckets = code[3690].operands[1].imm
    memo = code[3643].operands[1].imm
    assert code[596].operands[1].imm == codes == 105 * mib
    assert codes + mib * 4 == labels == code[3759].operands[1].imm
    cap = code[3713].operands[1]
    limit = cap.imm << cap.shift.value
    slots = code[3696].operands[2].imm + 1
    assert 32768 == limit == slots // 2
    assert labels + limit * 64 == buckets
    assert buckets + slots * 4 <= memo
    assert code[3642].op_str == "x4, x0, #2, #0xe"
    assert code[3645].op_str == "x6, x6, x4, lsl #5"
    assert memo + (1 << 14) * 32 == code[2].operands[1].imm
    assert code[3697].op_str == "w1, [x10, x3, lsl #2]"
    assert code[3717].op_str == "w1, [x10, x3, lsl #2]"
    for pc in (3699, 3718, 3773):
        assert code[pc].mnemonic == "add" and code[pc].operands[2].shift.value == 6
    # Dictionary ID comes from a checked physical code. One generation per
    # complete frame. Cache hit requires the full address and the generation.
    assert code[609].op_str == "x2, x16"
    assert code[629].op_str == "x0, x0, #1"
    assert all(code[pc].operands[1].mem.disp == 120 for pc in (628, 630, 3646))
    assert code[3648].op_str == "x0, x4" and code[3650].op_str == "x7, x5"
    assert code[1197].op_str == "x3, #0x39" and code[3767].op_str == "x9, #0x40"
    # Field indices start at 1. The first four modes fit inside the slot for
    # field 0 and never overlap the 63 valid vector pairs or pending group.
    assert code[3640].op_str == "x4, x20, #0x100"
    assert code[3844].op_str == code[3856].op_str == "w5, [x4, x24]"
    assert 0x100 + 4 < 0x110 and 0x100 + 64 * 16 == 0x500
    for pc, kind, dest in (
        (444, "cbz", 333), (455, "b", 3672), (536, "b", 3677), (610, "b.hs", 332),
        (631, "b", 444), (843, "b", 3635), (983, "b", 3792), (1000, "b", 3820),
        (1007, "b.ne", 1012), (1010, "b.lo", 1001), (1011, "b", 1016),
        (1198, "b.hi", 900), (1199, "b", 3736), (1205, "bl", 3752), (1399, "bl", 3752),
        (3649, "b.ne", 3656), (3651, "b.ne", 3656), (3714, "b.hs", 3733),
        (3678, "b.hi", 517), (3679, "b", 3836),
        (3770, "cbz", 900), (3772, "b.hi", 900), (3837, "b.hi", 517), (3846, "tbz", 3642),
        (642, "b", 3872), (3873, "b.lo", 3880), (3880, "cbz", 649), (3885, "b", 650),
        (3889, "cbnz", 3748), (3892, "b.eq", 3748), (3893, "b", 3740),
        (732, "b.eq", 3896), (3897, "b.ne", 740), (3902, "b.ne", 3914),
        (3906, "b.hi", 3917), (3913, "b.eq", 701), (3915, "b.ne", 3900),
        (3916, "b", 2240), (3919, "bl", 3872), (3921, "b.eq", 701), (3922, "b", 3914),
    ):
        assert code[pc].mnemonic == kind and code[pc].operands[-1].imm == 4 * dest, pc


for name, size, syscalls in [
    ("bind", 8736, [7, 14, 22, 42, 46, 52]),
    ("route", 752, [7, 14, 99, 122]),
    ("exec", 15872, [8, 18, 26, 50, 105, 1278, 1310, 2394]),
]:
    src = (subprocess.check_output(["bash", "engine/sql/analytics/executor-source.sh"], text=True)
           if name == "exec" else Path(f"engine/sql/analytics/{name}.hex").read_text())
    raw = (base / f"qa-{name}").read_bytes()
    assert body(src) == raw and len(raw) == size
    n = -44
    for line in src.splitlines():
        if m := re.match(r"; @(\d+)\b", line):
            assert n == int(m[1]), (name, n, line)
        n += len(body(line)) // 4
    assert raw[:7] == b"\x7fELF\x02\x01\x01"
    assert unpack_from("<HHIQQ", raw, 16) == (2, 183, 1, 0x4000B0, 64)
    assert unpack_from("<II6Q", raw, 64) == (1, 5, 0, 0x400000, 0x400000, size, size, 4096)
    assert unpack_from("<II6Q", raw, 120) == (0x6474E551, 6, 0, 0, 0, 0, 0, 16)
    words = raw[176:]
    code = {}
    excluded = {RELOCATE[d] for d in INLINE} if name == "exec" else set()
    for i in range(n):
        if i in excluded:
            continue
        if name == "bind" and (
            64 <= i < 168 or 996 <= i < 1008 or 1080 <= i < 1088 or 1588 <= i < 1604
            or 2132 <= i < 2140
        ):
            continue
        (ins,) = arm.disasm(words[i * 4 : i * 4 + 4], i * 4)
        assert ins.size == 4
        code[i] = ins
    for pc, ins in code.items():
        if ins.group(CS_GRP_CALL) or ins.group(CS_GRP_JUMP):
            dst = ins.operands[-1]
            assert (
                dst.type == ARM64_OP_IMM
                and not dst.imm % 4
                and dst.imm // 4 in code
                and dst.imm // 4 != pc
            ), (pc, ins)
    assert [pc for pc, ins in code.items() if ins.mnemonic == "svc"] == syscalls
    if name == "exec":
        check_decoder(words, code)
        check_keys(code)
        assert code[1964].op_str == "x14, #0x20" and code[1965].mnemonic == "b.ne"
        assert code[1966].mnemonic == "b" and code[1966].operands[0].imm == 385 * 4
        assert code[400].mnemonic == "cbz" and code[400].operands[-1].imm == 403 * 4
        snappy = subprocess.check_output(["bash", "engine/index/snappy-source.sh"], text=True)
        assert words[156 * 4 : 309 * 4] == body(snappy)[176 + 156 * 4 :]
        assert code[2].operands[1].imm == 112 << 20
        assert code[0].op_str == "sp, sp, #0x200"
        # Largest possible key/measure state, hash table and sort arrays.
        assert (4 * 64 + 8 * 32) * 32768 == 16 << 20
        assert 2 * 32768 * 4 + 2 * 32768 * 8 <= 1 << 20
        assert (4 * 64 + 8 * 32) * 4096 == 2 << 20
        assert 256 * 65536 <= 64 << 20
        # Signed 128-bit digits, decimal point, 38 extra quotient digits
        # and up to 18 places of shifted scale fit even with escaped text.
        assert 4 * 114 + 8 * (40 + 1 + 38 + 18) + 12 < 4096 - 2816
        assert code[1890].operands[2].imm == code[1917].operands[2].imm == 2816
        # The postfix stack lives between the output and spill cursors.
        # Each 16 B leaf can add at most one eight-byte operand.
        assert 4096 + 65536 < (80 << 10)
        assert (80 << 10) + (8112 - 3072) // 16 * 8 < (128 << 10)
        assert code[1981].operands[2].imm == 20 and code[1981].operands[2].shift.value == 12
        # Local join only. A separate anonymous mapping owns the 32-bit
        # head offsets and every saved value. NULL offset 0 is reserved.
        assert code[2376].operands[1].mem.disp == 8112
        assert code[2384].operands[1].imm == 64 << 20
        assert code[2393].operands[1].imm == 222
        for pc in (2387, 2398):
            block = code[pc].operands[2]
            assert block.imm << block.shift.value == 4 * (1 << 20)
        assert code[2457].operands[2].imm == code[2518].operands[2].imm == (1 << 20) - 1
        assert (4 + 64) << 20 < 1 << 32
        assert code[2442].operands[1].mem.disp == 256
        assert code[2527].operands[1].mem.disp + 8 <= 512
        assert code[635].op_str == "x1, #1" and code[636].mnemonic == "b.ls"
    if name == "bind":
        assert words[996 * 4:1008 * 4].startswith(b"date\0\0\0\0cast\0")
        assert unpack_from("<13H", words, 1080 * 4) == (
            0, 31, 59, 90, 120, 151, 181, 212, 243, 273, 304, 334, 365
        )
        assert words[1588 * 4:1604 * 4].endswith(b"end\0")
        assert words[2132 * 4:].startswith(b"inner\0")
        # String, postfix scalar and CASE literal writers each stop
        # before the join descriptor, including the last 16-byte store.
        assert code[893].operands[2].imm == code[1919].operands[2].imm == 80
        assert code[1301].operands[2].imm == 80 + 16
        assert code[2049].operands[1].mem.disp == 8192 - 80
        assert code[2097].operands[1].mem.disp + 4 == 8192 - 64
    print(
        name,
        size,
        "ELF bytes,",
        len(code),
        "instruction slots, branch targets and syscalls checked",
    )
