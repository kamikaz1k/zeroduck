"""Proofs for the native SQL reader's actual range and membership instructions.

These straight-line contracts are conditional on the catalog and framing checks.
See INDEX-PROTOCOL.md for the separate end-to-end and fault tests.
"""
import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import Case, U64
from images import digest, write
from index_creation import fragment, images, run, bias, KEYS, HEADER
from specs import add, all_of, band, choose, eq, le, lt, param, result, shr, sub, mul
from toolchain import ZERO_VERSION, proof_env, zero

PLANNER = "7ec36ab4e3fda83a8d6ff3978a9c67c0f7c9d2f43c9c2b74c2b04e0bd038ac1b"
BASE = 18551 - HEADER//4
U32 = (1 << 32) - 1


def part(name, lo, hi, *args):
    return fragment("planner", name, BASE+lo, BASE+hi, *args)


def checks():
    x, a, b = map(param, ("key", "low", "high"))
    inside = all_of(le(bias(a), bias(x)), le(bias(x), bias(b)))
    yield part("signed-interval", 233, 236,
               [("key", "x20"), ("low", "x12"), ("high", "x13")], dict(keep="x14"),
               [le(a, U32), le(b, U32), le(x, U32), le(bias(a), bias(b))],
               [eq(result("keep"), choose(inside, 1, 0))],
               [Case(dict(key=k, low=l, high=h), dict(keep=int((l ^ (1<<31)) <= (k ^ (1<<31)) <= (h ^ (1<<31)))))
                for k in KEYS for l in KEYS for h in KEYS if l ^ (1<<31) <= h ^ (1<<31)])

    mask, pos, flag = map(param, ("mask", "position", "flag"))
    bit = band(shr(mask, pos), 1)
    examples = [Case(dict(mask=w, position=i, flag=f), dict(pick=1 if f == 2 else (w >> i) & 1))
                for w in (0, 1, 1<<63, U64, 0x5512345678) for i in range(64) for f in range(3)]
    yield part("mandatory-or-hit", 264, 269,
               [("mask", "x12"), ("position", "x13"), ("flag", "x14")], dict(pick="x12"),
               [lt(pos, 64), le(flag, 2)], [eq(result("pick"), choose(eq(flag, 2), 1, bit))],
               examples)
    yield part("exclude-retired", 276, 278, [("input", "x12"), ("flag", "x14")],
               dict(pick="x12"), [le(param("input"), 1), le(flag, 2)],
               [eq(result("pick"), choose(eq(flag, 1), 0, param("input")))],
               [Case(dict(input=w, flag=f), dict(pick=0 if f == 1 else w))
                for w in (0, 1) for f in range(3)])

    hits, op = param("hits"), param("op")
    yield part("group-decision", 264, 278,
               [("mask", "x12"), ("position", "x13"), ("flag", "x14"), ("hits", "x24"), ("op", "x29")],
               dict(pick="x12", total="x24"),
               [lt(pos, 64), le(flag, 2), le(3, op), le(op, 4), lt(hits, U64)],
               [eq(result("pick"), choose(eq(flag, 1), 0, choose(eq(flag, 2), 1, bit))),
                eq(result("total"), add(hits, choose(all_of(eq(op, 4), lt(flag, 2)), bit, 0)))],
               [Case(dict(mask=w, position=i, flag=f, op=o, hits=h),
                     dict(pick=(w >> i) & 1 if f==0 else int(f==2),
                          total=h+((w >> i) & 1 if o==4 and f<2 else 0)))
                for w in (0, U64, 0x12345678) for i in (0, 19, 63) for f in range(3)
                for o in (3, 4) for h in (0, U64-1)])

    # Exact envelope of the input and output arrays at each supported frame size.
    count = param("count")
    for label, start, end, stride in (("bounds", 225, 226, 8), ("slots", 253, 254, 16),
                                       ("ranges", 354, 356, 40)):
        yield part(label+"-frame", start, end, [("count", "x28")], dict(size="x2"),
                   [le(1, count), le(count, 16384)],
                   [eq(result("size"), mul(count, stride)), le(result("size"), 1<<20)],
                   [Case(dict(count=n), dict(size=n*stride)) for n in (1, 2, 8192, 16383, 16384)])

    # New range starts and merged ranges use different byte increments.
    # A merged range must include bytes between two successive row groups.
    high, low = param("high"), param("low")
    for label, pc, reg in (("first-span", 377, "x13"), ("merged-increment", 400, "x9")):
        yield part(label, pc, pc+1, [("high", "x14"), ("low", reg)], dict(delta="x15"),
                   [lt(low, high)], [eq(result("delta"), sub(high, low)), lt(0, result("delta"))],
                   [Case(dict(high=h, low=l), dict(delta=h-l))
                    for h, l in ((1, 0), (8201, 4), (U64, U64-1), (U64, 0))])
    used, left, delta = map(param, ("used", "left", "delta"))
    yield part("conserve-bytes", 418, 420, [("used", "x25"), ("left", "x27"), ("delta", "x15")],
               dict(next_used="x25", next_left="x27"),
               [lt(0, delta), le(delta, left), le(used, sub(U64, left))],
               [eq(result("next_left"), sub(left, delta)), eq(result("next_used"), add(used, delta)),
                lt(result("next_left"), left), lt(used, result("next_used")),
                eq(add(result("next_left"), result("next_used")), add(used, left))],
               [Case(dict(used=u, left=l, delta=d), dict(next_used=u+d, next_left=l-d))
                for u, l, d in ((0, U64, 1), (U64-1, 1, 1), (0, 8192, 8192), (1, 65536, 1024))])


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, {"planner": (["native-source.sh"], PLANNER)})
    reports = []
    for o, fixtures in checks():
        reports.append(run(z, env, tmp, binaries, o, fixtures))
        if o.name == "mandatory-or-hit":
            bad = replace(o, spec={**o.spec, "ensures": [
                eq(result("pick"), band(shr(param("mask"), param("position")), 1))]})
            control = run(z, env, tmp, binaries, bad, [], negative=True)
    return dict(zero=ZERO_VERSION, image=digest(binaries["planner"][1]),
                local=reports, negative_control=control)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path)
    args = p.parse_args()
    with TemporaryDirectory() as directory:
        report = verify(Path(directory))
    if args.save:
        write(args.save, report)
    print(len(report["local"]), "proved fragments,",
          sum(r["cases"] for r in report["local"]), "spec examples")
