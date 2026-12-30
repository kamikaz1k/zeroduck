"""Local contracts for S13. Repack the two real ELFs before proving any fragment."""

import argparse
from dataclasses import replace
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

import stream_proofs
from cases import U64, Case
from images import digest, write
from index_creation import fragment, images, run
from specs import add, band, buf, choose, eq, le, load, lt, mul, param, result, shr, sub
from toolchain import ZERO_VERSION, proof_env, zero

START = 14208
MAX = (1 << 63) - 1
PROGRAMS = {
    "partial": (
        ["../sql/scatter/source.sh", "partial"],
        "a260671c6c6cb4f69dd213915b2ad23398bf6d4575cc68a5ca79db02cb1bbff2",
    ),
    "gather": (
        ["../sql/scatter/source.sh", "gather"],
        "f190744074f0c417c89bf61b0bb8d846dfee3342903477de6f56bdb76fe39da5",
    ),
}


def piece(image, name, pc, end, *args):
    return fragment(image, name, START + pc, START + end, *args)


def checks():
    # Only reuse contracts that are on the common path. The worker bypasses
    # rank-window. A gatherer never executes the ordinary file countdown.
    for image in PROGRAMS:
        for o, samples in stream_proofs.checks():
            if o.name in ("probe-slot", "merge-count", "add-to-slot", "probe-mask") or (
                image == "gather" and o.name == "rank-window"
            ):
                yield replace(o, image=image, name=image + "-" + o.name), samples

    n, size = param("n"), param("size")
    yield piece(
        "partial",
        "non-null-pairs",
        818,
        819,
        [("n", "x1")],
        {"pairs": "x1"},
        [le(1, n)],
        [eq(result("pairs"), sub(n, 1)), lt(result("pairs"), n)],
        [Case({"n": i}, {"pairs": i - 1}) for i in (1, 2, 8193, MAX)],
    )
    yield piece(
        "partial",
        "next-record",
        830,
        831,
        [("size", "x26")],
        {"end": "x26"},
        [le(size, 65520), eq(band(size, 15), 0)],
        [
            eq(result("end"), add(size, 16)),
            le(result("end"), 65536),
            eq(band(result("end"), 15), 0),
            lt(size, result("end")),
        ],
        [Case({"size": i}, {"end": i + 16}) for i in (0, 48, 64, 65520)],
    )

    yield piece(
        "gather",
        "next-task",
        814,
        815,
        [("n", "x19")],
        {"next_id": "x19"},
        [lt(n, MAX)],
        [eq(result("next_id"), add(n, 1)), lt(n, result("next_id")), le(result("next_id"), MAX)],
        [Case({"n": i}, {"next_id": i + 1}) for i in (0, 1, 16, 65536, 1 << 32, MAX - 1)],
    )
    yield piece(
        "gather",
        "body-size",
        848,
        849,
        [("size", "x20")],
        {"body": "x20"},
        [le(48, size), eq(band(size, 15), 0)],
        [eq(result("body"), sub(size, 48)), lt(result("body"), size), eq(band(result("body"), 15), 0)],
        [Case({"size": i}, {"body": i - 48}) for i in (48, 64, 65536, U64 - 15)],
    )
    yield piece(
        "gather",
        "pair-count",
        851,
        852,
        [("size", "x20")],
        {"pairs": "x20"},
        [eq(band(size, 15), 0)],
        [eq(result("pairs"), shr(size, 4)), eq(mul(result("pairs"), 16), size)],
        [Case({"size": i}, {"pairs": i // 16}) for i in (0, 16, 65536, U64 - 15)],
    )
    for pc, label, acc, inc in [
        (829, "row-count", "x22", "x15"),
        (831, "valid-count", "x23", "x2"),
        (859, "null-count", "x3", "x15"),
    ]:
        yield piece(
            "gather",
            label,
            pc,
            pc + 1,
            [("n", acc), ("size", inc)],
            {"total": acc},
            [le(n, sub(U64, size))],
            [eq(result("total"), add(n, size)), le(n, result("total")), le(size, result("total"))],
            [
                Case({"n": i, "size": j}, {"total": i + j})
                for i, j in [(0, 0), (23, 37), (0, U64), (1 << 32, 1), (U64 - 1, 1)]
            ],
        )

    # Arithmetic is modulo 2^128. The following b.vs (outside this fragment)
    # separately rejects signed overflow and is checked in the native tests.
    lo, hi, low, high = map(param, ("lo", "hi", "low", "high"))
    carry = choose(lt(add(lo, low), lo), 1, 0)
    yield piece(
        "gather",
        "sum-with-carry",
        840,
        842,
        [("lo", "x24"), ("hi", "x25"), ("low", "x15"), ("high", "x2")],
        {"left": "x24", "right": "x25"},
        [],
        [eq(result("left"), add(lo, low)), eq(result("right"), add(add(hi, high), carry))],
        [
            Case(
                {"lo": i, "hi": j, "low": k, "high": l},
                {"left": (i + k) & U64, "right": (j + l + ((i + k) >> 64)) & U64},
            )
            for i, j, k, l in [
                (1, 0, 2, 0),
                (U64, 5, 1, 1),
                (U64, U64, 1, 0),
                (0, 0, U64, U64),
                (1 << 63, 0, 1 << 63, 0),
            ]
        ],
    )
    # Split-pair input must return both lanes in wire order.
    yield piece(
        "gather",
        "split-pair",
        928,
        929,
        [(buf("pair", 16), "x12")],
        {"first": "x15", "second": "x2"},
        [],
        [eq(result("first"), load("pair", 0, 64)), eq(result("second"), load("pair", 8, 64))],
        [
            Case({"pair": pack("<QQ", i, j)}, {"first": i, "second": j})
            for i, j in [(1, 48), (0, MAX), (U64, 1), (U64 - 1, U64)]
        ],
    )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    local = []
    for spec, examples in checks():
        local.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "next-task":
            bad = replace(spec, spec={**spec.spec, "ensures": [eq(result("next_id"), param("n"))]})
            control = run(z, env, tmp, binaries, bad, [], negative=True)
    return {
        "zero": ZERO_VERSION,
        "images": {k: digest(b) for k, (_, b) in binaries.items()},
        "local": local,
        "negative_control": control,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path)
    a = p.parse_args()
    with TemporaryDirectory() as folder:
        report = verify(Path(folder))
    if a.save:
        write(a.save, report)
    print(
        len(report["local"]),
        "proved fragments,",
        sum(v["cases"] for v in report["local"]),
        "spec examples",
    )
