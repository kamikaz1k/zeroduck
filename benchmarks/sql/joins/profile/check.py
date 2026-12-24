"""Check experimental ZeroLang bytes, new control transfers and scratch bounds."""
import csv
from hashlib import sha256
import json
from pathlib import Path
from struct import unpack_from
import sys

import capstone as cs

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT/"tests/sql"))
from join_layout import ENTRY, PLAN, KERNEL, BOUNDED_END, check, changed

ORIGINAL = "8cd67b20ac38fdcf9e8f57ccb9611c93e155dc25eee928ce92425f2808a38921"
ARM = cs.Cs(cs.CS_ARCH_ARM64, 0)
ARM.detail = True


def k(pc):
    return KERNEL + 4*pc


def j(pc):
    return PLAN + 4*pc


def r(pc):
    return 176 + 4*pc


def at(raw, offset):
    ins, = ARM.disasm(raw[offset:offset+4], offset)
    return ins


def expect(raw, offset, name, operands):
    ins = at(raw, offset)
    assert ins.mnemonic == name, (hex(offset), ins.mnemonic, name)
    if isinstance(operands, str):
        assert ins.op_str == operands, (hex(offset), ins.op_str, operands)
    else:
        assert ins.operands[-1].imm == operands, (hex(offset), ins.op_str, hex(operands))


def reachable(raw):
    # Explore both sides of every decoder branch. The private read-only
    # data at r8714 is an ADR target, never an instruction. Stop before
    # the common error path. The only local BL returns to its caller.
    pending, seen = [8778], set()
    regs, stores, stack, exits = set(), set(), {}, set()
    while pending:
        pc = pending.pop()
        if pc in seen or pc == 73:
            continue
        assert 0 <= pc < 12160 and not 8714 <= pc < 8778
        seen.add(pc)
        ins = at(raw, r(pc))
        op = ins.mnemonic
        regs.update(ins.reg_name(w) for w in ins.regs_access()[1])
        assert op not in ("br", "blr", "svc", "udf")
        if "[sp" in ins.op_str:
            stack[pc] = ins.op_str
        if op.startswith("st"):
            stores.add(ins.op_str.split("[")[1].split("]")[0].split(",")[0])
        if op == "ret":
            exits.add(pc)
            continue
        if op in ("b", "bl") or op.startswith(("b.", "cb", "tb")):
            pending.append((ins.operands[-1].imm - r(0))//4)
        if op != "b":
            pending.append(pc+1)
    assert exits == {1334, 1350} and stores == {"x13"}
    assert stack == {8780:"x3, [sp, #0xc0]", 9733:"x4, [sp, #0x40]", 1333:"x30, [sp, #0xf0]"}
    assert regs <= {"lr", "nzcv", "q0", "q1", "w15", "w16", "w17", "w2", "w4",
                    "x0", "x1", "x10", "x13", "x15", "x16", "x17", "x2", "x3", "x4", "x5", "x6"}
    assert len(seen) == 263
    return seen


def static(folder):
    check(folder/"files")
    original = (folder/"files").read_bytes()
    assert sha256(original).hexdigest() == ORIGINAL and len(original) == BOUNDED_END
    assert original[ENTRY+64*4+184:ENTRY+64*4+192] == b"+#"+bytes(6)
    assert original[k(1244):k(1251)] == original[r(1244):r(1251)]
    assert original[k(1329):k(1335)] == original[r(1329):r(1335)]
    reachable(original)
    prior = json.loads((ROOT/"benchmarks/results/sql-joins/proofs.json").read_text())
    assert prior["sha256"] == ORIGINAL and len(prior["proofs"]) == 24
    edits = {
        "files": set(), "groups": {j(778)}, "files-codec": {k(1251)},
        "groups-codec": {j(778), k(1251)},
    }
    policy = {j(i) for i in range(1018,1023)}
    buffer = {j(927), j(957), *(j(i) for i in range(877,892))}
    edits["masked"] = edits["groups-codec"] | {k(5293)}
    edits["buffer"] = edits["groups-codec"] | buffer
    edits["policy"] = edits["groups-codec"] | policy
    edits["buffered-policy"] = edits["buffer"] | policy
    edits["compare"] = edits["buffered-policy"] | {k(i) for i in range(5155,5162)}
    edits["skip"] = edits["buffered-policy"] | {k(i) for i in range(5153,5165)}
    edits["sampled"] = edits["buffered-policy"] | {k(5293)}
    for name in ("files-time", "files-pc", "groups-time", "groups-pc", "old-column", "new-column"):
        parent = "files" if name.startswith("files") else "new" if name=="new-column" else "groups"
        edits[name] = edits["groups-codec" if parent=="new" else parent] | {k(1512), k(2513), k(2587)}
    for name, words in edits.items():
        raw = (folder/name).read_bytes()
        lines = (folder/(name+".hex")).read_text().splitlines()
        assert raw == bytes.fromhex(" ".join(line.partition(";")[0] for line in lines))
        diag = k(2513) in words
        end = (k(5460) if name.endswith("column") else k(5456)) if diag else (
            k(5400) if name=="masked" else k(5432) if name=="sampled" else BOUNDED_END)
        assert len(raw) == end
        assert unpack_from("<Q", raw, 24)[0] == 0x400000+(BOUNDED_END if diag else ENTRY)
        assert unpack_from("<QQ", raw, 96) == (end, end)
        headers = ({24} if diag else set()) | ({96,104} if end != BOUNDED_END else set())
        assert {i*4 for i in changed(raw[:BOUNDED_END], original)} == words | headers, name
        if name in ("files", "groups-codec", "buffered-policy", "sampled"):
            for proof in prior["proofs"]:
                start = proof["file_offset"]
                size = 4*(proof["pc"][1]-proof["pc"][0])
                digest = sha256(raw[start:start+size]).hexdigest()
                assert proof["code_sha256"] == "sha256:"+digest, (name,proof["name"])
        for offset in range(BOUNDED_END, end, 4):
            ins = at(raw, offset)
            assert ins.mnemonic not in ("br", "blr", "brk", "udf")
            if ins.mnemonic == "svc":
                assert diag and at(raw, offset-4).mnemonic == "mov"
                assert at(raw, offset-4).operands[1].imm in (64,103,113,134,172)
        if k(1251) in words:
            expect(raw, k(1251), "b", r(8778))
            expect(raw, r(8778), "cmp", "x1, x9")
            expect(raw, r(8779), "b.ne", r(1243))
        if j(1018) in words:
            expect(raw, j(778), "b", j(1018))
            expect(raw, j(1018), "ldr", "x0, [x21, #0xb8]")
            expect(raw, j(1019), "mov", "x1, #0x235e")
            expect(raw, j(1020), "cmp", "x11, #0x10")
            expect(raw, j(1021), "csel", "x0, x1, x0, ls")
            expect(raw, j(1022), "b", j(779))
        elif j(778) in words:
            expect(raw, j(778), "mov", "x0, #0x235e")
        if j(927) in words:
            expect(raw, j(927), "b", j(877))
            expect(raw, j(877), "ldr", "x12, [x9, #0x7f8]")
            expect(raw, j(879), "b", j(928))
            expect(raw, j(957), "b", j(880))
            expect(raw, j(882), "cmp", "x2, #8, lsl #12")
            expect(raw, j(885), "ccmp", "x10, #1, #4, ne")
            expect(raw, j(889), "b", j(964))
            expect(raw, j(891), "b", k(2188))
        if name=="skip":
            expect(raw, k(5153), "cbz", k(5165))
            expect(raw, k(5155), "cmp", "x16, x10")
            expect(raw, k(5156), "csel", "x10, x16, x10, lt")
            expect(raw, k(5157), "cmp", "x16, x15")
            expect(raw, k(5158), "csel", "x15, x16, x15, gt")
            expect(raw, k(5163), "b.ne", k(5144))
            expect(raw, k(5164), "b", k(5167))
        if name in ("masked","sampled"):
            expect(raw, k(5293), "b", k(5368))
            expect(raw, k(5370), "cbnz", k(5296))
            if name=="sampled":
                expect(raw, k(5371), "b", k(5400))
                expect(raw, k(5400), "lsr", "x14, x11, #6")
                expect(raw, k(5402), "b.lo", k(5296))
                expect(raw, k(5423), "b.ne", k(5408))
                expect(raw, k(5428), "b.hi", k(5296))
                expect(raw, k(5429), "mov", "x14, #0x800000")
                expect(raw, k(5430), "b", k(5372))
            else:
                expect(raw, k(5371), "mov", "x14, #0x800000")
            expect(raw, k(5383), "csel", "x2, x2, xzr, lo")
            expect(raw, k(5384), "ldr", "w2, [x1, x2, lsl #2]")
            expect(raw, k(5396), "b.ne", k(5376))
            expect(raw, k(5397), "b", k(2038))
            assert 131072*64 == 8 << 20 and 131072*64+64 < 16 << 20
        if diag:
            for source, target in ((1512,5380), (2513,5372), (2587,5376), (5375,4435),
                                   (5379,2588), (5385,1513), (5410,73)):
                expect(raw, k(source), "b", k(target))
            expect(raw, k(5371), "b", ENTRY)
            for pc in (5370,5374):
                if name.endswith("time"):
                    expect(raw, k(pc), "nop", "")
                else:
                    expect(raw, k(pc), "bl", k(5412))
            expect(raw, k(5416), "adr", k(5444))
            if name.endswith("column"):
                expect(raw, k(5444), "ldr", "x3, [x2, #0x150]")
            else:
                expect(raw, k(5444), "ldr", "x1, [x2, #0x1b8]")
        print(sha256(raw).hexdigest(), name, len(raw))
    # The output path checks a complete numeric row at 1024 bytes. With
    # up to 32 selectors each field plus delimiter fits in that same
    # bound. The retained prefix is always strictly less than 32 KiB.
    regions = {r["region"]:(int(r["offset"]), int(r["end"])) for r in
               csv.DictReader((ROOT/"engine/sql/join/memory.csv").open())}
    assert regions["dimension"][1] <= 2040 < 2048 <= regions["tokens"][0]
    assert regions["rows"][0]+32767+32*1024 < regions["unquoted"][0]
    print("Validated reader identities, probe entry and exit targets, shared decoder registers and temporary storage.")


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    static(Path(sys.argv[1]))
