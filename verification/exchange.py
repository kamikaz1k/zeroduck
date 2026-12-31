"""Prove local obligations on the pinned peer exchange, with a falsification control."""

import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import U64, Case
from images import digest, write
from index_creation import fragment, images, run
from specs import add, band, choose, eq, le, lt, mul, param, result, shr
from toolchain import ZERO_VERSION, proof_env, zero

PROGRAMS = {
    "route": (
        ["-c", "cat ../sql/exchange/route.hex"],
        "8c472f6675cdb45c0d42edc4cdac1807559a0beb0035d30d002d75167f347bd3",
    )
}
NULL = (1 << 63) - 1
FACTOR = 0x9E3779B97F4A7C15


def checks():
    key, mask, null, factor = map(param, ("key", "mask", "null", "factor"))
    yield fragment(
        "route",
        "owner",
        180,
        185,
        [("key", "x2"), ("mask", "x24"), ("null", "x25"), ("factor", "x26")],
        {"slot": "x10"},
        [le(mask, 3), eq(null, NULL), eq(factor, FACTOR)],
        [
            eq(
                result("slot"),
                choose(eq(key, NULL), 0, band(shr(mul(key, FACTOR), 62), mask)),
            ),
            le(result("slot"), mask),
            lt(result("slot"), 4),
        ],
        [
            Case(
                dict(key=k, mask=m, null=NULL, factor=FACTOR),
                dict(slot=0 if k == NULL else (((k * FACTOR) & U64) >> 62) & m),
            )
            for k in (0, 1, 2, 3, (1 << 31) - 1, NULL, 1 << 63, U64)
            for m in (0, 1, 3)
        ],
    )
    owner, base, stride = map(param, ("slot", "base", "stride"))
    for name, start in (("binary-offset", 137), ("csv-offset", 154)):
        yield fragment(
            "route",
            name,
            start,
            start + 2,
            [("slot", "x10"), ("base", "x27"), ("stride", "x28")],
            {"out": "x11"},
            [
                le(owner, 3),
                le(64, stride),
                le(stride, 1 << 26),
                le(base, U64 - (1 << 28)),
            ],
            [
                eq(result("out"), add(base, mul(stride, owner))),
                le(base, result("out")),
                lt(result("out"), add(base, mul(stride, 4))),
            ],
            [
                Case(dict(slot=i, base=b, stride=s), dict(out=b + i * s))
                for i in range(4)
                for b in (0, U64 - (1 << 28))
                for s in (64, 1 << 26)
            ],
        )
    cursor, index = map(param, ("cursor", "i"))
    yield fragment(
        "route",
        "cursor",
        288,
        289,
        [("cursor", "x22"), ("i", "x12")],
        {"pos": "x11"},
        [le(index, 3), le(cursor, U64 - 256)],
        [
            eq(result("pos"), add(cursor, mul(64, index))),
            le(cursor, result("pos")),
            le(add(result("pos"), 40), add(cursor, 256)),
        ],
        [
            Case(dict(cursor=b, i=i), dict(pos=b + 64 * i))
            for i in range(4)
            for b in (0, U64 - 256)
        ],
    )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    local = []
    for spec, examples in checks():
        local.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "owner":
            bad = replace(spec, spec={**spec.spec, "ensures": [eq(result("slot"), 0)]})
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
