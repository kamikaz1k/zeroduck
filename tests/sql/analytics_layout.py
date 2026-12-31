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


for name, size, syscalls in [
    ("bind", 8736, [7, 14, 22, 42, 46, 52]),
    ("route", 752, [7, 14, 99, 122]),
    ("exec", 10528, [8, 18, 26, 50, 105, 1278, 1310, 2394]),
]:
    src = Path(f"engine/sql/analytics/{name}.hex").read_text()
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
    for i in range(n):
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
