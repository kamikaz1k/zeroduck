"""Local instruction contracts for signed keys, tree addressing and list I/O."""

import argparse
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import Case, U64
from images import digest, write
from index_creation import fragment, images, run, HEADER
from specs import add, band, choose, eq, le, lt, mul, param, result, shr, sub
from toolchain import ZERO_VERSION, proof_env, zero

PROGRAMS = {
    "ingest64": (
        ["-c", "cat ingest64.hex"],
        "d6b035ec98e5f87363ad227127ba49767904ddaf2e077b7466216fd473ad82ac",
    ),
    "tree-sql": (
        ["tree64-source.sh", "sql"],
        "8e5355192193c5b646331eb45b9533de9969da19884478c5395d6d6d9a990090",
    ),
    "tree-ids": (
        ["tree64-source.sh", "ids"],
        "ba38ab68c845251727414a514ad9e6d3e34fd27712b13445c0bafaa34d27878d",
    ),
    "tree-local": (
        ["tree64-source.sh", "local"],
        "3d4c50571b78811d24b1b295cc9421791aef5ca352a252988871affd55595d3d",
    ),
}
BIND = 18551 - HEADER // 4
TREE = BIND + 156
POST = 64 + 124
SIGN = 1 << 63
KEYS = (0, 1, 15, (1 << 32) + 15, (126 << 32) + 15, SIGN - 1, SIGN, SIGN + 1, U64)


def checks():
    n, base, extra = map(param, ("rows", "base", "validity"))
    yield fragment(
        "ingest64",
        "capture-size",
        33,
        36,
        [("rows", "x24"), ("base", "x19"), ("validity", "x25")],
        dict(size="x2", bits="x26"),
        [le(n, 1 << 20), le(extra, 1 << 17), le(base, U64 - 9 * (1 << 20))],
        [
            eq(result("size"), add(mul(n, 8), extra)),
            le(result("size"), (8 << 20) + (1 << 17)),
            eq(result("bits"), add(base, mul(n, 8))),
            le(base, result("bits")),
        ],
        [
            Case(dict(rows=i, base=b, validity=v), dict(size=8 * i + v, bits=b + 8 * i))
            for i in (0, 1, 122880, 1 << 20)
            for b in (0, 1 << 36)
            for v in (0, (i + 7) // 8)
        ],
    )

    key, shift = param("key"), param("shift")
    for name, pc, reg in (("bias", 47, "x10"), ("restore", 113, "x13")):
        # A half-turn in modular arithmetic flips precisely the high bit.
        yield fragment(
            "ingest64",
            name + "-signed64",
            pc,
            pc + 1,
            [("key", reg)],
            dict(value=reg),
            [],
            [eq(result("value"), add(key, SIGN))],
            [Case(dict(key=k), dict(value=k ^ SIGN)) for k in KEYS],
        )
    for name, pc, reg in (("histogram64", 67, "x14"), ("scatter64", 85, "x16")):
        yield fragment(
            "ingest64",
            name,
            pc,
            pc + 2,
            [("key", reg), ("shift", "x11")],
            dict(digit="x14"),
            [le(shift, 48), eq(band(shift, 15), 0)],
            [eq(result("digit"), band(shr(key, shift), 65535)), lt(result("digit"), 65536)],
            [
                Case(dict(key=k, shift=s), dict(digit=(k >> s) & 65535))
                for k in KEYS
                for s in (0, 16, 32, 48)
            ],
        )

    lo, hi = param("low"), param("high")
    yield fragment(
        "tree-sql",
        "lower-bound-midpoint",
        TREE + 74,
        TREE + 76,
        [("low", "x13"), ("high", "x17")],
        dict(mid="x1"),
        [lt(lo, hi), le(hi, 512)],
        [eq(result("mid"), shr(add(lo, hi), 1)), le(lo, result("mid")), lt(result("mid"), hi)],
        [
            Case(dict(low=start, high=end), dict(mid=(start + end) // 2))
            for end in (1, 2, 511, 512)
            for start in (0, end - 1)
        ],
    )
    for size in (16, 64):
        yield fragment(
            "tree-sql",
            "record-address-" + str(size),
            TREE + 86,
            TREE + 87,
            [("base", "x15"), ("slot", "x13"), ("stride", "x16")],
            dict(address="x2"),
            [le(base, U64 - 512 * size), lt(param("slot"), 512), eq(param("stride"), size)],
            [
                eq(result("address"), add(base, mul(param("slot"), size))),
                le(base, result("address")),
                le(add(result("address"), size), add(base, 512 * size)),
            ],
            [
                Case(dict(base=b, slot=i, stride=size), dict(address=b + i * size))
                for b in (0, 1 << 32, 59_000_000_000_000)
                for i in (0, 1, 511)
            ],
        )

    count = param("count")
    widths = (1, 63, 64, 65, 256, 1023, 1024)
    yield fragment(
        "tree-local",
        "local-map-length",
        BIND + 107,
        BIND + 109,
        [("count", "x27")],
        dict(size="x2"),
        [le(1, count), le(count, 1024)],
        [eq(result("size"), add(32, mul(count, 8))), le(result("size"), 3 * 4096)],
        [Case(dict(count=i), dict(size=32 + 8 * i)) for i in widths],
    )
    yield fragment(
        "tree-local",
        "local-list-length",
        BIND + 302,
        BIND + 303,
        [("count", "x28")],
        dict(size="x2"),
        [le(1, count), le(count, 1024)],
        [eq(result("size"), mul(count, 8)), le(result("size"), 2 * 4096)],
        [Case(dict(count=i), dict(size=8 * i)) for i in widths],
    )
    yield fragment(
        "tree-local",
        "local-path-buffer",
        BIND + 309,
        BIND + 310,
        [("base", "x19")],
        dict(buf="x4"),
        [le(base, U64 - (1 << 21))],
        [
            eq(result("buf"), add(base, 0x1F0000)),
            le(base, result("buf")),
            le(add(result("buf"), 1024 * 8), add(base, 1 << 21)),
        ],
        [Case(dict(base=i), dict(buf=i + 0x1F0000)) for i in (0, 1 << 32, U64 - (1 << 21))],
    )

    yield fragment(
        "tree-ids",
        "posting-bytes",
        POST + 29,
        POST + 30,
        [("count", "x14")],
        dict(size="x21"),
        [le(1, count), le(count, 131072)],
        [eq(result("size"), mul(count, 8)), le(result("size"), 1 << 20)],
        [Case(dict(count=i), dict(size=8 * i)) for i in (1, 30, 1023, 1024, 1025, 131072)],
    )
    left, chunk = param("left"), param("chunk")
    yield fragment(
        "tree-ids",
        "bounded-read",
        POST + 40,
        POST + 42,
        [("left", "x24"), ("chunk", "x25")],
        dict(size="x2"),
        [le(1, left), le(left, 1 << 20), eq(chunk, 8192)],
        [
            eq(result("size"), choose(lt(left, chunk), left, chunk)),
            le(result("size"), 8192),
            le(1, result("size")),
            le(result("size"), left),
        ],
        [
            Case(dict(left=i, chunk=8192), dict(size=min(i, 8192)))
            for i in (1, 8, 8191, 8192, 8193, 1 << 20)
        ],
    )
    start, buf = param("start"), param("buf")
    yield fragment(
        "tree-ids",
        "consume-exactly",
        POST + 49,
        POST + 52,
        [("start", "x20"), ("buf", "x23"), ("left", "x24"), ("chunk", "x2")],
        dict(next_off="x20", next_buf="x23", remaining="x24"),
        [
            le(1, chunk),
            le(chunk, 8192),
            le(chunk, left),
            le(left, 1 << 20),
            le(start, SIGN - 1),
            le(buf, U64 - (1 << 20)),
        ],
        [
            eq(result("next_off"), add(start, chunk)),
            eq(result("next_buf"), add(buf, chunk)),
            eq(result("remaining"), sub(left, chunk)),
            lt(result("remaining"), left),
            eq(add(result("next_buf"), result("remaining")), add(buf, left)),
        ],
        [
            Case(
                dict(start=a, buf=64, left=n, chunk=min(n, 8192)),
                dict(next_off=a + min(n, 8192), next_buf=64 + min(n, 8192), remaining=max(n - 8192, 0)),
            )
            for a in (0, 1 << 32, 59_000_000_000_000)
            for n in (8, 8192, 8200, 1 << 20)
        ],
    )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    reports = []
    for o, examples in checks():
        reports.append(run(z, env, tmp, binaries, o, examples))
        if o.name == "histogram64":
            # A realistic lost-high-word bug on the third radix pass.
            truncated = band(param("key"), (1 << 32) - 1)
            wrong = replace(
                o,
                spec={
                    **o.spec,
                    "requires": o.spec["requires"]
                    + [eq(param("key"), SIGN + (1 << 32) + 15), eq(param("shift"), 32)],
                    "ensures": [eq(result("digit"), band(shr(truncated, param("shift")), 65535))],
                },
            )
            control = run(z, env, tmp, binaries, wrong, [], negative=True)
    return dict(
        zero=ZERO_VERSION,
        images={k: digest(b) for k, (_, b) in binaries.items()},
        local=reports,
        negative_control=control,
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--save", type=Path)
    args = p.parse_args()
    with TemporaryDirectory() as directory:
        report = verify(Path(directory))
    if args.save:
        write(args.save, report)
    print(
        len(report["local"]),
        "proved fragments,",
        sum(r["cases"] for r in report["local"]),
        "spec examples",
    )
