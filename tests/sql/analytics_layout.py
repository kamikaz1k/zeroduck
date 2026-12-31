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
    ("bind", 3664, [7, 14, 22, 42, 46, 52]),
    ("route", 752, [7, 14, 99, 122]),
    ("exec", 7872, [8, 18, 26, 50, 105, 1278, 1310]),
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
        if name == "bind" and 64 <= i < 168:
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
        assert 4 * (2 + 2 * 56) + 8 * (40 + 1 + 38) + 12 < 1152
        # AVG magnitude is at most 2^63. Other measures have no fraction.
        assert 4 * 114 + 8 * (20 + 1 + 38) + 12 < 1024
    print(
        name,
        size,
        "ELF bytes,",
        len(code),
        "instruction slots, branch targets and syscalls checked",
    )
