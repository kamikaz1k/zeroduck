"""Verify the sparse join reader against Text and the hand-written target map."""
from hashlib import sha256
from pathlib import Path
import struct
import sys

import capstone

from kernel_offsets import KERNEL, Kernel, ROOT, SPARSE, SPARSE_SIZE, TEXT
from layout import validate

# Coordinates refer to historical join words plus the new tail, independently
# of the packed file word numbers used in compact/sparse.hex.
PATCHES = {
    119, 120, 1988, 1989, *range(1991, 1995), *range(4693, 4696), 3028, 3029, 4965, 4966,
    5225, 5226, 5017, 5066, 5078, 5206, 5212, 5216, 5256, 5340, 5342,
}
TARGETS = {
    120:5394, 1988:5483, 1991:5064, 1993:5440, 4694:5448, 3029:5456, 4966:5463, 5226:5470,
    5066:1992, 5078:5405, 5206:5368, 5216:5375, 5256:5212, 5340:5377, 5342:5377,
    5370:5207, 5376:5222, 5379:5389, 5382:1324, 5387:5384, 5388:1324,
    5390:73, 5393:5207, 5394:5074, 5397:4875, 5399:5280, 5404:5396,
    5405:4683, 5406:1936, 5414:5433, 5416:5477, 5421:5429, 5423:5435,
    5431:5409, 5432:2038, 5434:5429, 5439:5420, 5447:119, 5455:4696,
    5462:3030, 5469:4967, 5476:5227, 5482:5418, 5484:2036,
}
LITERALS = {pc:5371 for pc in (5407,5440,5448,5456,5463,5470)}
LITERALS.update({pc:5373 for pc in (5408,5443,5451,5459,5466,5473)})
A, B = 0xbf58476d1ce4e5b9, 0x94d049bb133111eb
MASK = (1 << 64)-1
CLASH = [179529, 408459, 568691, 816918, 1297438, 1655788, 1748397]
LABEL_CLASH = [367358, 626612, 679350, 1253224, 1552471, 2054026, 2182656]


def bucket(key, *, label=False):
    key &= MASK
    if label:
        x = (key ^ (key << 2)) & MASK
        if x < 1 << 18:
            return x
    x = ((key if label else key >> 17) * A) & MASK
    mix = (((x ^ (x >> 32)) * B) & MASK) >> 46
    return mix if label else (5*key + mix) % (1 << 18)


def verify(image):
    old = (ROOT/".build/zeroduck-text").read_bytes()
    new = image.read_bytes()
    assert sha256(old).hexdigest() == TEXT and len(old) == 74204
    assert len(new) == SPARSE_SIZE and sha256(new).hexdigest() == SPARSE
    assert new[:96] == old[:96] and new[112:KERNEL] == old[112:KERNEL]
    assert struct.unpack_from("<QQ", new, 96) == (len(new), len(new))
    kernel = Kernel(image)
    assert kernel.words == 5485 and kernel.offset(5368) == len(old)
    assert {p for p in range(KERNEL,len(old),4) if old[p:p+4]!=new[p:p+4]} == {
        kernel.offset(k) for k in PATCHES}
    literal = kernel.offset(5371)
    assert literal % 8 == 0 and struct.unpack_from("<QQ", new, literal) == (A, B)
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    cs.detail = True
    controls, loads, code = {}, {}, {}
    for k in PATCHES | (set(range(5368,kernel.words)) - set(range(5371,5375))):
        p = kernel.offset(k)
        ins, = cs.disasm(new[p:p+4], p)
        code[k] = ins
        assert ins.mnemonic not in ("br","blr","ret","bl","svc","udf","adr","adrp","brk")
        if ins.group(capstone.CS_GRP_JUMP):
            controls[k] = ins.operands[-1].imm
        elif ins.mnemonic == "ldr" and ins.operands[1].type == capstone.CS_OP_IMM:
            loads[k] = ins.operands[1].imm
    assert controls == {k:kernel.offset(t) for k,t in TARGETS.items()}
    assert loads == {k:kernel.offset(t) for k,t in LITERALS.items()}
    assert code[5370].mnemonic == code[5484].mnemonic == "b"
    assert all(t not in range(5371,5375) for t in TARGETS.values())
    assert code[5375].op_str == "w3, w1, #2"
    for k in (5402,5437):
        assert code[k].op_str == "x1, x1, #0x3fffff"
    validate(image, table=True, sql=True)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    verify(Path(sys.argv[1]))
    print(f"Sparse join SQL, {SPARSE_SIZE:,} bytes, {len(PATCHES)} replaced words, "
          f"{len(TARGETS)} control transfers and {len(LITERALS)} literal loads checked.")
