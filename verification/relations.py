"""Local S18 proof obligations on the exact packaged relation image.

All PCs count from the first instruction. The overflow checks, control
flow and surrounding protocol also have executable tests. No whole-query
or distributed correctness claim is implied by these arithmetic slices.
"""

import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import U64, Case
from images import digest, write
from index_creation import fragment, images, run
from specs import add, band, bor, choose, eq, le, lt, mul, param, result, sub
from toolchain import ZERO_VERSION, proof_env, zero

PROGRAMS = {
    "relations": (
        ["../sql/exchange/source.sh"],
        "2a76b1dfd4d81ce9e25f601cf6327eb3773185c294730deeb3168d187ec7f043",
    )
}


def checks():
    a, b = param("a"), param("b")
    pairs = [
        (0, 1),
        (1, 2),
        (2, 3),
        (1 << 14, 1 << 13),
        (2**32 - 1, 2**32 - 1),
        (1 << 32, 1 << 32),
        (U64, 1),
        (U64, 2),
        (U64, U64),
    ]
    yield fragment(
        "relations",
        "join-high-u32",
        479,
        480,
        [("a", "x3"), ("b", "x5")],
        {"high": "x6"},
        [le(a, 2**32 - 1), le(b, 2**32 - 1)],
        [eq(result("high"), 0)],
        [Case(dict(a=x, b=y), dict(high=0)) for x, y in pairs if max(x, y) < 1 << 32],
    )
    yield fragment(
        "relations",
        "pair-count-low-word",
        481,
        482,
        [("a", "x3"), ("b", "x5")],
        {"count": "x3"},
        [],
        [eq(result("count"), mul(a, b))],
        [Case(dict(a=x, b=y), dict(count=(x * y) & U64)) for x, y in pairs],
    )
    shape, cursor = param("shape"), param("cursor")
    yield fragment(
        "relations",
        "reuse-identical-bag",
        502,
        504,
        [("shape", "x22"), ("cursor", "x20")],
        {"op": "x22", "right": "x24", "left": "x20"},
        [le(10, shape), le(shape, 11)],
        [
            eq(result("left"), cursor),
            eq(result("right"), cursor),
            eq(result("op"), choose(eq(shape, 10), 5, 6)),
        ],
        [
            Case(dict(shape=n, cursor=j), dict(op=n - 5, left=j, right=j))
            for n in (10, 11)
            for j in (0, 48, U64)
        ],
    )
    for name, pc in (("join-accumulator", 484), ("final-accumulator", 662)):
        total = result("total")
        yield fragment(
            "relations",
            name,
            pc,
            pc + 1,
            [("a", "x29"), ("b", "x3")],
            {"total": "x29"},
            [],
            [
                eq(total, add(a, b)),
                eq(choose(lt(total, a), 1, 0), choose(lt(sub(U64, a), b), 1, 0)),
            ],
            [Case(dict(a=x, b=y), dict(total=(x + y) & U64)) for x, y in pairs],
        )
    # The bit assignments must be independent, even when both keys use
    # value_count. The grammar constrains when each instruction is used.
    op = param("operation")
    bound = result("bound")
    for name, pc, bit in (("left-column", 894, 16), ("right-column", 904, 32)):
        yield fragment(
            "relations",
            name,
            pc,
            pc + 1,
            [("operation", "x12")],
            {"bound": "x12"},
            [lt(op, bit)],
            [eq(bound, bor(op, bit)), eq(band(bound, bit - 1), op)],
            [Case(dict(operation=n), dict(bound=n | bit)) for n in range(bit)],
        )
    # A grouped join emits a 48-byte header and 16-byte key/count
    # records. Under the same 64 MiB import bound used by the image,
    # compare the cursor with the last legal record start, then account
    # for the 48-byte displacement on the following pair store.
    base, end, used, room = map(param, ("base", "end", "used", "room"))
    cap = 1 << 26
    cases = [
        (x, n, m)
        for x in (0, U64 - cap)
        for n in (64, 112, cap)
        for m in (0, n - 64, n - 48)
    ]
    yield fragment(
        "relations",
        "product-space",
        927,
        929,
        [("base", "x19"), ("end", "x21"), ("used", "x28")],
        {"room": "x6"},
        [
            le(base, U64 - cap),
            le(add(base, 64), end),
            le(end, add(base, cap)),
            le(used, cap),
        ],
        [
            eq(add(result("room"), 64), sub(end, base)),
            eq(
                choose(le(used, result("room")), 1, 0),
                choose(le(add(used, 64), sub(end, base)), 1, 0),
            ),
        ],
        [Case(dict(base=x, end=x + n, used=m), dict(room=n - 64)) for x, n, m in cases],
    )
    yield fragment(
        "relations",
        "product-address",
        931,
        932,
        [("base", "x27"), ("used", "x28"), ("room", "x6")],
        {"pointer": "x6"},
        [le(base, U64 - cap), le(used, room), le(room, cap - 64)],
        [
            eq(result("pointer"), add(base, used)),
            le(base, add(result("pointer"), 48)),
            lt(add(result("pointer"), 63), add(base, add(room, 64))),
        ],
        [
            Case(dict(base=x, room=n - 64, used=m), dict(pointer=x + m))
            for x, n, m in cases
            if m <= n - 64
        ],
    )
    top = U64 // 10
    yield fragment(
        "relations",
        "decimal-overflow-word",
        648,
        649,
        [("a", "x3"), ("b", "x6")],
        {"high": "x7"},
        [eq(b, 10)],
        [eq(choose(eq(result("high"), 0), 1, 0), choose(le(a, top), 1, 0))],
        [
            Case(dict(a=x, b=10), dict(high=(x * 10) >> 64))
            for x in (0, 1, top - 1, top, top + 1, U64)
        ],
    )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    local = []
    for spec, examples in checks():
        local.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "pair-count-low-word":
            # Deliberately replace multiplication with addition. Both
            # independent solvers must find a real return counterexample.
            bad = replace(
                spec,
                spec={
                    **spec.spec,
                    "ensures": [eq(result("count"), add(param("a"), param("b")))],
                },
            )
            control = run(z, env, tmp, binaries, bad, [], negative=True)
    return dict(
        zero=ZERO_VERSION,
        images={k: digest(raw) for k, (_, raw) in binaries.items()},
        local=local,
        negative_control=control,
    )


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
