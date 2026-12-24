"""Independently compare the packed join control flow with the buffered ELF.

Only direct branches, fallthrough, call continuations and literal references
are compared. RET instructions must match (including their register). This
is a structural check under the reader's calling convention, not a machine
proof of return addresses, data-dependent behavior or the Linux environment.
"""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
from struct import unpack_from
import sys

import capstone

from join_layout import DATA, ENTRY, PLAN, validate
from kernel_offsets import ROOT, BUFFERED, COMPACT, KERNEL, positions

BODY = 176
SITES = (797, 891, 965, 1001)
ZSTD = ((3176,3762), (3766,4010), (4068,4196), (4259,4332), (4623,4635))
BASELINE = ROOT/".build/zeroduck-joins"


def compare(old, new, name):
    assert sha256(old).hexdigest() == BUFFERED
    # Only file/segment length and these four planner transfers may change
    # before the join kernel. The full SQL reader and its constants stay put.
    assert old[:96] == new[:96] and old[112:PLAN] == new[112:PLAN]
    assert unpack_from("<QQ", new, 96) == (len(new), len(new))
    assert unpack_from("<Q", new, 24) == (0x400000 + ENTRY,)
    sites = {PLAN + 4*i for i in SITES}
    assert {p for p in range(PLAN, KERNEL, 4) if old[p:p+4] != new[p:p+4]} == (
        {PLAN+797*4} if name == "decoder" else sites)
    index = positions(name)
    assert len(new) == KERNEL + 4*len(index)
    original = {KERNEL+4*j: KERNEL+4*i for i,j in index.items()}
    adjusted = sum(new[p:p+4] != old[q:q+4] for p,q in original.items())
    assert adjusted == (226 if name=="decoder" else 891)
    constants = {KERNEL+4*i for a,b in DATA["k"] for i in range(a,b)}
    pools = {KERNEL+4*i: (a,b) for a,b in DATA["k"] for i in range(a,b)}
    for a,b in ZSTD:
        assert old[KERNEL+4*a:KERNEL+4*b] == old[BODY+4*a:BODY+4*b]
        assert index.keys().isdisjoint(range(a,b))
    if name == "decoder":
        assert 5368-len(index) == sum(b-a for a,b in ZSTD)
    for here, there in original.items():
        if there in constants:
            assert new[here:here+4] == old[there:there+4]
    cs = capstone.Cs(capstone.CS_ARCH_ARM64, 0)
    cs.detail = True
    visited, reached, matched = (set(), set()), set(), set()
    alias = set()

    @lru_cache(None)
    def instruction(side, pc):
        raw = new if side else old
        assert pc%4 == 0 and BODY <= pc < len(raw), (side, pc)
        assert (original[pc] if side and pc >= KERNEL else pc) not in constants, (side, pc)
        ins, = cs.disasm(raw[pc:pc+4], pc)
        assert ins.mnemonic not in ("br", "blr", "adrp", "udf", "hvc", "smc", "brk")
        return ins

    def follow(side, pc):
        # A branch-only loop must not vanish under normalization.
        jumps = set()
        while True:
            visited[side].add(pc)
            if pc == BODY+4*73:
                return pc
            ins = instruction(side, pc)
            if ins.mnemonic not in ("b", "nop"):
                return pc
            assert pc not in jumps, ("infinite forwarding loop", side, pc)
            jumps.add(pc)
            pc = pc+4 if ins.mnemonic == "nop" else ins.operands[-1].imm

    def literal(ref, target):
        # A relocated constant must refer to the very same bytes, including
        # its enclosing table. No suffix-only compares of string constants.
        if ref == target and ref < KERNEL:
            return
        a,b = pools[ref]
        if target < KERNEL:
            assert target == ref-KERNEL+BODY
            off = BODY+4*a
        else:
            assert original[target] == ref
            off = KERNEL+4*index[a]
            assert index[b-1]-index[a] == b-a-1
        assert old[KERNEL+a*4:KERNEL+b*4] == new[off:off+4*(b-a)]

    # The frozen join_layout gate checks that these are the only transfers
    # from the prefix to the join kernel. Check both arms and all calls.
    stack = [(pc,pc,None) for pc in sites]
    while stack:
        left,right,origin = stack.pop()
        if left == right and left < KERNEL and left not in sites:
            continue
        a,b = follow(0,left), follow(1,right)
        if a == KERNEL+4*73 and b == BODY+4*73:
            # Check *every* incoming edge, even if another path has
            # already reached this pair. Only an instruction in a
            # reused routine can send failure through wait4.
            assert origin in reached and left-right == KERNEL-BODY, (origin,left,right)
            alias.add(origin)
            matched.add((a,b))
            continue
        if (a,b) in matched:
            continue
        matched.add((a,b))
        if a == b and a < KERNEL and a not in sites:
            continue
        if a >= KERNEL:
            if b >= KERNEL:
                assert original[b] == a, (a,b,original[b])
            else:
                assert b == a-KERNEL+BODY, (a,b)
                reached.add(a)
        else:
            assert a == b, (a,b)
        x,y = instruction(0,a), instruction(1,b)
        m = x.mnemonic
        assert m == y.mnemonic, (a,b,m,y.mnemonic)
        # Mask only immediate displacement bits. Compare registers, tested
        # bit, condition, link behavior and operand widths exactly.
        mask = 0
        if m == "bl" or m.startswith("b.") or m in ("cbz","cbnz","tbz","tbnz"):
            mask = {"bl": 0x3ffffff, "tbz": 0x7ffe0, "tbnz": 0x7ffe0}.get(m,0xffffe0)
            stack.append((x.operands[-1].imm, y.operands[-1].imm, a))
        elif m == "adr" or (m == "ldr" and "[" not in x.op_str):
            mask = 0xffffe0  # word-aligned ADR or LDR literal
            literal(x.operands[-1].imm, y.operands[-1].imm)
        delta = int.from_bytes(x.bytes,"little") ^ int.from_bytes(y.bytes,"little")
        assert not (delta & ~mask), (a,b,x.op_str,y.op_str)
        if m == "ret":
            continue
        if m == "svc":
            assert old[a-4:a] == new[b-4:b]
            if instruction(0,a-4).op_str == "x8, #0x5d":
                continue
        stack.append((a+4,b+4,a))

    assert len([p for p in visited[0] if p >= KERNEL]) == 4451
    assert alias and BODY+4*3176 in visited[1]
    removed = {KERNEL+4*i for i in range(5368) if i not in index}
    live = removed & visited[0]
    forwarding = {p for p in live if instruction(0,p).mnemonic in ("b","nop")}
    assert reached == live-forwarding
    # Counts are disjoint. All shared operations and pools also matched as
    # raw words at these offsets, before any branch normalization.
    for pc in reached | (removed & constants):
        reader = pc-KERNEL+BODY
        assert old[pc:pc+4] == old[reader:reader+4]
    sizes = (len(reached), len(forwarding), len(removed & constants),
             len(removed-constants-live))
    assert sizes == ((871,65,46,61) if name == "decoder" else (1009,168,133,783))
    assert 4*sum(sizes) == len(old)-len(new)
    # Validate even the code left unreachable in the decoder-only control.
    # All live ordinary words were checked via the graph above.
    for here,there in original.items():
        if there in constants or here in visited[1]:
            continue
        assert name == "decoder" and there not in visited[0]
        if old[there:there+4] != new[here:here+4]:
            x,y = instruction(0,there), instruction(1,here)
            assert x.mnemonic == y.mnemonic and (x.mnemonic in ("b","bl") or x.mnemonic.startswith("b."))
            assert original.get(y.operands[-1].imm) == x.operands[-1].imm
    return dict(join_words=len(index), reused=len(reached), forwarding=sizes[1],
                constants=sizes[2], unreachable=sizes[3], checked_pairs=len(matched),
                cleanup_edges=len(alias), adjusted_kernel_words=adjusted,
                retained_code=sum(pc >= KERNEL for pc in visited[1]))


def negative(old, raw, name):
    # In memory only. Each control has the right length. Test the graph
    # independently of the final digest check. Never execute altered code.
    index = positions(name)
    def site(i):
        return KERNEL+4*index[i]
    cases = {
        "mode": (site(4775), raw[96:100]),
        "frame": (site(4776), raw[site(4777):site(4777)+4]),
        "branch": (site(1366), raw[site(1437):site(1437)+4]),
        "comparison": (site(3763), raw[site(3764):site(3764)+4]),
        "length": (96, old[96:100]),
    }
    if name == "shared":
        cases["literal"] = (site(610), old[KERNEL+610*4:KERNEL+611*4])
        # Earlier trial incorrectly sent a join-only check to common cleanup.
        cases["cleanup"] = (site(3763), bytes.fromhex("24ddfbb5"))
    for kind, (pc, word) in cases.items():
        assert len(word) == 4 and raw[pc:pc+4] != word
        try:
            compare(old, raw[:pc]+word+raw[pc+4:], name)
        except (AssertionError, KeyError, ValueError):
            continue
        raise AssertionError("missed "+kind)
    print(name, "rejected", len(cases), "structural negative controls")


def check(path, controls=False):
    raw = path.read_bytes()
    name, expected = COMPACT[len(raw)]
    old = BASELINE.read_bytes()
    counts = compare(old, raw, name)
    assert sha256(raw).hexdigest() == expected
    validate(path, table=True, sql=True)
    print(f"{name} ELF {len(raw)} bytes, {counts}, SHA-256 {expected}")
    if controls:
        negative(old, raw, name)


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    from argparse import ArgumentParser
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--negative", action="store_true")
    parser.add_argument("images", nargs="+", type=Path)
    args = parser.parse_args()
    for path in args.images:
        check(path, args.negative)
