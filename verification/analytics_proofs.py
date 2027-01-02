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
from specs import add, any_of, band, bor, choose, eq, le, lt, mul, op, param, result, shl, shr, sub
from toolchain import ROOT, ZERO_VERSION, proof_env, zero

sys.path.insert(0, str(ROOT / "benchmarks/analytics"))
from qa_native import IMAGES

MAX = (1 << 63) - 1
MASK = (1 << 32) - 1


def checks():
    # Wire and decoded data share a fixed extent. The decoder begins
    # beyond both the default watermark and the final aligned input byte.
    end, mark = param("end"), param("mark")
    start = result("start")
    yield fragment(
        "qa-exec", "frame-alignment", 4729, 4733,
        [("end", "x22"), ("mark", "x23")], {"start": "x23"},
        [le(end, sub(U64, 15)), eq(band(mark, 15), 0)],
        [le(end, start), le(mark, start), eq(band(start, 15), 0),
         le(start, choose(le(end, mark), mark, add(end, 15)))],
        [Case(dict(end=i, mark=j), dict(start=max(j, (i + 15) & ~15)))
         for j in (29 << 20, U64 - 15) for i in (0, j - 1, j, U64 - 15)],
    )
    # A column receives one eight-byte value and one validity byte per
    # row. Its input starts after the frame. These instructions compute
    # the end pointer before the independent check against +93 MiB.
    cursor, rows = param("cursor"), param("rows")
    stop, valid, values = result("stop"), result("valid"), result("values")
    yield fragment(
        "qa-exec", "column-vector-end", 478, 481,
        [("cursor", "x23"), ("rows", "x27")],
        {"values": "x28", "valid": "x29", "stop": "x23"},
        [le(rows, 1 << 20), le(cursor, U64 - (9 << 20))],
        [eq(values, cursor), eq(valid, add(cursor, mul(8, rows))),
         eq(stop, add(cursor, mul(9, rows))), le(values, valid), le(valid, stop)],
        [Case(dict(cursor=p, rows=n), dict(values=p, valid=p + n * 8, stop=p + n * 9))
         for p in ((93 << 20) - 9, (93 << 20) - 8, U64 - (9 << 20))
         for n in (1, 1 << 20)],
    )
    # A PLAIN Parquet Boolean page has ceil(non-null values / 8) bytes.
    rows, base = param("present"), param("base")
    stop = result("stop")
    n = sub(stop, base)
    yield fragment(
        "qa-exec", "boolean-bytes", 4295, 4297,
        [("present", "x14"), ("base", "x0")], {"stop": "x0"},
        [le(rows, 1 << 20), le(base, U64 - 131072)],
        [le(base, stop), le(n, 131072), le(rows, mul(n, 8)), le(mul(n, 8), add(rows, 7))],
        [Case(dict(present=i, base=16), dict(stop=16+(i+7)//8))
         for i in (0, 1, 7, 8, 9, 1048575, 1048576)],
    )
    # The padded header leaves one extra slot for a second relation.
    # r2240 and r2408 check the SQL and name budgets separately. This
    # slice covers the schema offset before the long-name pool is added.
    count, base, tail = param("fields"), param("arena"), param("tail")
    extra = mul(choose(lt(count, 62), 0, sub(count, 62)), 64)
    yield fragment(
        "qa-bind", "schema-extent", 2294, 2299,
        [("fields", "x11"), ("arena", "x19"), ("tail", "x2")], {"sql": "x10", "more": "x2"},
        [le(1, count), le(count, 32768), le(base, U64 - (20 << 20)), le(tail, 49152)],
        [eq(result("sql"), add(add(base, 0x201000), extra)), eq(result("more"), add(tail, extra)),
         le(add(result("sql"), 256 << 10), add(base, 0x450000)),
         le(result("more"), 0x20b080)],
        [Case(dict(fields=i, arena=16, tail=49152), dict(sql=0x201010+k, more=49152+k))
         for i in (1, 61, 62, 63, 64, 511, 512, 513, 1445, 4095, 4096, 4097, 32768)
         for k in [max(0, i-62)*64]],
    )
    names, start, more = map(param, ("names", "start", "more"))
    yield fragment(
        "qa-bind", "name-pool-end", 2371, 2373,
        [("start", "x10"), ("names", "x11"), ("more", "x2")], {"sql": "x10", "tail": "x2"},
        [le(names, 192 << 10), le(start, U64 - (256 << 10)), le(more, 0x20b080)],
        [eq(result("sql"), add(start, names)), le(add(result("sql"), 65536), add(start, 256 << 10)),
         eq(result("tail"), add(more, names)), le(result("tail"), 0x23c000)],
        [Case(dict(start=s, names=n, more=m), dict(sql=s+n, tail=m+n))
         for s, n, m in ((4096, 0, 0), (123, 59001, 49152), (U64-(256 << 10), 192 << 10, 0x20b080))],
    )
    # Field zero is reserved. Even exact page multiples need another
    # byte, and every vector must fit its own nine-page allocation.
    for image, pc, src, dst in (("qa-bind", 2428, "x3", "x9"), ("qa-exec", 4736, "x9", "x10")):
        extent = result("extent")
        yield fragment(
            image, "field-vector-" + image, pc, pc+3, [("fields", src)], {"extent": dst},
            [le(64, count), le(count, 32768)],
            [lt(count, extent), le(extent, 9 << 12), eq(band(extent, 4095), 0),
             le(extent, add(count, 4096))],
            [Case(dict(fields=n), dict(extent=(n // 4096 + 1)*4096))
             for n in (64, 512, 513, 4095, 4096, 4097, 32767, 32768)],
        )
    encoded = param("encoded")
    yield fragment(
        "qa-exec", "join-split", 2377, 2378, [("encoded", "x0")], {"split": "x9"},
        [le(band(encoded, 65535), 32768), le(encoded, 65536 + 32768)],
        [eq(result("split"), choose(lt(encoded, 65536), encoded, sub(encoded, 65536)))],
        [Case(dict(encoded=n+kind), dict(split=n))
         for n in (0, 1, 1023, 1024, 1025, 32768) for kind in (0, 65536)],
    )
    # Both sides of a spill must accept a whole indivisible record.
    stride, slot = param("stride"), result("slot")
    for name, pc, last, src, dst in (
        ("spill-cursor-width", 4748, 4752, "x2", "x6"),
        ("spill-buffer-width", 4756, 4759, "x26", "x27"),
    ):
        yield fragment(
            "qa-exec", name, pc, last, [("stride", src)], {"slot": dst},
            [le(32, stride), le(stride, 2 << 20)],
            [eq(slot, choose(le(stride, 65536), 65536, stride)),
             le(stride, slot), le(slot, 2 << 20), le(shl(slot, 3), 16 << 20)],
            [Case(dict(stride=n), dict(slot=max(n, 65536)))
             for n in (32, 65504, 65536, 65568, 2 << 20)],
        )
    # Packing preserves both the number of bytes and the frame bound.
    # Preconditions describe the state before copying any label bytes.
    used, left = param("used"), param("left")
    staged, rest, take = result("staged"), result("rest"), result("take")
    yield fragment(
        "qa-exec", "pack-labels", 4012, 4020,
        [("stride", "x14"), ("used", "x6"), ("left", "x12"), ("addr", "x15")],
        {"staged": "x6", "rest": "x12", "take": "x5", "dest": "x4"},
        [le(64, stride), le(stride, 2 << 20), lt(used, sub(stride, 16)),
         le(1, left), le(left, 64 << 20), le(param("addr"), U64 - (2 << 20))],
        [lt(used, staged), lt(rest, left), eq(add(rest, take), left), eq(add(used, take), staged),
         le(add(staged, 16), stride), any_of(eq(rest, 0), eq(add(staged, 16), stride)),
         eq(result("dest"), add(add(param("addr"), 16), used)),
         le(add(result("dest"), take), add(param("addr"), stride))],
        [Case(dict(stride=s, used=u, left=n, addr=128),
              dict(staged=u+k, rest=n-k, take=k, dest=144+u))
         for s, u, n in ((64, 47, 1), (128, 55, 57), (65920, 0, 85),
                         (65920, 65875, 85), (2 << 20, 0, 64 << 20))
         for k in [min(n, s-16-u)]],
    )
    # The discovery pass reuses the ordinary lexer. For a matched slot in
    # 1..63, retain all previous selections and set exactly the requested bit.
    slot, old = param("slot"), param("old")
    selected = result("selected")
    yield fragment(
        "qa-bind", "wide-field-mask", 2161, 2164,
        [("slot", "x14"), ("old", "x17")], {"selected": "x17"},
        [le(1, slot), le(slot, 63)],
        [eq(selected, bor(old, shl(1, slot))), eq(band(selected, old), old),
         eq(band(selected, 1), band(old, 1))],
        [Case({"slot": i, "old": v}, {"selected": v | (1 << i)})
         for i, v in [(1, 0), (31, 2), (32, 6), (62, 0), (63, 2), (63, U64)]],
    )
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
    for name, start in (("spill-progress", 1313), ("spill-reload", 4202), ("spill-rewrite", 4549)):
        yield fragment(
            "qa-exec",
            name, start, start + 3,
            [("pos", "x1"), ("offset", "x3"), ("remaining", "x2"), ("read", "x0")],
            {"dest": "x1", "file": "x3", "left": "x2"},
            [le(1, read), le(read, n), le(n, 16 << 20), le(pos, sub(U64, n)), le(offset, 1 << 40)],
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
                    (8200, 1 << 40, 16 << 20, 7),
                    (U64 - 65536, 17, 65536, 65536),
                )
            ],
        )


    # Each block receives an intersected byte range. The final block
    # need not be a full block, but it must always make progress.
    size, before, span = map(param, ("size", "before", "span"))
    after = result("after")
    yield fragment(
        "qa-exec", "merge-cursor", 4581, 4584,
        [("size", "x1"), ("before", "x4"), ("span", "x0")], {"after": "x4"},
        [lt(before, size), le(size, 1 << 40), le(1, span), le(span, 1 << 40)],
        [lt(before, after), le(after, size),
         eq(after, choose(lt(add(before, span), size), add(before, span), size))],
        [Case(dict(size=n, before=i, span=k), dict(after=min(n, i + k)))
         for n, i, k in ((32, 0, 32), (96, 0, 64), (96, 64, 64), (1 << 40, (1 << 40)-1, 1 << 40))],
    )
    # Maximum worker frame, rows per group and build slice are independent.
    a, b = param("header"), param("row_word")
    yield fragment(
        "qa-exec", "lookup-window", 4315, 4318,
        [("header", "x1"), ("row_word", "x2")], {"first": "x4", "bytes": "x1", "rows": "x2"},
        [], [eq(result("first"), shr(a, 32)), eq(result("bytes"), band(a, MASK)),
             eq(result("rows"), band(b, MASK))],
        [Case(dict(header=(i << 32) + k, row_word=(n << 32) + n), dict(first=i, bytes=k, rows=n))
         for i, k, n in ((0, 1, 1), (1, 9 << 20, 3), (1048575, 7, 1 << 20), (MASK, MASK, MASK))],
    )
    # Rounding an allocation cannot take bytes reserved for sorted runs.
    needed, free, runs = map(param, ("needed", "free", "runs"))
    taken, balance = result("taken"), result("balance")
    yield fragment(
        "qa-exec", "scratch-rounding", 4373, 4380,
        [("needed", "x2"), ("free", "x4"), ("runs", "x5")], {"taken": "x2", "balance": "x4"},
        [le(1, needed), le(needed, free), le(free, 1 << 40), le(runs, 1 << 40)],
        [le(needed, taken), le(taken, free), le(taken, add(needed, 65535)),
         le(runs, balance), eq(add(balance, taken), add(free, runs))],
        [Case(dict(needed=n, free=k, runs=r), dict(taken=t, balance=k+r-t))
         for n, k, r in ((1, 65536, 0), (1, 33, 1), (65537, 90000, 42), (64 << 20, 1 << 40, 1))
         for t in [min(k, (n+65535) & ~65535)]],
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
