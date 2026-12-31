"""Pin the ELF, check its entire code region and direct control flow."""

from hashlib import sha256
from pathlib import Path
from struct import unpack_from
from sys import argv

from capstone import CS_ARCH_ARM64, CS_GRP_CALL, CS_GRP_JUMP, CS_MODE_LITTLE_ENDIAN, Cs
from capstone.arm64_const import ARM64_OP_IMM

blob = Path(argv[1]).read_bytes()
expected = "8c472f6675cdb45c0d42edc4cdac1807559a0beb0035d30d002d75167f347bd3"
assert sha256(blob).hexdigest() == expected
assert blob[:7] == b"\x7fELF\x02\x01\x01"
assert unpack_from("<HHIQQ", blob, 16) == (2, 183, 1, 0x4000B0, 64)
assert unpack_from("<HHH", blob, 52) == (64, 56, 2)
assert unpack_from("<II6Q", blob, 64) == (
    1,
    5,
    0,
    0x400000,
    0x400000,
    len(blob),
    len(blob),
    4096,
)
assert unpack_from("<II6Q", blob, 120) == (0x6474E551, 6, 0, 0, 0, 0, 0, 16)
dis = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN)
dis.detail = True
code = list(dis.disasm(blob[176:], 0))
assert len(code) == 384 and len(blob) == len(code) * 4 + 176
for i, w in enumerate(code):
    assert w.address == 4 * i and w.size == 4
    if w.group(CS_GRP_JUMP) or w.group(CS_GRP_CALL):
        last = w.operands[-1]
        assert (
            last.type == ARM64_OP_IMM
            and 0 <= last.imm < 4 * len(code)
            and last.imm % 4 == 0
        )
assert [i for i, w in enumerate(code) if w.mnemonic == "svc"] == [4, 18, 51, 62, 67]
print(
    "Native exchange layout OK. 384 instructions, one RX segment, NX stack, all direct targets in bounds."
)
