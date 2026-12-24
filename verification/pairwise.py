"""Test an explicitly supplied ZeroLang source build on unchanged reader reductions."""
from argparse import ArgumentParser
from collections import Counter
from dataclasses import replace
from functools import reduce
import json
from pathlib import Path
from random import Random
import subprocess
from tempfile import mkdtemp

from cases import Case, U64
from controls import vector_probe
from images import HEADER, digest, invoke, require, write
from proofs import command, stage
from reader.frontier import READER, diagnostic
from reader.layout import (BASE, EXPERIMENT, FOLDER, RELEASE, RX, SEPARATED, SQL,
                           SYSCALLS, audit, elf, pack, ranges, spans)
from reader.reductions import SITES, U32, examples, solve, spec
from specs import add, band, bor, choose, eq, integer, le, obligation, param, result, shl, shr, sub
from toolchain import ROOT, proof_env, zero

BASELINE = ROOT/"benchmarks/results/verification/reader.json"
WITNESS = FOLDER/"pairwise.hex"
# Witness offset in words, identical reader PCs, signed source lanes.
WIDE = ((42, (4578,), True), (50, (4579,), True),
        (58, (9435, 9453), False), (66, (9436, 9454), True))
OPS = {"uaddlp", "uadalp", "sadalp"}


def scan(z, folder, ins):
    """Isolate every previous refusal and recheck all intervening instruction ranges."""
    stage(folder, obligation("probe", [(integer("initial"), "x9")], {"after": "x9"},
                             [eq(result("after"), param("initial"))]))
    previous = json.loads(BASELINE.read_bytes())
    require(previous["release"]["sha256"] == RELEASE and previous["zerolang"] == "0.17.0",
            "expected the pinned reader results")
    old = {s["pc"]: (kind, s) for kind in ("decode-error", "opcode-not-allowed")
           for s in previous["admission"][kind]["sites"]}
    remaining = {"decode-error": Counter(), "opcode-not-allowed": Counter()}
    seen, admitted, probes = set(), [], 0
    for lo, hi in spans():
        # Keep each prior failure in a one-word range so a later refusal
        # cannot conceal it. Unchanged runs must still clear both gates.
        cuts = {lo, hi}
        for pc in old:
            if lo <= pc < hi:
                cuts.update((pc, pc+1))
        points = sorted(cuts)
        for a, b in zip(points, points[1:]):
            r = diagnostic(z, folder, a, b)
            probes += 1
            seen.update(range(a, b))
            if a not in old:
                require(r["verdict"] != "VERIFY_FAILED", f"new failure at {a}-{b}: {r}")
                continue
            kind, site = old[a]
            require(b == a+1 and ins[a].bytes.hex() == site["bytes"], "different instruction")
            if site["category"] in OPS:
                require(kind == "decode-error" and r["verdict"] == "EMITTED", f"PC {a}: {r}")
                admitted.append(a)
            else:
                require(r.get("verify_code") == kind and r["offset"] == 0, f"PC {a}: {r}")
                remaining[kind][site["category"]] += 1
    require(seen == set(ins) and len(old) == 247 and len(admitted) == 16 and
            remaining["decode-error"].total() == 21 and remaining["opcode-not-allowed"].total() == 210,
            "review the change in reader coverage")
    call = diagnostic(z, folder, SQL+7, SQL+8)
    require(ins[SQL+7].mnemonic == "bl" and call["code"] == "prove-unmodeled-insn" and
            "interprocedural" in call["message"], "review call support")
    print(f"{len(seen)} words, {len(admitted)} newly modeled, 21 decode and 210 policy refusals.")
    return dict(instruction_words=len(seen), range_probes=probes, newly_modeled=admitted,
                remaining=remaining, sql_call=call)


def count_spec(pc, output):
    o = spec(f"count_{pc}", output, snapshot=False)
    # Keep the old horizontal-sum spec, and also prove both intermediate
    # lanes. The alternative UADDLV implementation has different lanes.
    state = param("state")
    values = [band(shr(param("mask"), 8*i), 255) for i in range(8)]
    low = band(add(state, reduce(add, values[:4])), U32)
    high = add(shr(state, 32), reduce(add, values[4:]))
    o.spec["returns"].append(dict(name="next", sort="u64"))
    o.hints["ret_bindings"]["next"] = "x8"
    o.spec["ensures"].append(eq(result("next"), bor(low, shl(high, 32))))
    return o


def count_cases():
    for f in examples(False):
        mask = f.inputs["mask"].to_bytes(8, "little")
        state = f.inputs["state"]
        low = (state + sum(mask[:4])) & U32
        high = ((state >> 32) + sum(mask[4:])) & U32
        yield replace(f, expected=dict(f.expected, next=low | (high << 32)))


def wide_spec(pc, signed):
    def extend(x):
        return choose(le(x, 0x7fffffff), x, sub(x, 1 << 32)) if signed else x

    def lane(acc, packed):
        x = param(packed)
        return add(param(acc), add(extend(band(x, U32)), extend(shr(x, 32))))

    inputs = [(integer(k), f"x{i}") for i, k in enumerate(("left", "right", "a", "b"))]
    return obligation(f"sum_{pc}", inputs, {"lo": "x4", "hi": "x5"},
                      [eq(result("lo"), lane("left", "a")), eq(result("hi"), lane("right", "b"))])


def wide_cases(signed):
    def add_pair(total, packed):
        data = packed.to_bytes(8, "little")
        items = (int.from_bytes(data[i:i+4], "little", signed=signed) for i in (0, 4))
        return (total + sum(items)) & U64

    rng = Random(4578)
    edge = [0, 1, U64, 1 << 63, 0x7fffffff80000000, 0x8000000080000000,
            0xffffffff00000001, 0x00000001ffffffff]
    for i in range(288):
        if i < 64:
            left, right = edge[i//8], edge[i%8]
            a, b = right, edge[7-i//8]
        else:
            left, right, a, b = (rng.getrandbits(64) for _ in range(4))
        yield Case(dict(left=left, right=right, a=a, b=b),
                   dict(lo=add_pair(left, a), hi=add_pair(right, b)))


def witnesses(reader, code):
    """Bind each local theorem to its exact instructions in the measured binary."""
    require(len(code) == 74*4 and digest(reader) == RELEASE, "unrecognized input")
    body = reader[BASE:]
    for a, b, addp, extract, pc, output in SITES:
        n = 7 + b-a
        f = code[4*pc:4*(pc+n)]
        require(f[8:-16] == body[4*a:4*(b+1)] and f[-12:-8] == body[4*addp:4*addp+4] and
                f[-8:-4] == body[4*extract:4*extract+4], f"mismatched count at {a}")
        yield count_spec(a, output), (a, b), 4*pc, len(f), list(count_cases())
    for pc, sites, signed in WIDE:
        word = code[4*(pc+4):4*(pc+5)]
        require(all(word == body[4*i:4*i+4] for i in sites), f"mismatched sum at {sites}")
        yield wide_spec(sites[0], signed), sites, 4*pc, 32, list(wide_cases(signed))


def exit_spec():
    return obligation("exit_prefix", [], {"status": "x0", "number": "x8"},
                      [eq(result("status"), 1), eq(result("number"), 93)])


def overflow_spec():
    return obligation("overflow", [(integer("mask"), "x14"), (integer("state"), "x9")],
                      {"total": "x16"}, [eq(result("total"), add(param("state"), 1))],
                      requires=[eq(param("mask"), 1), eq(param("state"), U32)])


def controls(z, env, work, reader):
    # Reuse the two minimal failures from the pinned tool, down to the bytes.
    path = FOLDER/"pair.hex"
    image = pack(z, path, work/"tiny")
    regions = [dict(range_id="main", file_offset=4096, capacity=24, used_length=24, allowed_edges=[])]
    checked = elf(z, work/"tiny-elf", image, regions, ["exit"], ok=True)
    require(checked["code"] == "verified", "tiny ELF should now verify")
    cases = [Case({}, dict(status=1, number=93))]
    prefix = solve(z, env, work, exit_spec(), path, image, 4096, 20, cases,
                   fallthrough=True, emulate=True)
    svc = solve(z, env, work, replace(exit_spec(), name="through_exit"), path, image, 4096, 24,
                cases, fallthrough=True, refusal=("opcode-not-allowed", 20))
    require("svc" in svc["message"], "expected the syscall to remain outside the model")

    path = FOLDER/"count-pair.hex"
    raw = pack(z, path, work/"count")
    require(len(raw) == 28 and raw[8:16] == reader[BASE+4*9409:BASE+4*9411],
            "count control does not use the actual pair")
    cases = list(examples(False))
    count = solve(z, env, work, spec("count_pair", "x16", False), path, raw, 0, len(raw),
                  cases, emulate=True)
    # This false claim is refuted on exactly the input also run under Unicorn.
    require(cases[1].inputs == dict(mask=1, state=U32) and cases[1].expected == dict(total=0),
            "missing overflow regression case")
    o = overflow_spec()
    subdir = work/o.name
    stage(subdir, o)
    args = command(z, "prove", subdir) + [
        "--hex", path, "--hints", subdir/"hints.json", "--no-cache", "--jobs", "1",
        "--solver", "z3", "--crosscheck-solver", "--smt-only"]
    bad = invoke(args, subdir, ok=False, env=env, output=subdir/"receipt.json")
    require(bad["verdict"] == "REFUTED" and bad["code_sha256"] == digest(raw) and
            bad["counterexample"]["unweakened"] and bad["crosscheck"]["disagreed"] == 0 and
            bad["crosscheck"]["agreed"] == len(bad["vcs"]), "lost overflow counterexample")
    return dict(elf=checked, elf_sha256=digest(image), prefix=prefix, through_exit=svc, count=count,
                overflow=dict(verdict="REFUTED", code_sha256=digest(raw), inputs=cases[1].inputs,
                              actual=0, incorrect_claim=1 << 32))


def layout(z, work, reader):
    from sql import elf_probe

    original = elf_probe(z, work, reader)
    separated = pack(z, EXPERIMENT, work/"separated")
    ins, landings, counts = audit(reader, separated)
    regions = ranges(landings)
    full = elf(z, work/"linux", separated, regions, sorted(SYSCALLS.values()))
    strict = elf(z, work/"no-syscalls", separated, regions, None)
    require(full["code"] == "project-invalid" and '"fadvise64"' in full["message"],
            "review the syscall policy")
    require(strict["code"] == "elf-inline-data" and strict["offset"] == RX+4*4573 and
            ins[4573].mnemonic == "sshll", f"review the next ELF failure: {strict}")
    return ins, dict(release=original, separated=dict(sha256=SEPARATED, audit=counts,
                     full_policy=full, forbid_all_syscalls=strict))


def aggregate_probe(z, work, reader, ins):
    # Replay the earlier eight-row control with the same specification.
    # The positional reader and the SQL build use different ELF headers.
    a, b = 9397, 9486
    before = vector_probe(zero(), work)
    d = work/"vector_probe"
    old = pack(z, ROOT/"engine/table.hex", d/"v47")
    span = reader[BASE+4*a:BASE+4*b]
    require(span == old[HEADER+4*a:HEADER+4*b], "different aggregate instructions")
    args = command(z, "prove", d) + [
        "--hex", READER, "--hints", d/"hints.json", "--no-cache", "--jobs", "2",
        "--solver", "none", "--timeout-ms", "60000", "--smt-only",
        "--offset", hex(BASE+4*a), "--length", str(len(span)), f"--fragment-exit={len(span)}"]
    after = invoke(args, d, ok=False, output=d/"patched.json")
    require(after["verdict"] == "VERIFY_FAILED" and after["verify_code"] == "decode-error" and
            after["offset"] == 4*(9412-a) and ins[9412].mnemonic == "sshll",
            "review the eight-row aggregate")
    return dict(start=a, end=b, sha256=digest(span), baseline=before, patched=after)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--zerolang", type=Path, required=True,
                        help="Clean source checkout containing dist/zero from pnpm run build")
    parser.add_argument("--out", type=Path, help="Save the checked JSON report")
    parser.add_argument("--receipts", type=Path, help="Save both solvers' receipts as JSONL")
    args = parser.parse_args()
    repo = args.zerolang.resolve()
    z = repo/"dist/zero"
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=repo, text=True).strip()
    require(not subprocess.check_output(["git", "status", "--porcelain", "--", "src",
                                        "package.json", "pnpm-lock.yaml"], cwd=repo),
            "build the tool from a clean commit")
    env = proof_env(True)
    subprocess.run(["bash", "tests/sql/layout.sh"], cwd=ROOT, check=True)
    work = Path(mkdtemp(prefix="proof-pairwise-", dir=ROOT/".build"))
    print(work, flush=True)
    reader = (ROOT/".build/zeroduck-sql").read_bytes()
    ins, detail = layout(z, work, reader)
    detail["aggregate"] = aggregate_probe(z, work, reader, ins)
    small = controls(z, env, work/"controls", reader)
    code = pack(z, WITNESS, work/"witnesses")
    results = {}
    for o, sites, offset, length, cases in witnesses(reader, code):
        item = solve(z, env, work/"local", o, WITNESS, code, offset, length, cases, emulate=True)
        results[o.name] = dict(pcs=sites, **item)
    probes = scan(z, work/"scan", ins)
    covered = sorted(i for item in results.values() for i in item["pcs"])
    require(covered == probes["newly_modeled"], "proofs and newly modeled sites differ")
    receipts = [json.loads(p.read_bytes()) for p in sorted(work.glob("*/*/receipt.json"))]
    require(Counter(r["verdict"] for r in receipts) ==
            {"PROVED": 11, "REFUTED": 1, "VERIFY_FAILED": 1}, "unexpected verdicts")
    solved = "".join(json.dumps(r, separators=(",", ":"))+"\n" for r in receipts
                     if r["verdict"] in ("PROVED", "REFUTED"))
    (work/"receipts.jsonl").write_text(solved)
    proved = [*results.values(), small["prefix"], small["count"]]
    totals = dict(proved=len(proved), conditions=sum(r["conditions"] for r in proved),
                  emulator_executions=sum(r["emulated"]["executions"] for r in proved))
    report = dict(zerolang_commit=revision, tool_sha256=digest(z.read_bytes()), totals=totals,
                  release_sha256=RELEASE, whole_reader_proved=False, layout=detail,
                  harness={str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in
                           (Path(__file__).resolve(), WITNESS, FOLDER/"count-pair.hex",
                            FOLDER/"pair.hex", ROOT/"verification/controls.py", BASELINE)},
                  admission=probes, controls=small, witnesses=results)
    write(work/"results.json", report)
    if args.out:
        write(args.out, report)
    if args.receipts:
        args.receipts.write_text(solved)
    print("11 local proofs, one refutation and one required refusal. Whole reader still blocked.")


if __name__ == "__main__":
    main()
