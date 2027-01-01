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
from specs import add, any_of, band, bor, choose, eq, le, lt, mul, op, param, result, shr, sub
from toolchain import ROOT, ZERO_VERSION, proof_env, zero

sys.path.insert(0, str(ROOT / "benchmarks/analytics"))
from qa_native import IMAGES

MAX = (1 << 63) - 1
MASK = (1 << 32) - 1


def checks():
    # Unsigned length minus four selects exactly 4..8 bytes. If selected,
    # the two reads start at offsets 0 and d <= 4. They touch every byte
    # and the second ends exactly at the logical end of the string.
    n, offset = param("size"), result("offset")
    yield fragment(
        "qa-exec", "string-in-tail", 3904, 3905,
        [("size", "x1")], {"offset": "x4"}, [],
        [eq(offset, sub(n, 4)),
         eq(choose(le(offset, 4), 1, 0), choose(lt(n, 4), 0, choose(le(n, 8), 1, 0))),
         any_of(lt(4, offset), eq(add(offset, 4), n))],
        [Case({"size": t}, {"offset": (t - 4) & U64})
         for t in (0, 1, 3, 4, 5, 7, 8, 9, U64)],
    )
    # Physical dictionary codes live inside a frame. A pointer only picks
    # a memo slot. The following address and epoch comparisons remain
    # dynamic checks. Likewise the intern hash is not an equality witness.
    ptr, slot = param("pointer"), result("slot")
    yield fragment(
        "qa-exec", "string-memo-slot", 3642, 3643,
        [("pointer", "x0")], {"slot": "x4"}, [],
        [eq(slot, band(shr(ptr, 2), 16383)), le(add(mul(slot, 32), 24), 512 << 10)],
        [Case({"pointer": p}, {"slot": (p >> 2) & 16383})
         for p in (0, 3, 4, 65535, 65536, (1 << 33) + 1, U64)],
    )
    h = param("hash")
    yield fragment(
        "qa-exec", "string-intern-slot", 3696, 3697,
        [("hash", "x3")], {"slot": "x3"}, [],
        [eq(slot, band(h, 65535)), le(add(mul(slot, 4), 4), 256 << 10)],
        [Case({"hash": p}, {"slot": p & 65535}) for p in (0, 1, 65535, 65536, U64)],
    )
    # The base is biased backwards by one record to reserve code zero.
    # Each assumption on the ID is local, not a proof of the allocator.
    base, idx, addr = param("base"), param("id"), result("address")
    for stage, pc, reg, source, dest in (
        ("match", 3699, "x11", "x1", "x12"),
        ("insert", 3718, "x11", "x1", "x12"),
        ("emit", 3773, "x5", "x9", "x9"),
    ):
        yield fragment(
            "qa-exec", "string-label-" + stage, pc, pc + 1,
            [("base", reg), ("id", source)], {"address": dest},
            [le(base, U64 - (2 << 20) - 64), le(1, idx), le(idx, 32768)],
            [eq(addr, add(base, mul(idx, 64))), le(add(base, 64), addr),
             le(add(addr, 64), add(base, (2 << 20) + 64))],
            [Case({"base": b, "id": i}, {"address": b + (i << 6)})
             for b, i in ((0, 1), (109 << 20, 32767), (U64 - (2 << 20) - 64, 32768))],
        )
    # The fallback covers exactly length+1 in 10..57, inclusive. Subtraction
    # underflow for NULL and inline values must not select a long string.
    tag, delta = param("tag"), result("delta")
    yield fragment(
        "qa-exec", "string-inline-tag", 3802, 3803,
        [("tag", "x5")], {"delta": "x7"}, [],
        [eq(delta, sub(tag, 10)),
         eq(choose(lt(delta, 48), 1, 0), choose(lt(tag, 10), 0, choose(le(tag, 57), 1, 0)))],
        [Case({"tag": t}, {"delta": (t - 10) & U64})
         for t in (0, 1, 9, 10, 57, 58, 64, U64)],
    )
    # Keep three unconditional arithmetic proofs separate so the solver
    # never has to expand a chain of 64-bit additions and subtractions.
    # The two vector inequalities are conditional on dispatch. They do
    # not prove the following CCMP, vector load, store or copy loop.
    cur, dist, size, limit = map(param, ("cursor", "distance", "size", "limit"))
    src, stop, room = map(result, ("source", "stop", "room"))
    yield fragment(
        "qa-exec", "zstd-match-source", 3575, 3576,
        [("cursor", "x21"), ("distance", "x13")], {"source": "x2"},
        [le(1, dist), le(dist, cur)],
        [eq(src, sub(cur, dist)), lt(src, cur), any_of(lt(dist, 16), le(add(src, 16), cur))],
        [Case(dict(cursor=c, distance=d), dict(source=c-d))
         for c, d in ((1,1), (15,15), (16,16), (31,17), (U64,16), (U64,U64))],
    )
    yield fragment(
        "qa-exec", "zstd-match-end", 3576, 3577,
        [("cursor", "x21"), ("size", "x14")], {"stop": "x3"},
        [le(cur, MAX), le(3, size), le(size, 64 << 20)],
        [eq(stop, add(cur, size)), lt(cur, stop)],
        [Case(dict(cursor=c, size=n), dict(stop=c+n))
         for c, n in ((0,3), (16,3), (31,17), (MAX,64 << 20))],
    )
    end = param("end")
    yield fragment(
        "qa-exec", "zstd-match-room", 3577, 3578,
        [("end", "x3"), ("limit", "x22")], {"room": "x4"},
        [le(end, limit)],
        [eq(room, sub(limit, end)), any_of(lt(room, 15), le(add(end, 15), limit))],
        [Case(dict(end=e, limit=e+r), dict(room=r))
         for e, r in ((0,0), (0,15), (17,14), (U64-15,15), (U64-1,1), (U64,0))],
    )
    # Check the two deployed instruction ranges independently. The 20-bit
    # address only selects a chain. Equality still uses the full key.
    key, slot = param("key"), result("slot")
    for phase, pc in (("build", 2456), ("probe", 2517)):
        yield fragment(
            "qa-exec", "join-bucket-" + phase, pc, pc + 2,
            [("key", "x0")], {"slot": "x12"}, [],
            [eq(slot, band(op("bitxor", key, shr(key, 32)), (1 << 20) - 1)),
             lt(mul(slot, 4), 4 << 20)],
            [Case({"key": k}, {"slot": (k ^ (k >> 32)) % (1 << 20)})
             for k in (0, 1, (1 << 20) + 1, (1 << 32) + 1, U64, 1 << 63, MAX)],
        )
    # Assuming the header reservation succeeded and prior links point
    # backwards, converting a fresh record address to u32 loses no bits.
    base, pos = param("base"), param("pos")
    link = result("link")
    yield fragment(
        "qa-exec", "join-link", 2459, 2460,
        [("base", "x8"), ("pos", "x9")], {"link": "x4"},
        [le(base, U64 - (68 << 20)), le(add(base, 4 << 20), pos),
         le(pos, add(base, (68 << 20) - 12))],
        [eq(link, band(link, MASK)), eq(add(base, link), pos), le(4 << 20, link),
         le(add(link, 12), 68 << 20)],
        [Case({"base": start, "pos": start + offset}, {"link": offset})
         for start, offset in ((0, 4 << 20), (1 << 32, (4 << 20) + 13),
                               (U64 - (68 << 20), (68 << 20) - 12))],
    )
    a, b = param("prior"), param("added")
    out = result("combined")
    # Three-valued truth order 0 = FALSE, 1 = UNKNOWN, 2 = TRUE.
    # These slices cover the reduction, independently of predicate parsing.
    truth = param("truth")
    yield fragment(
        "qa-exec", "sql-not", 2216, 2218, [("truth", "x3")], {"combined": "x3"},
        [le(truth, 2)],
        [eq(out, choose(eq(truth, 1), 1, choose(eq(truth, 0), 2, 0))), le(out, 2)],
        [Case({"truth": i}, {"combined": 2 - i}) for i in range(3)],
    )
    operator = param("operator")
    yield fragment(
        "qa-exec", "sql-and-or", 2221, 2226,
        [("prior", "x5"), ("added", "x3"), ("operator", "x4")], {"combined": "x3"},
        [le(a, 2), le(b, 2), le(1, operator), le(operator, 2)],
        [eq(out, choose(eq(operator, 1), choose(le(a, b), a, b), choose(le(a, b), b, a))),
         le(out, 2)],
        [Case({"prior": i, "added": j, "operator": k},
              {"combined": (min if k == 1 else max)(i, j)})
         for k in (1,2) for i in range(3) for j in range(3)],
    )
    # Scope ends before the unsupported-scale branch, which is tested separately.
    yield fragment(
        "qa-bind", "product-scale", 1334, 1335,
        [("prior", "x5"), ("added", "x6")], {"combined": "x1"},
        [le(a, 18), le(b, 18)],
        [eq(out, add(a,b)), le(out, 36), le(a,out), le(b,out)],
        [Case({"prior": i, "added": j}, {"combined": i+j})
         for i,j in ((0,0), (2,2), (4,2), (0,18), (9,10), (18,18))],
    )
    # Check signed absolute value, including INT64_MIN, and the actual
    # exclusive DECIMAL coefficient limit loaded by the execution image.
    coefficient = param("coefficient")
    yield fragment(
        "qa-exec", "decimal-magnitude", 2045, 2050,
        [("coefficient", "x0")], {"magnitude": "x4", "limit": "x6"}, [],
        [eq(result("magnitude"), choose(lt(coefficient, 1 << 63), coefficient, sub(0,coefficient))),
         eq(result("limit"), 10**18)],
        [Case({"coefficient": i & U64}, {"magnitude": abs(i), "limit": 10**18})
         for i in (0, -1, 1, 10**18-1, 10**18, -(10**18), MAX, -(1 << 63))],
    )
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
        if name == "qa-exec":
            combined = tmp / "exec.hex"
            combined.write_bytes(subprocess.check_output(["bash", source.with_name("executor-source.sh")]))
            source = combined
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
