"""Prove local properties of the two index writers actually used by Census.

Reconstruct the source streams, pack with pinned ZeroLang and match full
image hashes before selecting any instruction range. No VM or corpus needed.
"""
import argparse
from dataclasses import replace
from functools import reduce
from pathlib import Path
from struct import pack
import subprocess
from tempfile import TemporaryDirectory

from cases import Case, U64
from fragment_log import log_failed_receipt
from images import digest, invoke, require, write
from proofs import command, evaluate, stage
from receipts import check_receipt
from specs import (add, band, bor, buf, eq, integer, le, lit, load, lt, mul,
                   obligation, param, result, shl, shr, wide)
from toolchain import ROOT, ZERO_VERSION, proof_env, zero

# The same guest image pins as benchmarks/census/guest.sh.
WRITERS = {
    "ingest-snappy": (["snappy-source.sh"],
                      "fd9e5aa27a54da95593d9ca7f377acc34ddb2bc252a0b07fc91f9d31654c3d77"),
    "fold": (["source.sh", "fold"],
             "e3fd617b97721b5fb8fb980b3ba6fb9f61110da4d43fdd2d3ee658b38599de8b"),
}
HEADER = 176
KEYS = (0, 1, 0x7ffffffe, 0x7fffffff, 0x80000000, 0x80000001, 0xfffffffe, 0xffffffff)


def fragment(image, name, start, end, inputs, outputs, pre, post, cases):
    bindings = [(integer(p) if isinstance(p, str) else p, reg) for p, reg in inputs]
    writes = any(p.get("access") == "readwrite" for p, _ in bindings)
    spec = obligation(name, bindings, outputs, post, requires=pre, bounds=(start, end),
                      exits=(end,), readonly=not writes, image=image)
    return spec, cases


def bias(key):
    # Signed order becomes unsigned order by rotating the u32 domain halfway.
    return band(add(key, 1 << 31), 0xffffffff)


def word(name, start, mem="pre"):
    # In 0.17.0 the spec supports load_u8 and load_u64.
    return reduce(bor, (shl(wide(load(name, start+i, mem=mem)), 8*i) for i in range(4)))


def checks():
    n, size, base = map(param, ("count", "size", "base"))
    yield fragment("ingest-snappy", "decode-bounds", 35, 39,
                   [("base", "x21"), ("size", "x25"), ("count", "x24")],
                   dict(stop="x6", decoded="x9"),
                   [le(1, n), le(n, 131072), le(1, size), le(size, 1048576),
                    le(base, U64-1048576)],
                   [eq(result("stop"), add(base, size)), lt(base, result("stop")),
                    eq(result("decoded"), mul(n, 4)), le(result("decoded"), 524288)],
                   [Case(dict(count=i, size=j, base=b), dict(stop=b+j, decoded=i*4))
                    for i in (1, 2, 131072) for j in (1, 1048576) for b in (0, U64-1048576)])

    # The low and high digit used for histogramming must be the same
    # digits used at scatter time, even with an ordinal in the upper word.
    key, shift = param("key"), param("shift")
    for image, pc, reg, label in (("ingest-snappy", 67, "x14", "ingest-count"),
                                  ("ingest-snappy", 85, "x16", "ingest-scatter"),
                                  ("fold", 143, "x14", "fold-count"),
                                  ("fold", 161, "x16", "fold-scatter")):
        yield fragment(image, label, pc, pc+2, [("key", reg), ("shift", "x11")],
                       dict(digit="x14"), [le(shift, 16), eq(band(shift, 15), 0)],
                       [eq(result("digit"), band(shr(key, shift), 65535)),
                        lt(result("digit"), 65536)],
                       [Case(dict(key=k, shift=s), dict(digit=(k >> s) & 65535))
                        for k in (*KEYS, U64, 0xff12345678) for s in (0, 16)])

    # A prefix step replaces the histogram cell by the *exclusive* start
    # and advances the accumulator by the original count, without wrapping.
    prefix = param("prefix")
    for image, pc, limit in (("ingest-snappy", 76, 131072), ("fold", 152, 1 << 22)):
        freq = word("cell", 0)
        yield fragment(image, image+"-prefix", pc, pc+3,
                       [(buf("cell", 4, "readwrite"), "x13"), ("prefix", "x14")],
                       dict(end="x14"), [le(prefix, limit), le(add(prefix, freq), limit)],
                       [eq(word("cell", 0, "post"), prefix), eq(result("end"), add(prefix, freq)),
                        le(prefix, result("end")), le(result("end"), limit)],
                       [Case(dict(cell=pack("<I", j), prefix=i), dict(end=i+j),
                             post=dict(cell=pack("<I", i)))
                        for i in (0, 1, limit-1, limit) for j in (0, limit-i)])

    yield fragment("ingest-snappy", "bias-key", 47, 48, [("key", "x10")],
                   dict(biased="x10"), [le(key, 0xffffffff)],
                   [eq(result("biased"), bias(key))],
                   [Case(dict(key=k), dict(biased=k ^ (1 << 31))) for k in KEYS])

    out = buf("out", 4, "readwrite")
    yield fragment("ingest-snappy", "emit-distinct", 112, 116,
                   [("key", "x13"), ("count", "x12"), (out, "x10")],
                   dict(previous="x14", countout="x12"), [le(key, 0xffffffff), lt(n, 131072)],
                   [eq(result("previous"), key), eq(result("countout"), add(n, 1)),
                    le(result("countout"), 131072), eq(word("out", 0, "post"), bias(key))],
                   [Case(dict(key=k, count=i, out=bytes(4)), dict(previous=k, countout=i+1),
                         post=dict(out=pack("<I", k ^ (1 << 31))))
                    for k in KEYS for i in (0, 131071)])

    slot = param("slot")
    yield fragment("fold", "pair", 240, 243,
                   [(buf("key", 4), "x9"), ("slot", "x25"), (buf("out", 8, "readwrite"), "x20")],
                   dict(biased="x10"), [lt(slot, 256)],
                   [eq(result("biased"), bias(word("key", 0))),
                    eq(word("out", 0, "post"), result("biased")),
                    eq(word("out", 4, "post"), slot)],
                   [Case(dict(key=pack("<I", k), slot=i, out=bytes(8)),
                         dict(biased=k ^ (1 << 31)), post=dict(out=pack("<II", k ^ (1 << 31), i)))
                    for k in KEYS for i in (0, 31, 32, 255)])

    groups, width = param("groups"), result("width")
    stride = add(4, mul(4, shr(add(groups, 31), 5)))
    yield fragment("fold", "record-width", 25, 29, [("groups", "x24"), ("slot", "x25")],
                   dict(width="x29"), [lt(slot, groups), le(groups, 256)],
                   [eq(width, stride), le(8, width), le(width, 36),
                    lt(add(4, shr(slot, 3)), width)],
                   [Case(dict(groups=i, slot=i-1), dict(width=4+4*((i+31)//32)))
                    for i in range(1, 257)])

    yield fragment("fold", "emit-posting-key", 186, 190,
                   [(buf("pair", 8), "x11"), ("count", "x12"),
                    (buf("row", 8, "readwrite"), "x10")],
                   dict(countout="x12"), [lt(n, 1 << 22)],
                   [eq(word("row", 0, "post"), bias(word("pair", 0))),
                    dict(op="frame_outside", ptr="row", off=lit(0), len=lit(4)),
                    eq(result("countout"), add(n, 1))],
                   [Case(dict(pair=pack("<II", k, 255), count=i, row=b"x"*8),
                         dict(countout=i+1), post=dict(row=pack("<I", k ^ (1 << 31))+b"x"*4))
                    for k in KEYS for i in (0, (1 << 22)-1)])

    # The frame condition protects the key, padding, and every other byte.
    # The exact byte equality also protects the seven other bits in the byte.
    slot = word("pair", 4)
    at = add(4, shr(slot, 3))
    before = wide(load("row", at))
    after = wide(load("row", at, mem="post"))
    bit = shl(1, band(slot, 7))
    examples = []
    for i in range(256):
        for value in (0, 0x55, 0xff):
            row = b"KEY!" + bytes([value])*(4*(i//32+1))
            updated = bytearray(row)
            updated[4+i//8] |= 1 << (i % 8)
            examples.append(Case(dict(row=row, width=len(row), groups=i+1, pair=pack("<II", 7, i)),
                                 dict(marked=updated[4+i//8]),
                                 post=dict(row=bytes(updated))))
    yield fragment("fold", "mark-membership", 192, 201,
                   [(buf("row", "width", "readwrite"), "x10"), (buf("pair", 8), "x11"),
                    ("width", "x29"), ("groups", "x24")],
                   dict(marked="x17"), [lt(slot, groups), le(groups, 256), eq(param("width"), stride)],
                   [dict(op="frame_outside", ptr="row", off=at, len=lit(1)),
                    eq(after, bor(before, bit)), eq(result("marked"), after),
                    eq(band(after, bit), bit), eq(band(after, before), before)], examples)


def images(z, tmp, programs=WRITERS):
    result = {}
    for image, (args, expected) in programs.items():
        source, binary = tmp/(image+".hex"), tmp/image
        source.write_bytes(subprocess.check_output(["bash", *args], cwd=ROOT/"engine/index"))
        subprocess.run([z, "pack", "--file", source, "--out", binary], check=True,
                       cwd=tmp, stdout=subprocess.PIPE)
        raw = binary.read_bytes()
        require(digest(raw) == "sha256:"+expected, f"{image} differs from the guest")
        result[image] = (source, raw)
    return result


def run(z, env, tmp, binaries, o, fixtures, negative=False):
    source, raw = binaries[o.image]
    start, stop = HEADER + o.start*4, HEADER + o.end*4
    code = raw[start:stop]
    name = o.name if not negative else "wrong-"+o.name
    folder = tmp/name
    stage(folder, o)
    if not negative:
        evaluate(z, folder, fixtures)
    (folder/"smt2").mkdir()
    args = command(z, "prove", folder) + [
        "--hex", source, "--offset", hex(start), "--length", str(stop-start),
        "--hints", folder/"hints.json", "--no-cache", "--jobs", "1",
        "--solver", "z3", "--crosscheck-solver", "--smt-only", "--timeout-ms", "60000",
        f"--fragment-exit={len(code)}", "--emit-smt2", folder/"smt2"]
    receipt = folder/"receipt.json"
    with log_failed_receipt(receipt):
        r = invoke(args, folder, env=env, output=receipt, ok=not negative, timeout=240)
        require(r.get("verdict") != "UNKNOWN", f"{name} inconclusive proof")
    info = dict(image=o.image, name=name, offset=start, bytes=len(code), verdict=r["verdict"])
    if negative:
        ce = r.get("counterexample") or {}
        require(r["verdict"] == "REFUTED" and r["code_sha256"] == digest(code)
                and ce.get("unweakened") and ce.get("source") == "original",
                f"{name} missing counterexample, verdict={r['verdict']}, code={r.get('code')}, "
                f"conditions={[(v['name'],v['status']) for v in r.get('vcs',[])]}")
        # A satisfiable memory-fault obligation is not a refutation of the
        # deliberately false return value. Check the actual return VC, bytes
        # and both independent verdicts before accepting the control.
        vc = ce["vc_name"]
        query = digest((folder/"smt2"/(vc+".smt2")).read_bytes())
        witnesses = {q["solver"] for q in r["solved_queries"] if q["vc_name"] == vc
                     and q["query_sha256"] == query and q["status"] == "sat"}
        require(vc.endswith("_ret") and ce["query_sha256"] == query
                and witnesses == {"z3", "bitwuzla"} and r["crosscheck"]["disagreed"] == 0,
                f"{name} unexpected counterexample {vc} from {sorted(witnesses)}")
        info.update(code_sha256=digest(code), spec_sha256=r["spec_sha256"],
                    query_sha256=query, condition=vc, refuted_by=sorted(witnesses))
    else:
        info.update(cases=len(fixtures), solver=r["solver_version"],
                    secondary=r["secondary_solver_version"],
                    **check_receipt(r, code, folder, "smt-only", True))
    print(o.image, name, r["verdict"], flush=True)
    return info


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp)
    reports = []
    for o, fixtures in checks():
        reports.append(run(z, env, tmp, binaries, o, fixtures))
        if o.name == "mark-membership":
            # The positive proof above remains universal. For the negative
            # test give a concrete, reachable counterexample instead of asking
            # the solver to discover arbitrary byte-array contents. Mark
            # group 1 after group 0. Overwriting would return 2 instead of 3.
            witness = [eq(param("groups"), 2), eq(word("pair", 4), 1),
                       eq(wide(load("row", lit(4))), 1)]
            bad = replace(o, spec={**o.spec, "requires": o.spec["requires"]+witness,
                                   "ensures": [eq(result("marked"), shl(1, band(word("pair", 4), 7)))]})
            control = run(z, env, tmp, binaries, bad, [], negative=True)
            control.update(groups=2, slot=1, before=1, expected=3, broken=2)
    return dict(zero=ZERO_VERSION, images={k: digest(raw) for k, (_, raw) in binaries.items()},
                local=reports, negative_control=control)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path, help="write checked receipt summaries here")
    args = p.parse_args()
    with TemporaryDirectory() as directory:
        report = verify(Path(directory))
    if args.save:
        write(args.save, report)
    print(len(report["local"]), "proved fragments,",
          sum(r["cases"] for r in report["local"]), "spec examples")
