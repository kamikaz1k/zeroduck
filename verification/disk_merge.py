"""Arithmetic contracts on the packed S18 disk operator, with a false control.

The frame bounds, heap slots, page positions and overflow predicates assume
their stated local preconditions. No proof here establishes the heap
invariant, correct SQL results or a particular kernel's writeback policy.
"""

import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import U64, Case
from images import digest, write
from index_creation import fragment, images, run
from specs import add, choose, eq, le, lt, mul, param, result, sub
from toolchain import ZERO_VERSION, proof_env, zero

PROGRAMS = {
    "external": (
        ["../sql/exchange/external.sh"],
        "eaa8aa783c05e6082bebcd062b732c4e5a2f387905517b2f6119392d713eec2e",
    ),
}
PAGE = 65536
PIECES = 1152
FILE = 512 << 20


def checks():
    a, b = param("a"), param("b")
    for label, pc, left, right in [
        ("sum-null-counts", 779, "x24", "x3"),
        ("sum-key-counts", 808, "x20", "x5"),
    ]:
        total = result("total")
        yield fragment(
            "external",
            label,
            pc,
            pc + 1,
            [("a", left), ("b", right)],
            {"total": left},
            [],
            [
                eq(total, add(a, b)),
                eq(choose(lt(total, a), 1, 0), choose(lt(sub(U64, a), b), 1, 0)),
            ],
            [
                Case(dict(a=x, b=y), dict(total=(x + y) & U64))
                for x, y in ((0, 0), (0, 1), (1, 1), (U64, 0), (U64, 1), (U64 - 1, 2), (U64, U64))
            ],
        )
    base, i = param("base"), param("i")
    end = result("end")
    yield fragment(
        "external",
        "bounded-frame",
        776,
        777,
        [("base", "x20"), ("i", "x1")],
        {"end": "x1"},
        [le(base, U64 - FILE), le(i, FILE)],
        [eq(end, add(base, i)), le(base, end), le(end, add(base, FILE))],
        [
            Case(dict(base=b, i=j), dict(end=b + j))
            for b in (0, U64 - FILE)
            for j in (0, 48, FILE)
        ],
    )
    # Every true slot is one-based. &heap[i] + sizeof(cursor) fits in
    # the second half of the allocated mapping, including the last slot.
    out = result("slot")
    for name, pc, index, reg in (
        ("initial-slot", 783, "x26", "x6"),
        ("sift-slot", 844, "x0", "x1"),
        ("last-slot", 812, "x26", "x6"),
        ("child-slot", 851, "x5", "x6"),
    ):
        yield fragment(
            "external",
            name,
            pc,
            pc + 1,
            [("base", "x25"), ("i", index)],
            {"slot": reg},
            [le(base, U64 - PAGE), le(1, i), le(i, PIECES)],
            [eq(out, add(base, mul(i, 16))), lt(base, out), le(add(out, 16), add(base, PAGE))],
            [
                Case(dict(base=b, i=j), dict(slot=b + j * 16))
                for b in (0, U64 - PAGE)
                for j in (1, 2, PIECES)
            ],
        )
    child = result("child")
    yield fragment(
        "external",
        "left-child",
        848,
        849,
        [("i", "x0")],
        {"child": "x5"},
        [le(1, i), le(i, PIECES)],
        [eq(child, mul(2, i)), lt(i, child), le(add(child, 1), 2 * PIECES + 1)],
        [Case(dict(i=j), dict(child=2 * j)) for j in (1, 2, PIECES // 2, PIECES)],
    )
    for name, pc in (("product-page", 709), ("merged-page", 824)):
        used = result("used")
        yield fragment(
            "external",
            name,
            pc,
            pc + 1,
            [("i", "x28")],
            {"used": "x28"},
            [le(i, PAGE - 16)],
            [eq(used, add(i, 16)), lt(i, used), le(used, PAGE)],
            [Case(dict(i=j), dict(used=j + 16)) for j in (0, 16, 4096, PAGE - 16)],
        )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    local = []
    for spec, examples in checks():
        local.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "initial-slot":
            # Confuse the 16-byte cursor with an 8-byte pointer.
            bad = replace(
                spec,
                spec={
                    **spec.spec,
                    "ensures": [eq(result("slot"), add(param("base"), mul(param("i"), 8)))],
                },
            )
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
    args = p.parse_args()
    with TemporaryDirectory() as folder:
        report = verify(Path(folder))
    if args.save:
        write(args.save, report)
    print(
        len(report["local"]),
        "proved fragments,",
        sum(v["cases"] for v in report["local"]),
        "spec examples",
    )
