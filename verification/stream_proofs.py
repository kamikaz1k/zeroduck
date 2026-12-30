"""Local contracts for the exact packed stream image, with an intentionally false merge rule."""

import argparse
from dataclasses import replace
from pathlib import Path
from struct import pack
from tempfile import TemporaryDirectory

from cases import Case, U64
from images import digest, write
from index_creation import fragment, images, run
from specs import add, any_of, band, buf, choose, eq, le, load, lt, mul, param, result, sub
from toolchain import ZERO_VERSION, proof_env, zero

PROGRAMS = {
    "stream": (
        ["../sql/stream/source.sh"],
        "c89e1968a6212250c6bc318fa65f87fb22bdaeffcf0b0c1dc909fd59b4c33f33",
    )
}
START = 14208
MAX_COUNT = (1 << 63) - 1


def piece(name, pc, end, *args):
    return fragment("stream", name, START + pc, START + end, *args)


def checks():
    left = load("state", 0, 64)
    yield piece(
        "consume-one",
        26,
        29,
        [(buf("state", 8, "readwrite"), "x28")],
        dict(remaining="x9"),
        [le(1, left), le(left, MAX_COUNT)],
        [
            eq(result("remaining"), sub(left, 1)),
            lt(result("remaining"), left),
            eq(load("state", 0, 64, "post"), result("remaining")),
        ],
        [
            Case(dict(state=pack("<Q", i)), dict(remaining=i - 1), post=dict(state=pack("<Q", i - 1)))
            for i in (1, 2, 65535, 65536, 1000000, MAX_COUNT)
        ],
    )

    n, digit = param("prefix"), param("digit")
    yield piece(
        "decimal-step",
        62,
        64,
        [("prefix", "x13"), ("digit", "x11")],
        dict(value="x13"),
        [le(digit, 9), le(n, MAX_COUNT // 10), any_of(lt(n, MAX_COUNT // 10), le(digit, 7))],
        [
            eq(result("value"), add(mul(n, 10), digit)),
            le(result("value"), MAX_COUNT),
            le(n, result("value")),
        ],
        [
            Case(dict(prefix=i, digit=j), dict(value=i * 10 + j))
            for i, j in ((0, 0), (6553, 6), (100000, 0), (MAX_COUNT // 10, 7))
        ],
    )

    h, mask, base = map(param, ("hash", "mask", "base"))
    yield piece(
        "probe-slot",
        139,
        141,
        [("hash", "x1"), ("mask", "x3"), ("base", "x30")],
        dict(slot="x1"),
        [le(mask, (4 << 20) - 16), eq(band(mask, 15), 0), le(base, U64 - (4 << 20))],
        [
            eq(result("slot"), add(base, band(h, mask))),
            le(base, result("slot")),
            le(add(result("slot"), 16), add(base, 4 << 20)),
            eq(band(sub(result("slot"), base), 15), 0),
        ],
        [
            Case(dict(hash=i, mask=m, base=b), dict(slot=b + (i & m)))
            for i in (0, 1, U64, 0x67893487653423)
            for b in (0, 1 << 40)
            for m in (16, 112, (4 << 20) - 16)
        ],
    )

    a, b = param("pending"), param("incoming")
    yield piece(
        "merge-count",
        521,
        522,
        [("pending", "x21"), ("incoming", "x23")],
        dict(total="x21"),
        [le(1, a), le(1, b), le(a, sub(U64, b))],
        [eq(result("total"), add(a, b)), lt(a, result("total")), lt(b, result("total"))],
        [
            Case(dict(pending=i, incoming=j), dict(total=i + j))
            for i, j in ((20, 37), (1, 1), (1 << 32, 1), (MAX_COUNT, MAX_COUNT + 1))
        ],
    )

    old = load("bucket", 8, 64)
    yield piece(
        "add-to-slot",
        154,
        156,
        [(buf("bucket", 16), "x1"), ("incoming", "x2")],
        dict(total="x2"),
        [le(1, b), le(old, sub(U64, b))],
        [eq(result("total"), add(old, b)), lt(old, result("total"))],
        [
            Case(dict(bucket=pack("<QQ", U64, i), incoming=j), dict(total=i + j))
            for i, j in ((0, 1), (1, 122880), (1 << 32, 1), (U64 - 1, 1))
        ],
    )

    off, ptr, length, done = map(param, ("offset", "cursor", "length", "done"))
    for name, pc in (("pread-progress", 368), ("pwrite-progress", 298)):
        yield piece(
            name,
            pc,
            pc + 3,
            [("offset", "x3"), ("cursor", "x1"), ("length", "x2"), ("done", "x0")],
            dict(next_off="x3", next_cursor="x1", left="x2"),
            [
                le(1, done),
                le(done, length),
                le(length, 65536),
                le(ptr, U64 - 65536),
                le(off, MAX_COUNT - 65536),
            ],
            [
                eq(result("next_off"), add(off, done)),
                eq(result("next_cursor"), add(ptr, done)),
                eq(result("left"), sub(length, done)),
                lt(result("left"), length),
                eq(add(result("next_cursor"), result("left")), add(ptr, length)),
                eq(add(result("next_off"), result("left")), add(off, length)),
            ],
            [
                Case(
                    dict(offset=i, cursor=8192, length=j, done=k),
                    dict(next_off=i + k, next_cursor=8192 + k, left=j - k),
                )
                for i in (0, 1 << 32, MAX_COUNT - 65536)
                for j in (8, 15, 16, 65536)
                for k in (1, j)
            ],
        )

    for name, pc, num, reg, capreg, out, limit in (
        ("merge-width", 413, 3, "x10", "x11", "x11", 8),
        ("block-width", 457, 3, "x4", "x5", "x2", 65536),
    ):
        take = choose(lt(length, limit), length, limit)
        yield piece(
            name,
            pc,
            pc + num,
            [("length", reg), ("limit", capreg)],
            dict(take=out, left=reg),
            [le(1, length), eq(param("limit"), limit)],
            [
                eq(result("take"), take),
                le(1, result("take")),
                le(result("take"), limit),
                eq(result("left"), sub(length, take)),
                lt(result("left"), length),
            ],
            [
                Case(dict(length=i, limit=limit), dict(take=min(i, limit), left=max(0, i - limit)))
                for i in (1, limit - 1, limit, limit + 1, 1 << 40, U64)
            ],
        )

    limit = param("limit")
    yield piece(
        "rank-window",
        559,
        561,
        [("length", "x20"), ("limit", "x1")],
        dict(take="x20"),
        [le(1, length), le(length, 131072), le(1, limit)],
        [
            eq(result("take"), choose(lt(length, limit), length, limit)),
            le(result("take"), length),
            le(result("take"), limit),
            le(1, result("take")),
        ],
        [
            Case(dict(length=n, limit=k), dict(take=min(n, k)))
            for n in (1, 8192, 131072)
            for k in (1, 10, 131072, U64)
        ],
    )

    size = param("size")
    yield piece(
        "group-total",
        634,
        635,
        [("size", "x1")],
        dict(groups="x1"),
        [le(24, size), eq(band(size, 15), 8)],
        [eq(add(mul(result("groups"), 16), 8), size), le(1, result("groups"))],
        [Case(dict(size=16 * n + 8), dict(groups=n)) for n in (1, 131072, 200000, 1 << 40)],
    )

    groups = param("groups")
    yield piece(
        "probe-mask",
        111,
        117,
        [("groups", "x13")],
        dict(mask="x1"),
        [le(1, groups), le(groups, 131072)],
        [
            eq(band(result("mask"), 15), 0),
            le(result("mask"), (4 << 20) - 16),
            le(mul(groups, 32), add(result("mask"), 16)),
            eq(band(result("mask"), add(result("mask"), 16)), 0),
        ],
        [
            Case(dict(groups=i), dict(mask=((1 << (2 * i - 1).bit_length()) - 1) * 16))
            for i in (1, 2, 3, 7, 8, 9, 131071, 131072)
        ],
    )


def verify(tmp):
    z, env = zero(), proof_env(True)
    binaries = images(z, tmp, PROGRAMS)
    reports = []
    for spec, examples in checks():
        reports.append(run(z, env, tmp, binaries, spec, examples))
        if spec.name == "merge-count":
            bad = replace(
                spec,
                spec={
                    **spec.spec,
                    "requires": spec.spec["requires"]
                    + [eq(param("pending"), 20), eq(param("incoming"), 37)],
                    "ensures": [eq(result("total"), param("pending"))],
                },
            )
            control = run(z, env, tmp, binaries, bad, [], negative=True)
    return dict(
        zero=ZERO_VERSION,
        images={k: digest(b) for k, (_, b) in binaries.items()},
        local=reports,
        negative_control=control,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        report = verify(Path(folder))
    if args.save:
        write(args.save, report)
    print(
        len(report["local"]),
        "proved fragments,",
        sum(r["cases"] for r in report["local"]),
        "spec examples",
    )
