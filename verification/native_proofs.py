"""Small conditional contracts over the actual native CLI and counted-file reader.

The solver checks address, capacity, progression and routing arithmetic.
Atomicity, system calls, SQL semantics and the complete loop invariants are
outside these straight-line slices. Use the native Linux and emulator tests
for those behaviors.
"""
import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import Case, U64
from images import digest, write
from index_creation import fragment, images, run
from specs import add, band, eq, le, lt, mul, param, result, sub
from toolchain import ZERO_VERSION, proof_env, zero

PROGRAMS = {
    "native-cli": (["../sql/native/source.sh"],
                   "b2da5f8c38758ee228bc7b39def54b927c0379f5113c1242af385a99fd23241f"),
    "stream-wide": (["../sql/stream/wide.sh"],
                    "216f012ad420795d37cfd654fb8b0d7436fea167501503b056b9068bc16ed7a2"),
}
# Source offsets count from the start of the raw ELF. The fragment
# runner numbers instructions from the first word after its 176-byte header.
SPILL = 21494 - 44
SETS = {"native-cli": 21834 - 44, "stream-wide": 60208//4 - 44}
MIB = 1 << 20


def spill(name, start, end, *args):
    return fragment("native-cli", name, SPILL+start, SPILL+end, *args)


def checks():
    part, base = param("part"), param("base")
    head, charge = result("head"), result("charge")
    yield spill(
        "log-slot", 36, 39, [("base", "x0"), ("part", "x1")], dict(head="x5", charge="x6"),
        [le(base, U64 - 2048), lt(part, 64)],
        [eq(head, add(add(base, 256), mul(part, 16))), eq(charge, add(head, 8)),
         le(add(charge, 8), add(base, 2048))],
        [Case(dict(base=p, part=i), dict(head=p+256+16*i, charge=p+264+16*i))
         for p in (0, U64 - 2048) for i in (0, 1, 63)],
    )
    # Proposed reservation, before comparing it with the query-wide cap.
    tail, payload = param("tail"), param("payload")
    end = result("end")
    yield spill(
        "log-reservation", 48, 50, [("tail", "x3"), ("payload", "x2")], dict(end="x3"),
        [le(tail, 1 << 40), le(1, payload), le(payload, 8*MIB)],
        [eq(end, add(add(tail, payload), 16)), lt(tail, end), le(end, (1 << 40)+8*MIB+16)],
        [Case(dict(tail=t, payload=n), dict(end=t+n+16))
         for t, n in ((0, 8), (16, 4096), (1 << 40, 8*MIB))],
    )
    limit = param("end")
    yield spill(
        "log-write-extent", 66, 68, [("end", "x3"), ("payload", "x2")],
        dict(start="x3", total="x2"),
        [le(1, payload), le(payload, 8*MIB), le(add(payload, 16), limit)],
        [eq(result("total"), add(payload, 16)), lt(result("start"), limit),
         eq(add(result("start"), result("total")), limit)],
        [Case(dict(end=t, payload=n), dict(start=t-n-16, total=n+16))
         for t, n in ((24, 8), (9001, 4096), (1 << 40, 8*MIB))],
    )
    pos, offset, left, step = map(param, ("pos", "offset", "left", "step"))
    for name, pc in (("log-write-progress", 76), ("log-read-progress", 272)):
        yield spill(
            name, pc, pc+3, [("pos", "x1"), ("offset", "x3"), ("left", "x2"), ("step", "x0")],
            dict(nextpos="x1", file="x3", remaining="x2"),
            [le(1, step), le(step, left), le(left, 8*MIB+16), le(pos, sub(U64, left)),
             le(offset, 1 << 40)],
            [eq(result("nextpos"), add(pos, step)), eq(result("file"), add(offset, step)),
             lt(result("remaining"), left), eq(add(result("remaining"), step), left),
             eq(add(result("file"), result("remaining")), add(offset, left))],
            [Case(dict(pos=p, offset=o, left=n, step=k), dict(nextpos=p+k, file=o+k, remaining=n-k))
             for p, o, n, k in ((0, 0, 1, 1), (123, 1 << 40, 8*MIB+16, 4096), (U64-16, 99, 16, 15))],
        )
    # Recompute after a failed store-exclusive may have destroyed w15.
    h, owner = param("hash"), result("owner")
    yield spill(
        "pair-owner", 187, 188, [("hash", "x4")], dict(owner="x15"), [],
        [eq(owner, band(h, 63)), lt(owner, 64)],
        [Case(dict(hash=k), dict(owner=k & 63)) for k in (0, 1, 63, 64, 65, 1 << 63, U64)],
    )
    slot, page = param("slot"), result("page")
    yield spill(
        "pair-page", 198, 201, [("base", "x12"), ("slot", "x11"), ("part", "x15")],
        dict(page="x12"),
        [le(base, U64-8*MIB), le(slot, 7*4096), eq(band(slot, 4095), 0), lt(part, 64)],
        [eq(page, add(add(add(base, 4*MIB), mul(slot, 128)), mul(part, 8192))),
         le(add(base, 4*MIB), page), le(add(page, 8192), add(base, 8*MIB))],
        [Case(dict(base=64, slot=4096*s, part=i), dict(page=64+4*MIB+(64*s+i)*8192))
         for s in (0, 3, 7) for i in (0, 63)],
    )
    # Each link consumes a strictly positive part of the private suffix.
    # Link addresses do not have to decrease in reservation order.
    yield spill(
        "chain-progress", 325, 327, [("left", "x10"), ("offset", "x3"), ("payload", "x2")],
        dict(remaining="x10", start="x3"),
        [le(1, payload), le(payload, left), le(left, 8*MIB), le(payload, offset)],
        [lt(result("remaining"), left), eq(add(result("remaining"), payload), left),
         lt(result("start"), offset), eq(add(result("start"), payload), offset)],
        [Case(dict(left=n, offset=o, payload=k), dict(remaining=n-k, start=o-k))
         for n, o, k in ((8, 8, 8), (8*MIB, 1 << 40, 4096), (8*MIB, 8*MIB, 8*MIB))],
    )
    # One contiguous region per reducer. The local counter cache ends
    # below 33 MiB. Prefix and suffix are independently capped at 8 MiB.
    yield spill(
        "reduce-staging", 293, 296, [("base", "x26")], dict(stage="x17", dest="x1"),
        [le(base, U64-49*MIB)],
        [eq(result("stage"), add(base, 33*MIB)), eq(result("dest"), result("stage")),
         le(add(result("dest"), 16*MIB), add(base, 49*MIB))],
        [Case(dict(base=p), dict(stage=p+33*MIB, dest=p+33*MIB)) for p in (0, U64-49*MIB)],
    )
    # A mixed join filter uses one descriptor per term. Counting
    # separators in the validated integer expression gives the bound.
    pc = SETS["native-cli"]
    both, commas = map(param, ("both", "commas"))
    terms = result("terms")
    yield fragment(
        "native-cli", "join-term-count", pc+224, pc+226,
        [("both", "x3"), ("commas", "x4")], dict(terms="x1"),
        [le(both, 65535), le(commas, 65535), lt(add(both, commas), 65536)],
        [eq(terms, add(add(both, commas), 1)), le(1, terms), le(terms, 65536)],
        [Case(dict(both=a, commas=c), dict(terms=a+c+1))
         for a, c in ((1, 1), (16, 0), (1, 65534), (65535, 0))],
    )
    yield fragment(
        "native-cli", "join-term-size", pc+228, pc+229,
        [("terms", "x1")], dict(extent="x1"),
        [le(1, param("terms")), le(param("terms"), 65536)],
        [eq(result("extent"), mul(param("terms"), 16)), le(16, result("extent")),
         le(result("extent"), MIB)],
        [Case(dict(terms=n), dict(extent=n*16)) for n in (1, 16, 17, 65536)],
    )
    # Both binaries contain the same list implementation at different
    # offsets. Check the exact bytes in each executable independently.
    size, mask, probe = map(param, ("size", "mask", "probe"))
    for name, pc in SETS.items():
        yield fragment(
            name, name+"-in-size", pc+24, pc+28, [("size", "x6")], dict(slots="x6", extent="x1"),
            [le(17, size), le(size, 65536)],
            [eq(result("slots"), mul(2, size)), eq(result("extent"), add(16, mul(size, 16))),
             le(result("extent"), MIB+16)],
            [Case(dict(size=n), dict(slots=n*2, extent=16+n*16)) for n in (32, 8192, 65536)],
        )
        yield fragment(
            name, name+"-in-probe", pc+88, pc+89, [("mask", "x1"), ("probe", "x3")],
            dict(index="x3"), [le(mask, 131071)],
            [eq(result("index"), band(mask, probe)), le(result("index"), mask)],
            [Case(dict(mask=m, probe=k), dict(index=m & k))
             for m in (63, 131071) for k in (0, m, m+1, 1 << 63, U64)],
        )
        yield fragment(
            name, name+"-in-address", pc+95, pc+96, [("base", "x2"), ("probe", "x3")],
            dict(address="x2"), [le(base, U64-MIB), lt(probe, 131072)],
            [eq(result("address"), add(base, mul(8, probe))),
             le(add(result("address"), 8), add(base, MIB))],
            [Case(dict(base=p, probe=i), dict(address=p+i*8))
             for p in (32, U64-MIB) for i in (0, 131071)],
        )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, programs=PROGRAMS)
    reports = []
    for spec, examples in checks():
        reports.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "pair-owner":
            # A contended store returns 1, but hash 64 belongs to owner 0.
            bad = replace(spec, spec={
                **spec.spec, "requires": [eq(param("hash"), 64)], "ensures": [eq(result("owner"), 1)],
            })
            control = run(z, env, tmp, binaries, bad, [], negative=True)
    return dict(zero=ZERO_VERSION, images={k: digest(v) for k, (_, v) in binaries.items()},
                local=reports, negative_control=control)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        report = verify(Path(folder))
    if args.save:
        write(args.save, report)
    print(len(report["local"]), "fragments,", sum(r["cases"] for r in report["local"]), "examples")
