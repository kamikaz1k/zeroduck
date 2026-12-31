"""Local contracts for the pinned analytics images. Not a whole-query proof."""

import argparse
import subprocess
import sys
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory

from cases import U64, Case
from images import digest, require, write
from index_creation import fragment, run
from specs import add, band, bor, choose, eq, le, lt, mul, param, result, sub
from toolchain import ROOT, ZERO_VERSION, proof_env, zero

sys.path.insert(0, str(ROOT / "benchmarks/analytics"))
from qa_native import IMAGES

MAX = (1 << 63) - 1
MASK = (1 << 32) - 1


def checks():
    a, b = param("prior"), param("added")
    out = result("combined")
    for name, pc, incoming in (("posting-union", 68, "x4"), ("keep-unindexed", 73, "x1")):
        yield fragment(
            "qa-route",
            name,
            pc,
            pc + 1,
            [("prior", "x2"), ("added", incoming)],
            {"combined": "x2"},
            [],
            [eq(out, bor(a, b)), eq(band(out, a), a), eq(band(out, b), b)],
            [
                Case({"prior": i, "added": j}, {"combined": i | j})
                for i, j in ((0, 0), (1, 2), (1, 1 << 63), (U64, 1), (3, 3))
            ],
        )

    h, byte = param("hash"), param("byte")
    for image, pc, register in (("qa-bind", 860, "x8"), ("qa-exec", 916, "x3")):
        yield fragment(
            image,
            "string-step-" + image,
            pc,
            pc + 3,
            [("hash", "x0"), ("byte", register)],
            {"next": "x0"},
            [le(h, MASK), le(byte, 255)],
            [eq(result("next"), band(add(mul(h, 31), byte), MASK))],
            [
                Case({"hash": i, "byte": j}, {"next": (i * 31 + j) & MASK})
                for i in (0, 1, 1 << 31, MASK)
                for j in (0, 32, 128, 255)
            ],
        )

    left, right, total = param("left"), param("right"), result("total")
    yield fragment(
        "qa-exec",
        "defined-count",
        1080,
        1081,
        [("left", "x6"), ("right", "x5")],
        {"total": "x6"},
        [le(1, left), le(1, right), le(right, MAX), le(left, sub(MAX, right))],
        [eq(total, add(left, right)), lt(left, total), lt(right, total), le(total, MAX)],
        [
            Case({"left": i, "right": j}, {"total": i + j})
            for i, j in ((1, 1), (7, 101), (1 << 32, 1), (1, MAX - 1))
        ],
    )
    # Modulo 2**128. The following signed overflow branch is outside this slice.
    lo, hi, addlo, addhi = map(param, ("lo", "hi", "addlo", "addhi"))
    carry = choose(lt(add(lo, addlo), lo), 1, 0)
    yield fragment(
        "qa-exec",
        "sum-carry",
        1088,
        1090,
        [("lo", "x10"), ("hi", "x11"), ("addlo", "x8"), ("addhi", "x9")],
        {"low": "x10", "high": "x11"},
        [],
        [eq(result("low"), add(lo, addlo)), eq(result("high"), add(add(hi, addhi), carry))],
        [
            Case(
                {"lo": i, "hi": j, "addlo": k, "addhi": l},
                {"low": (i + k) & U64, "high": (j + l + ((i + k) >> 64)) & U64},
            )
            for i, j, k, l in (
                (0, 0, 0, 0),
                (U64, U64, 1, 0),
                (U64, 0, 1, 0),
                (U64, U64, U64, U64),
                (3, 4, 5, 6),
            )
        ],
    )

    pos, offset, n, read = map(param, ("pos", "offset", "remaining", "read"))
    yield fragment(
        "qa-exec",
        "spill-progress",
        1313,
        1316,
        [("pos", "x1"), ("offset", "x3"), ("remaining", "x2"), ("read", "x0")],
        {"dest": "x1", "file": "x3", "left": "x2"},
        [le(1, read), le(read, n), le(n, 65536), le(pos, sub(U64, n)), le(offset, 1 << 40)],
        [
            eq(result("dest"), add(pos, read)),
            eq(result("file"), add(offset, read)),
            eq(result("left"), sub(n, read)),
            lt(result("left"), n),
            eq(add(result("dest"), result("left")), add(pos, n)),
            eq(add(result("file"), result("left")), add(offset, n)),
        ],
        [
            Case(
                {"pos": i, "offset": j, "remaining": k, "read": l},
                {"dest": i + l, "file": j + l, "left": k - l},
            )
            for i, j, k, l in (
                (0, 0, 1, 1),
                (8200, 1 << 40, 65536, 7),
                (U64 - 65536, 17, 65536, 65536),
            )
        ],
    )


def verify(tmp):
    z, env = zero(), proof_env(True)
    images = {}
    for name, expected in IMAGES.items():
        source = ROOT / "engine/sql/analytics" / (name.removeprefix("qa-") + ".hex")
        target = tmp / name
        subprocess.run(
            [z, "pack", "--file", source, "--out", target],
            check=True,
            cwd=tmp,
            stdout=subprocess.PIPE,
        )
        raw = target.read_bytes()
        require(digest(raw) == "sha256:" + expected, name + " differs from deployed image")
        images[name] = (source, raw)

    reports = []
    for o, examples in checks():
        reports.append(run(z, env, tmp, images, o, examples))
        if o.name == "posting-union":
            bad = replace(
                o,
                spec={
                    **o.spec,
                    "requires": [eq(param("prior"), 1), eq(param("added"), 2)],
                    "ensures": [eq(result("combined"), param("prior"))],
                },
            )
            control = run(z, env, tmp, images, bad, [], negative=True)
    return {
        "zero": ZERO_VERSION,
        "images": {k: digest(b) for k, (_, b) in images.items()},
        "local": reports,
        "negative_control": control,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--save", type=Path)
    args = parser.parse_args()
    with TemporaryDirectory() as folder:
        report = verify(Path(folder))
    if args.save:
        write(args.save, report)
    print(len(report["local"]), "fragments,", sum(r["cases"] for r in report["local"]), "examples")
