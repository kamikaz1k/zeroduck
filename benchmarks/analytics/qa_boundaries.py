"""Differential capacity study. Generate each file once for all three readers.

Run with the workspace interpreter on the host. The guest mode needs only the
standard library and ZeroDuck. Inputs are local, fresh and never served.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SUM = "SELECT SUM(id) FROM t"
RANK = "SELECT id, COUNT(*) FROM t GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 1"
ALL = "SELECT id, COUNT(*) FROM t GROUP BY 1 ORDER BY 1"
TEXT = "SELECT s, COUNT(*) FROM t GROUP BY 1 ORDER BY 1"
PREFIX = "SELECT COUNT(*) FROM t WHERE starts_with(s, 'a')"
csv.field_size_limit(16 << 20)
SIDE = ("cli", "card", "many", "token", "bytekey", "dimension", "winners", "pair")


def labels():
    # Aa and BB have equal polynomial hashes. Include a proper prefix,
    # escaped CSV, multibyte UTF-8 and values spanning a transfer batch.
    base = "a" * 56
    return [base + x for x in ("Aa", "BB", "A", "", "é", '"\n' * 1025, "ü" * 32741)]


def separated(width, rows):
    """One intervening unrequested column between consecutive read grants."""
    import pyarrow as pa
    table = pa.table({f"c{i}": [i + j for j in range(rows)] for i in range(width * 2)})
    layer = [f"c{i * 2}" for i in range(width)]
    while len(layer) > 1:
        layer = ["(" + "+".join(layer[i:i + 2]) + ")" for i in range(0, len(layer), 2)]
    return table, "SELECT SUM(" + layer[0] + ") FROM t"


def inputs(selected=None):
    import pyarrow as pa

    def ids(n):
        return pa.table({"id": pa.array(range(n), type=pa.int32())})

    for n, g in [(43689, 1), (43690, 1), (43691, 1), (43691, 16), (43691, 17)]:
        yield f"rank-{n}-{g}", ids(n), {"row_group_size": (n + g - 1) // g}, [RANK, ALL]
    for n in (65535, 65536, 65537):
        yield f"reply-{n}", ids(n), {}, ["SELECT id FROM t"]
    for width, n in ((341, 3), (256, 4), (205, 5)):
        table, sql = separated(width, n)
        yield f"grants-{width*n}", table, {"row_group_size": 1}, [sql]
    for n in (56, 57, 4096, (1 << 20) - 1, 1 << 20, (1 << 20) + 1):
        if not selected or f"bytekey-{n}".startswith(tuple(selected)):
            label = "z" * n
            data = pa.table({"id": [1, 2, 3], "s": [label, "end", label]})
            yield f"bytekey-{n}", data, {}, ["SELECT s, COUNT(*) FROM t GROUP BY 1"]
    for mode, limit in (("distinct", 131072), ("duplicate", 1048576)):
        for n in (limit - 1, limit, limit + 1):
            name = f"dimension-{mode}-{n}"
            if selected and not name.startswith(tuple(selected)):
                continue
            fact = pa.table({"id": pa.array([1, 2], pa.int32()), "amount": [4, 8]})
            if mode == "distinct":
                dim = pa.table({"fk": pa.array(range(n), pa.int32())})
                sql = "SELECT COUNT(*),SUM(amount) FROM t JOIN d ON id=fk"
            else:
                dim = pa.table({"fk": pa.repeat(pa.scalar(1, pa.int32()), n),
                                "attribute": pa.array((i % 2 for i in range(n)), pa.int32())})
                sql = ("SELECT attribute,COUNT(*),SUM(amount) FROM t JOIN d ON id=fk "
                       "GROUP BY 1 ORDER BY 1")
            yield name, fact, {"other": dim}, [sql]
    for n in (510, 512, 513, 65537):
        yield f"runs-{n}", ids(n), {}, [ALL, RANK]
    # Same physical files, SQL, and oracle for three ZeroDuck front ends.
    for n in (31, 32, 33):
        yield f"cli-measures-{n}", ids(8), {}, ["SELECT " + ",".join(["SUM(id)"] * n) + " FROM t"]
    for n in (15, 16, 17):
        yield f"cli-in-{n}", ids(40), {}, [
            "SELECT SUM(id) FROM t WHERE id IN (" + ",".join(map(str, range(n))) + ")"]
    for n in (131071, 131072, 131073):
        if not selected or f"card-{n}".startswith(tuple(selected)):
            yield f"card-{n}", ids(n), {}, ["SELECT id, COUNT(*) FROM t GROUP BY id"]
    for n in (63, 64, 65, 1023, 1024, 1025):
        yield f"many-{n}", ids(n), {"row_group_size": 1}, [SUM, SUM + f" WHERE id={n-1}"]
    for n in (8187, 8191, 8192):
        # The final term excludes zero. A count catches truncation.
        # SELECT SUM ( id ) FROM t WHERE + 4n-1 tokens.
        count = (n - 7) // 4
        query = "SELECT COUNT(id) FROM t WHERE " + " AND ".join(["id>=0"] * (count-1) + ["id>=1"])
        query += ";" * (n - 7 - 4*count)
        yield f"token-{n}", ids(3), {}, [query]
    for n in (131071, 131072, 131073):
        # Separate LIMIT admission from the number of distinct keys.
        yield f"winners-{n}", ids(3), {}, [RANK.removesuffix("1") + str(n)]
    for n in (63, 64, 65):
        # Unique frequencies make cutoff membership deterministic even
        # without a secondary ORDER BY key in the composite path.
        keys = [k for k in range(1, 67) for _ in range(k)]
        table = pa.table({"id": pa.array([k // 2 for k in keys] + [1], pa.int32()),
                          "s": ["alpha" if k % 2 else "beta" for k in keys] + ["skip"]})
        yield f"pair-{n}", table, {}, [
            f"SELECT id,s,COUNT(*) FROM t WHERE s<>'skip' GROUP BY 1,2 ORDER BY 3 DESC LIMIT {n}"]
    # One 96-byte record for each distinct id. Vary the run size across
    # the old per-process limits without increasing the total disk budget.
    for n in (524287, 524288, 524289, 699050, 699051, 786432):
        if not selected or f"spill-{n}".startswith(tuple(selected)):
            yield f"spill-{n}", ids(n), {}, [RANK]
    if not selected or any(f"passes-ordered-{size}".startswith(tuple(selected)) for size in (128, 256)):
        # Force 257 normalized blocks with 8,388,609 cyclic keys, very
        # little input and only 131 actual groups. Every merge level
        # must preserve exact counts. No large output or remote traffic.
        piece = pa.array(([None] + list(range(130))) * 512, type=pa.int32())
        full, tail = divmod((1 << 23) + 1, len(piece))
        repeated = pa.chunked_array([piece] * full + [piece.slice(0, tail)])
        assert len(repeated) == (1 << 23) + 1
        for size in (128, 256):
            yield f"passes-ordered-{size}", pa.table({"id": repeated}), {
                "use_dictionary": True, "compression": "snappy", "disk": 3074
            }, [ALL]
    if not selected or "spill-wide".startswith(tuple(selected)):
        # 16,352-byte records outgrow 16 MiB of input space at row 1,027.
        cols = ", ".join(f"id + {i} AS a{i}" for i in range(255))
        group = ", ".join(f"a{i}" for i in range(255))
        for n in (1026, 1027, 4105):
            yield f"spill-wide-{n}", ids(n), {}, [
                f"SELECT {cols}, COUNT(*) FROM t GROUP BY {group} ORDER BY 1 DESC LIMIT 2"
            ]
    for delta in (-1, 0, 1):
        values = ["a" * 1021] * 8191 + ["a" * (1021 + delta)]
        yield f"csv-{(8 << 20) + delta}", pa.table({"id": [1] * len(values), "s": values}), {
            "use_dictionary": True, "compression": "snappy"
        }, ["SELECT s FROM t"]
    for n in (15, 16, 17, 63, 64, 65, 129):
        yield f"groups-{n}", ids(n), {"row_group_size": 1}, [SUM, f"SELECT SUM(id) FROM t WHERE id = {n-1}"]
    for n in (511, 512, 513, 16383, 16384, 16385, 20480):
        yield f"pages-{n}", ids(n), {"data_page_size": 1, "write_batch_size": 1}, [SUM]
    if not selected or "pages-wide".startswith(tuple(selected)):
        yield "pages-wide", pa.table({**ids(512).to_pydict(),
            **{f"v{i}": range(512) for i in range(32)}}), {
            "data_page_size": 1, "write_batch_size": 1
        }, ["SELECT SUM(id+v31) FROM t"]
    plain = pa.table({"id": [1, 1, 2, 3, None], "s": ["b", "aa", "a", None, "a"]})
    for variant, options in {
        "v2": dict(data_page_version="2.0", use_dictionary=True, compression="zstd"),
        "delta": dict(column_encoding={"id": "DELTA_BINARY_PACKED", "s": "DELTA_LENGTH_BYTE_ARRAY"}),
        "delta-text": dict(column_encoding={"s": "DELTA_BYTE_ARRAY"}, compression="snappy"),
        "gzip": dict(compression="gzip"),
        "brotli": dict(compression="brotli"),
        "lz4": dict(compression="lz4"),
    }.items():
        yield f"writer-{variant}", plain, options, [SUM, TEXT, "SELECT COUNT(*) FROM t WHERE id=1"]
    yield "writer-checked", None, {"checksum": True}, [SUM, "SELECT SUM(signal) FROM t"]
    yield "writer-checked-index", None, {"checksum": True}, [
        "SELECT SUM(id) FROM t WHERE signal=18", "SELECT COUNT(*) FROM t WHERE signal=19"
    ]
    for kind in (pa.int8(), pa.int16(), pa.uint16(), pa.uint32(), pa.uint64(), pa.timestamp("us"),
                 pa.time64("us"), pa.binary(16), pa.decimal128(30, 2)):
        name = str(kind).split("(")[0].split("[")[0]
        values = [b"a" * 16, None, b"b" * 16] if pa.types.is_fixed_size_binary(kind) else [1, None, 5]
        extra = pa.table({"id": [1, 2, 3], "extra": pa.array(values, type=kind)})
        yield f"type-{name}", extra, {}, [SUM, "SELECT COUNT(extra) FROM t"]
    for n in (54, 55, 56, 63, 64, 127, 255, 256, 1024):
        field = "a" * n
        yield f"name-{n}", pa.table({"id": [3, 5], field: [1, 2]}), {}, [
            SUM, f'SELECT SUM("{field}") FROM t'
        ]
    for field in ("MixedCase", "two words", 'a"b', "café"):
        quoted = field.replace('"', '""')
        yield f"name-{field}", pa.table({"id": [3, 5], field: [1, 2]}), {}, [
            SUM, f'SELECT SUM("{quoted}") FROM t'
        ]
    # Match a name on the far side of an oversized discovery packet,
    # including both a <=63-column catalog and a paged wide catalog.
    for width, n in ((60, 1999), (60, 5000), (70, 5000)):
        names = [str(i).zfill(4) + "z" * (n - 4) for i in range(width - 1)]
        many_names = pa.table({"id": [3, 5], **{key: [i, i + 2] for i, key in enumerate(names)}})
        yield f"name-many-{width}-{n}", many_names, {}, [
            SUM, f'SELECT SUM("{names[-1]}") FROM t WHERE id=5'
        ]
    for delta in (-1, 0, 1):
        # Active schema (4 KiB), one oversized name and SQL, both terminated.
        field = "y" * 59000
        packet = (120 << 10) + delta
        sql = f'SELECT SUM("{field}") FROM t'.ljust(packet - 4096 - len(field) - 2)
        yield f"name-packet-{packet}", pa.table({"id": [1, 2], field: [11, 22]}), {}, [sql]
    for n in (55, 56, 57, 256):
        yield f"text-{n}", pa.table({"id": [1, 2], "s": ["a" * n] * 2}), {}, [PREFIX, TEXT]
    for encoded in (False, True):
        names = labels()
        rows = [*names, *reversed(names)] * 3
        wide = pa.table({"id": list(range(len(rows))), "s": rows, "v": rows[1:] + rows[:1]})
        yield "text-ordered-" + ("dict" if encoded else "plain"), wide, {
            "use_dictionary": encoded, "row_group_size": len(names)
        }, [TEXT, "SELECT s,v,COUNT(*) FROM t GROUP BY 1,2 ORDER BY 1,2",
            "SELECT s,COUNT(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 4",
            "SELECT s FROM t ORDER BY 1 LIMIT 9"]
    for n in (62, 63, 64, 100, 257, 2048, 4096, 8192):
        if selected and not f"fields-{n}".startswith(tuple(selected)):
            continue
        t = pa.table({"id": [1], **{f"c{i}": [2] for i in range(1, n)}})
        yield f"fields-{n}", t, {}, [SUM, f"SELECT SUM(c{n-1}) FROM t"]
    for name, value in [("double", 1.25), ("bool", True)]:
        yield name, pa.table({"id": [1], "extra": [value]}), {}, [SUM, "SELECT COUNT(extra) FROM t"]
    for n in (7, 8, 9, 15, 16, 17):
        for encoded in (False, True):
            values = [None if i % 4 == 0 else bool(i % 2) for i in range(n)]
            table = pa.table({
                "id": list(range(n)), "v": values,
                "f": pa.array([None if i % 3 == 0 else 1.25 for i in range(n)], type=pa.float32()),
                "d": pa.array([None if i % 2 else -1.0 for i in range(n)]),
                "b": pa.array([None if i % 3 == 0 else b"a\x00b" for i in range(n)], type=pa.binary()),
            })
            yield f"validity-{n}-{int(encoded)}", table, {
                "use_dictionary": encoded, "compression": "snappy" if encoded else "NONE",
            }, ["SELECT COUNT(v),COUNT(f),COUNT(d),COUNT(b) FROM t",
                "SELECT COUNT(*) FROM t WHERE v IS NULL OR (f IS NOT NULL AND b IS NULL)",
                "SELECT COUNT(*) FROM t WHERE v IS NULL",
                "SELECT COUNT(v) FROM t WHERE d IS NOT NULL"]
    for n in (55, 56, 57, 2000):
        x = "x" * n
        yield f"text-case-{n}", ids(4), {}, [
            f"SELECT CASE WHEN id < 2 THEN '{x}' ELSE 'other' END AS band,COUNT(*) FROM t GROUP BY band"
        ]
    for name, value, query in [
        ("double", 1.25, "SELECT SUM(extra) FROM t"),
        ("bool", True, "SELECT COUNT(*) FROM t WHERE extra = TRUE"),
    ]:
        yield "active-" + name, pa.table({"id": [1], "extra": [value]}), {}, [query]
    wide = pa.table({f"c{i}": [i, i + 1] for i in range(100)})
    yield "last-index", wide, {}, [
        'SELECT SUM("C62" + c63) FROM t WHERE c99 = 100',
        "SELECT SUM(c99) FROM t WHERE c0 = 0",
    ]
    for n in (65534, 65535, 65536):
        yield f"footer-{n}", ids(7), {"footer": n}, [SUM]
    for n in (97999999, 98000000, 98000001, 512000000):
        yield f"file-{n}", None, {"file": n}, [SUM, SUM + " WHERE starts_with(s, 'a')",
                                                SUM + " WHERE id = 999999"]
    for n in (8388607, 8388608, 8388609):
        yield f"encoded-{n}", None, {"encoded": n}, [SUM, SUM + " WHERE starts_with(s, 'a')"]
    if not selected or any("cell-".startswith(s) or s.startswith("cell-") for s in selected):
        import base64
        import random
        raw = random.Random(771).randbytes((8 << 20) + 1)
        for kind, v in (("text", base64.b64encode(raw[:6 << 20]).decode() + "z"),
                        ("binary", raw), ("repeated", "a" * ((8 << 20) + 1))):
            yield f"cell-{kind}", pa.table({"id": [1], "s": [v]}), {}, [SUM, "SELECT COUNT(s) FROM t"]
        for n in ((12 << 20) - 1, 12 << 20, (12 << 20) + 1):
            yield f"cell-range-{n}", None, {"single": n}, [
                SUM, "SELECT SUM(id), COUNT(s) FROM t"]
        # Distinguish a validity-only binary field from a value the plan
        # must actually inspect. Keep both halves poorly compressible.
        text = "a" + base64.b64encode(random.Random(6702).randbytes(10 << 20)).decode()
        yield "cell-wide-text", pa.table({"id": [7], "s": [text]}), {}, [
            SUM, "SELECT COUNT(s) FROM t", PREFIX]
        yield "cell-wide-join", pa.table({"id": [7], "s": [text]}), {
            "other": pa.table({"fk": [7, 7, 8], "price": [2, 3, 11]}), "use_dictionary": True,
        }, ["SELECT SUM(price) FROM t JOIN d ON id=fk WHERE starts_with(s, 'a')"]
        cut = len(text) // 2
        yield "cell-wide-pair", pa.table({"id": [7], "s": [text[:cut]], "tail": [text[cut:]]}), {}, [
            PREFIX, PREFIX + " AND starts_with(tail, 'x')"]
        del text, v, raw
    # One row, two ordinary uncompressed byte arrays. The decoder needs
    # 18 bytes after the input end rounded up to a multiple of sixteen.
    for delta in (-1, 0, 1):
        length = (73 << 20) - 32 + delta
        yield f"window-{length}", None, {"arena": length}, [
            PREFIX, PREFIX + " AND starts_with(tail, 'b')"]
    for delta in (-1, 0, 1):
        length = (12 << 20) + delta
        yield f"postings-wide-{length}", None, {"posting": length}, [
            SUM + " WHERE s='missing'", SUM + " WHERE starts_with(s, 'y')"]
    for name, array in (("list", [[1, 2], [], None]), ("struct", [{"v": 1}, {"v": None}, None])):
        yield f"nested-{name}", pa.table({"id": [1, 2, 3], "extra": array}), {}, [
            SUM, "SELECT COUNT(extra) FROM t", SUM + " WHERE extra IS NULL", SUM + " WHERE extra IS NOT NULL"]
    # Distinguish an unsupported operation from a valid presence check.
    yield "nested-child", pa.table({"id": [1, 2, 3], "extra": [{"v": 3}, {"v": None}, None]}), {}, [
        "SELECT SUM(extra.v) FROM t"]
    yield "nested-element", pa.table({"id": [1, 2, 3], "extra": [[3, 4], [], None]}), {}, [
        "SELECT SUM(extra[1]) FROM t"]
    yield "shape-left", ids(5), {"other": pa.table({"fk": pa.array([0, 0, 3, None], pa.int32())})}, [
        "SELECT SUM(id),COUNT(fk) FROM t JOIN d ON id=fk",
        "SELECT SUM(id),COUNT(fk) FROM t LEFT JOIN d ON id=fk"]
    yield "nested-middle", pa.table({
        "id": [1, 2, 3], "extra": [{"a": [1,2], "b": 7}, {"a": [], "b": None}, None],
        "tail": [77, 55, 66],
    }), {"row_group_size": 2, "use_dictionary": True}, [
        "SELECT SUM(tail) FROM t WHERE id >= 2", "SELECT SUM(tail) FROM t WHERE id=2",
        "SELECT SUM(id),COUNT(extra),SUM(tail) FROM t", "SELECT COUNT(extra) FROM t WHERE id=2"]
    yield "nested-first", pa.table({
        "extra": [{"a": [1, 2], "b": 7}, None], "id": [1, 2], "tail": [5, 6],
    }), {}, ["SELECT SUM(tail) FROM t WHERE id=2", "SELECT COUNT(extra), SUM(tail) FROM t"]
    if not selected or "nested-rotating".startswith(tuple(selected)):
        outer = [None, [], [None], [1, 2], [], [None, None], [1]]
        n = 65537
        yield "nested-rotating", pa.table({
            "id": pa.array(range(n), pa.int32()), "extra": (outer * (1 + n // len(outer)))[:n],
            "another": ([{"a": 1}, None, {"a": None}] * (1 + n // 3))[:n],
        }), {"row_group_size": 8193, "use_dictionary": True}, [
            "SELECT COUNT(extra),COUNT(another) FROM t",
            SUM + " WHERE extra IS NULL AND another IS NOT NULL",
            SUM + " WHERE extra IS NOT NULL OR another IS NULL",
        ]
    for n in (1048575, 1048576, 1048577):
        yield f"rows-{n}", None, {"rows": n}, [SUM, SUM + " WHERE id = 1"]
    for n in (7, 8):
        yield f"vectors-{n}", None, {"vectors": n}, [
            "SELECT SUM(" + "+".join(["id", *(f"c{i}" for i in range(1, n))]) + ") FROM t"
        ]
    if not selected or "vectors-labels".startswith(tuple(selected)):
        # More than 4 GiB of logical strings in a tiny dictionary.
        # Keep the original indices on both sides of the writer check.
        rows = (1 << 20) + 1
        labels_d = pa.DictionaryArray.from_arrays(pa.repeat(pa.scalar(0, pa.int32()), rows),
                                                 pa.array(["a" * 4096]))
        yield "vectors-labels", pa.table({"id": pa.repeat(1, rows), "s": labels_d}), {
            "row_group_size": rows, "use_dictionary": True, "compression": "snappy",
        }, [SUM, "SELECT COUNT(s) FROM t"]
    for n in (15, 16, 17, 63, 64, 65, 1000):
        items = ", ".join(str(i) for i in range(n))
        yield f"in-{n}", ids(20), {}, [SUM + f" WHERE id IN ({items})"]
    for n in (16, 17, 64, 65, 500):
        items = ", ".join(str(i) for i in range(n-1))
        yield f"in-null-{n}", ids(90), {}, [
            f"SELECT COUNT(*) FROM t WHERE id NOT IN ({items}, NULL)",
            f"SELECT COUNT(*) FROM t WHERE id IN ({items}, NULL)",
        ]
    for n in (15, 16, 17, 32, 65, 512):
        yield f"filters-{n}", ids(40), {}, [SUM + " WHERE " + " AND ".join(f"id <> {i}" for i in range(n))]
    options = ",".join(str(i) for i in range(100, 170))
    condition = " OR ".join([f"id = {i}" for i in range(21)] + [f"id IN ({options})"])
    more = " AND ".join(f"id <> {i}" for i in range(11, 38))
    yield "filters-both", ids(300), {"row_group_size": 25}, [
        SUM + f" WHERE ({condition}) AND ({more})",
        SUM + f" WHERE NOT ({condition}) AND ({more})",
        f"SELECT SUM(CASE WHEN {condition} THEN id ELSE 0 END) FROM t WHERE {more}",
        SUM + f" WHERE id IN ({options}) AND id=169",
        SUM + f" WHERE id=169 AND id IN ({options})",
    ]
    for n in (3, 4, 5, 7, 8):
        t = pa.table({"id": [1, 1], **{f"c{i}": [2, 2] for i in range(1, n)}})
        keys = ", ".join(t.column_names)
        yield f"keys-{n}", t, {}, [f"SELECT {keys}, COUNT(*) FROM t GROUP BY {keys}"]
    for n in (7, 8, 9, 11, 12, 13, 31, 32, 33, 255, 256, 257):
        values = ", ".join(f"SUM(id + {i})" for i in range(n))
        yield f"measures-{n}", ids(2), {}, [f"SELECT {values} FROM t"]
    for n in (7, 8, 9, 13, 255, 256, 257):
        columns = ", ".join(f"id + {i}" for i in range(n))
        yield f"project-{n}", ids(7), {}, [f"SELECT {columns} FROM t"]
    for n in (12, 13, 255):
        columns = ", ".join(f"id + {i} AS a{i}" for i in range(n))
        group = ", ".join(f"a{i}" for i in range(n))
        yield f"keys-ordered-{n}", ids(1031), {}, [
            f"SELECT {columns}, COUNT(*) FROM t GROUP BY {group} ORDER BY 1 DESC LIMIT 2"
        ]
    values = ['"' * 56, "a" * 57, "b" * 23, None, "a" * 57]
    for n in (9, 13, 256):
        columns = ", ".join(["s"]*n)
        yield f"project-ordered-text-{n}", pa.table({"id": range(5), "s": values}), {
            "compression": "zstd", "use_dictionary": True,
        }, [f"SELECT {columns} FROM t ORDER BY 1 LIMIT 5"]
    for n in ((64 << 20) - 1, 64 << 20, (64 << 20) + 1, (128 << 20) + 1):
        yield f"lookup-{n}", pa.table({"id": [1, 1, 2, 4, None]}), {"lookup": n}, [
            "SELECT id,COUNT(label),COUNT(*),SUM(id) FROM t JOIN d ON id=fk GROUP BY 1 ORDER BY 1",
            "SELECT COUNT(label) FROM t JOIN d ON id=fk WHERE id=1",
        ]
    def test(label):
        return not selected or label.startswith(tuple(selected))

    for delta in (-1, 0, 1):
        name = f"arena-{(31 << 20) + delta}"
        if test(name):
            # Each distinct long key needs 16 bytes plus its exact length.
            size = 32768
            strings = [str(i).zfill(6) + "x" * 970 for i in range(size)]
            strings[-1] = strings[-1][:6] + "y" * (970 + delta)
            data = pa.table({"id": pa.repeat(1, size), "s": strings})
            del strings
            yield name, data, {"row_group_size": 8192, "compression": "snappy"}, [
                "SELECT s,COUNT(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 1",
                "SELECT s,COUNT(*) FROM t GROUP BY 1 ORDER BY 1 DESC LIMIT 1",
            ]
    for n in (32767, 32768, 32769):
        if test(f"dictionary-{n}"):
            labels_n = [f"key{i:05}" for i in range(n)]
            twice = pa.table({"id": pa.repeat(1, 2*n), "s": labels_n + labels_n[::-1]})
            yield f"dictionary-{n}", twice, {"row_group_size": n, "use_dictionary": True}, [
                TEXT, "SELECT s,COUNT(*) FROM t GROUP BY 1 ORDER BY 2 DESC,1 LIMIT 10"
            ]
    for n in (131071, 131072, 131073):
        if test(f"postings-{n}"):
            yield f"postings-{n}", ids(n), {}, [
                SUM + f" WHERE id = {n-1}", "SELECT COUNT(*) FROM t WHERE id = -1"
            ]
    if test("scratch-postings"):
        yield "scratch-postings", ids(131073), {"publisher": 1}, [
            SUM + " WHERE id = 131072", "SELECT COUNT(*) FROM t WHERE id = -1"
        ]
    for name, values in (("zero", []), ("allnull", [None]*100)):
        col = pa.array(values, pa.int64())
        yield f"empty-{name}", pa.table({"id": col}), {}, [
            "SELECT COUNT(id), COUNT(*), SUM(id), MIN(id), MAX(id) FROM t",
            "SELECT COUNT(*) FROM t WHERE id=1", ALL, "SELECT id FROM t",
        ]
    for n in (4095, 4096, 4097, 10000):
        yield f"top-ordered-{n}", ids(10007), {}, [
            ALL + f" LIMIT {n}", RANK[:-1] + str(n),
            f"SELECT id FROM t ORDER BY 1 DESC LIMIT {n}",
        ]
    # At 96 bytes per group the rank area fills after 21,845 rows.
    # At 64 bytes per projected row, its pointer array fills too.
    for n in (21845, 21846, 32767, 32768, 32769, 65537):
        if test(f"top-ordered-{n}"):
            yield f"top-ordered-{n}", ids(n + 27), {}, [
                f"SELECT id, COUNT(*) FROM t GROUP BY 1 ORDER BY 1 DESC LIMIT {n}",
                f"SELECT id FROM t ORDER BY 1 DESC LIMIT {n}",
            ]
    if test("top-ordered-all"):
        yield "top-ordered-all", ids(43703), {}, [
            "SELECT id, COUNT(*) FROM t GROUP BY 1 ORDER BY 1 DESC",
            "SELECT id FROM t ORDER BY 1 DESC",
            ALL + " LIMIT 1000000000",
        ]
        yield "top-ordered-small", ids(3), {}, ["SELECT id FROM t ORDER BY 1 DESC LIMIT 1000000000"]
    for n in (16383, 16384, 16385, 65535, 65536, 65537):
        yield f"sql-{n}", ids(1), {}, [SUM.ljust(n)]
    for n in (5038, 5039, 5040, 8000, 16384, 49153):
        yield f"scalar-{n}", pa.table({"id": [7], "s": ["x"*n]}), {}, [
            SUM + " WHERE s = '" + "x"*n + "'"
        ]
    for n in (2047, 2048, 2049):
        # Balanced to isolate compiled instruction space from parser depth.
        blocks = ["id"] * n
        while len(blocks) > 1:
            blocks = ["(" + "+".join(blocks[i:i+2]) + ")" for i in range(0, len(blocks), 2)]
        yield f"scalar-ops-{n}", ids(4), {}, ["SELECT SUM(" + blocks[0] + ") FROM t"]
    parens = (64, 190, 191, 192, 193, 195, 196, 197, 198, 199, 253, 254, 255, 256, 257, 996, 997, 998, 999,
              1000, 1001, 1023, 1024, 1025)
    for n in (15, 16, 17, 31, *parens):
        yield f"depth-boolean-{n}", ids(4), {}, [
            SUM + " WHERE " + "(" * n + "id=2" + ")" * n
        ]
    for n in (23, 24, 25, 31, *parens):
        yield f"depth-numeric-{n}", ids(4), {}, [
            "SELECT SUM(" + "(" * n + "id" + ")" * n + ") FROM t"
        ]
    for n in (31, 32, 33, 64, 127, 128, 129, 256, 512, 1024):
        source = pa.table({"id": [1, 2, 3, None, 9]})
        deep = "id = 2"
        for i in range(n):
            deep = ("id IS NULL OR (" if i%2 else "id <> 9 AND (") + deep + ")"
        yield f"depth-pending-{n}", source, {}, [
            f"SELECT COUNT(*) FROM t WHERE {deep}",
            f"SELECT COUNT(*) FROM t WHERE " + "NOT " * n + "id=2",
            f"SELECT SUM(CASE WHEN {deep} THEN 2 ELSE 1 END) FROM t",
            f"SELECT SUM(CASE WHEN {deep} THEN 2 ELSE 1 END) FROM t WHERE NOT ({deep})",
        ]
    for n in (8191, 8192, 8193):
        items = ",".join(str(i) for i in range(n))
        yield f"in-long-{n}", ids(5), {}, ["SELECT COUNT(*) FROM t WHERE id IN (" + items + ")"]
    # Flat conjunctions keep the optimized short-circuit path.
    for n in (4095, 4096, 4097):
        yield f"filters-long-{n}", ids(3), {}, [SUM + " WHERE " + " AND ".join(["id=1"]*n)]
    for n in (62, 63, 64, 65, 127, 128, 255, 256, 257, 511, 512, 513):
        names = [f"c{i}" for i in range(n)]
        yield f"use-{n}", pa.table({c:[i, i + 1] for i,c in enumerate(names)}), {}, [
            "SELECT SUM(" + "+".join(names) + ") FROM t",
            "SELECT COUNT(*) FROM t WHERE " + " AND ".join(f"{c}>=0" for c in names),
        ]
    # Cross the old split ordinal, bit 8 and the schema page boundary.
    # The unreferenced payload is deliberately large and between fields.
    for n in (62, 63, 64, 65, 255, 256, 257, 511, 512, 513):
        left = [f"x{i}" for i in range(n // 2 - 1)]
        right = [f"y{i}" for i in range(n - len(left) - 3)]
        extra = ["z" * 16384] * 4
        probe = pa.table({"id": [1, 1, 2, None], "cold_a": extra,
                          **{c: [i, -1, i, None] for i, c in enumerate(left)}})
        build = pa.table({"fk": [1, 2, 1, None], "cold_b": extra,
                          **{c: [i, i, i + 1, None] for i, c in enumerate(right)},
                          "label": ["test" * 20, "b", "test" * 20, None]})
        where = " AND ".join(f"{c}>=0" for c in left + right)
        yield f"wjoin-ordered-{n}", probe, {"other": build}, [
            f"SELECT label, COUNT(*), SUM({left[-1]}+{right[-1]}) FROM t "
            f"JOIN d ON id=fk WHERE {where} GROUP BY 1 ORDER BY 1"
        ]


def dimension(path, target):
    import pyarrow as pa
    import pyarrow.parquet as pq

    # The native build stores a 12-byte key+link, 1 validity byte,
    # 4 length bytes and the exact length. Null keys use no lookup room.
    rows = (target + 512) // 1024
    delta = target - 1024 * rows
    assert delta in (-1, 0, 1)
    keys = [1, 2, 1, 9] * (rows // 4)
    strings = pa.chunked_array([pa.repeat("a" * 1007, rows - 1),
                                pa.array(["b" * (1007 + delta), "ignored"])])
    data = pa.table({"fk": [*keys, None], "label": strings})
    pq.write_table(data, path, compression="snappy", use_dictionary=True, write_statistics=False)


def checked_frame(*, corrupt=False):
    """Swap just the second page payload. Its size and all footer offsets stay fixed."""
    import pyarrow as pa
    import pyarrow.parquet as pq
    from qa_layout import Header

    table = pa.table({"id": pa.array(range(128), pa.int32()),
                      "signal": pa.array((i % 19 for i in range(128)), pa.int32())})
    sink = pa.BufferOutputStream()
    pq.write_table(table, sink, compression="zstd", compression_level=2, use_dictionary=False,
                   store_schema=False, write_statistics=False)
    raw = sink.getvalue().to_pybytes()
    col = pq.ParquetFile(pa.BufferReader(raw)).metadata.row_group(0).column(1)
    begin = col.data_page_offset
    end = begin + col.total_compressed_size
    page = Header(raw, begin, end)
    size = page.fields()[2]
    plain = pa.Codec("zstd").decompress(raw[page.pos:end], size)
    # zstd --check -q -c < payload, for the 519-byte V1 page including levels.
    assert hashlib.sha256(plain).hexdigest() == "c20f4a553ed36cc17826ab3e5568679a283f97e50716c29bef0238fdcb7a35cd"
    frame = bytes.fromhex("28b52ffd0458ad010012450a12b0a9350cc3300c2e5b33b2b576efbda594299527"
                          "477edc7871e2c38507079e8e7e6e7eb7d7972dbf0200ad4f501061c00cafe04efe")
    assert len(frame) == end - page.pos
    checked = raw[:page.pos] + frame + raw[end:]
    assert pq.ParquetFile(pa.BufferReader(checked)).read().equals(table)
    if corrupt:
        checked = checked[:end - 1] + bytes([checked[end - 1] ^ 1]) + checked[end:]
    return checked


def physical(path, options, settings):
    """Produce exact byte boundaries, keeping one real group in memory."""
    import pyarrow as pa
    import pyarrow.parquet as pq

    if "checksum" in options:
        path.write_bytes(checked_frame())
        return
    if "posting" in options:
        # Put the physical BYTE_ARRAY chunk, including its page header,
        # exactly on either side of the publisher's original posting cap.
        target = options["posting"]
        n = target - 33
        for _ in range(3):
            pq.write_table(pa.table({"id": [7], "s": ["y" * n]}), path, **settings)
            group = pq.ParquetFile(path).metadata.row_group(0)
            actual = group.column(1).total_compressed_size
            if actual == target:
                return
            n += target - actual
        raise AssertionError("unexpected Parquet string overhead")
    if "arena" in options:
        from qa_layout import Header
        # Each field adds 16 column bytes, 24 page bytes, six bytes of
        # definition levels and a four-byte Parquet length.
        n = options["arena"] - 100
        table = pa.table({"id": [7], "s": ["a" * (n // 2)], "tail": ["b" * (n - n // 2)]})
        pq.write_table(table, path, **settings)
        group = pq.ParquetFile(path).metadata.row_group(0)
        framed = 0
        with path.open("rb") as src:
            for i in (1, 2):
                col = group.column(i)
                src.seek(col.data_page_offset)
                page = Header(src.read(256), 0, 256)
                size = page.fields()[3]
                assert size + page.pos == col.total_compressed_size
                framed += 40 + size
        assert framed == options["arena"]
        return
    if "single" in options:
        import random
        target = options["single"]
        random_bytes = random.Random(12345).randbytes(target)
        count = target - 100
        for _ in range(5):
            data = pa.table({"id": [5], "s": [random_bytes[:count]]})
            pq.write_table(data, path, **settings)
            group = pq.ParquetFile(path).metadata.row_group(0)
            actual = group.total_byte_size
            if actual == target:
                return
            count += target - actual
        raise AssertionError("unexpected one-row Parquet overhead")

    if "rows" in options or "vectors" in options:
        rows = options.get("rows", 1048576)
        if "vectors" in options:
            settings = dict(settings, use_dictionary=True)
        column = pa.repeat(pa.scalar(1, pa.int32()), rows)
        table = pa.table({"id": column, **{f"c{i}": column for i in range(1, options.get("vectors", 1))}})
        pq.write_table(table, path, row_group_size=rows, **settings)
        assert pq.ParquetFile(path).num_row_groups == 1
        assert path.stat().st_size < 8 << 20
        return

    def piece(size, i):
        # Keep the last indexed row unique even across segment boundaries.
        n = size // 64
        values = ["a" * n] * 63 + ["b" * (size - 63 * n)]
        return pa.table({"id": [i] * 63 + [999999 if i == groups else -i], "s": values})

    settings = dict(settings, data_page_size=10 << 20)
    target = options.get("encoded", options.get("file"))
    groups = 1 if "encoded" in options else (target + 6_999_999) // 7_000_000
    # All but the final group have a constant size. The footer contains
    # absolute offsets, so use its measured size when setting the last field.
    width = target // groups - 1300
    bump = 0
    for _ in range(4):
        with pq.ParquetWriter(path, piece(64, 1).schema, **settings) as writer:
            for k in range(1, groups + 1):
                writer.write_table(piece(width + (bump if k == groups else 0), k))
        if "encoded" in options:
            group = pq.ParquetFile(path).metadata.row_group(0)
            actual = sum(group.column(i).total_compressed_size for i in range(2))
        else:
            actual = path.stat().st_size
        if actual == target:
            return
        bump += target - actual
    raise ValueError("could not generate exact byte boundary")


def fingerprint(rows, ordered=False):
    # Preserve SQL NULL as JSON null, distinct from empty text and "None".
    rows = [tuple(None if v is None else str(v) for v in r) for r in rows]
    def checksum():
        return hashlib.sha256(json.dumps(rows, ensure_ascii=False).encode()).hexdigest()
    sequence = {"order_sha": checksum()} if ordered else {}
    rows.sort(key=lambda r: tuple((v is None, v) for v in r))
    return dict(rows=len(rows), sha=checksum(), **sequence)


def side_query(folder, job, stream):
    """Shared cases have non-null integer and simple ASCII text results."""
    path = job["path"]
    exe = folder / ("zeroduck-stream-wide" if stream else "zeroduck")
    if stream and job["dimension"]:
        # The file-list launcher has no second input. Do not run an
        # accidental self-join or change the statement for this reader.
        return dict(error="unsupported: no dimension input on the file-list reader")
    if stream:
        args = ["8192", str(job["disk"]), "/tmp"]
    else:
        args = ["--scratch-mib", str(job["disk"])]
        if job["dimension"]:
            args.extend(["--dimension", job["dimension"]])
        args.extend(["--", path])
    try:
        run = subprocess.run([exe, "--sql", job["sql"], *args], cwd=folder,
                             input=f"1\n{path}\n".encode() if stream else b"",
                             capture_output=True, timeout=120)
    except OSError as exc:
        return dict(error=str(exc.strerror))
    if run.returncode:
        if run.returncode != 2 or run.stdout:
            raise ValueError(f"unexpected side-reader failure for {path}, status {run.returncode}, "
                             f"{len(run.stdout)} output bytes")
        if stream and path.startswith(("bytekey-", "pair-")):
            return dict(error="unsupported: file-list grouping needs an integer key (status 2)")
        return dict(error="reader declined (status 2)")
    return fingerprint(csv.reader(io.StringIO(run.stdout.decode())), job["ordered"])


def zero_queries(root, folder):
    from qa_driver import Budget, run
    from qa_join import join
    from qa_native import FinalOutput
    from qa_oracle import parse
    from r2_pages import Local

    for job in json.loads((folder / "queries.json").read_bytes()):
        try:
            with FinalOutput() as stage:
                reader = join if job["lookup"] else run
                args = [job["lookup"]] if job["lookup"] else []
                _, receipt = reader(root, Local(folder / "lake"), job["pin"], *args, job["sql"],
                                    Budget(workers=1, memory_mib=512, groups=job["groups"],
                                           scratch_mib=job["disk"]), result=stage)
                # The independent test consumer captures the delivered bytes.
                stream = io.BytesIO()
                stage.write_to(stream)
                data = stream.getvalue()
                assert len(data) == receipt["output_bytes"]
                assert hashlib.sha256(data).hexdigest() == receipt["answer"]
        except (ValueError, TimeoutError) as exc:
            result = dict(error=str(exc), stage="read")
        else:
            result = fingerprint(parse(data, job["types"]), job["ordered"])
            result.update({k: receipt[k] for k in (
                "tasks", "groups", "partial_bytes", "partial_frames", "peak_frame",
                "worker_spill", "merge_spill", "data_bytes", "data_gets", "output_bytes", "output_spill",
                "worker_label_spill", "merge_label_spill", "index_fallback", "rank_spill", "group_slots",
                "index_bytes", "index_gets", "read_layout", "lookup_capacity", "lookup_passes",
                "lookup_retries", "build", "probe", "forced_groups", "hit_groups", "key_count",
            ) if k in receipt})
            for side in ("build", "probe"):
                if side in result:
                    result[side].pop("feed_ns", None)
        if job["path"]:
            result["other_readers"] = {
                reader: side_query(folder, job, reader == "file_list") for reader in ("cli", "file_list")
            }
        print(json.dumps(result), flush=True)


def check_case(source, file_sha, sql, db, ice, folder, ordered, second):
    import duckdb

    db.read_parquet(str(source)).create_view("t", replace=True)
    ice_sql = sql.replace("FROM t", f'FROM "{source}"')
    if second:
        db.read_parquet(str(second)).create_view("d", replace=True)
        ice_sql = ice_sql.replace("JOIN d", f'JOIN "{second}"')
    def query():
        cursor = db.execute(sql)
        return [str(col[1]) for col in cursor.description], cursor.fetchall()

    retry = {}
    try:
        types, rows = query()
    except duckdb.Error as exc:
        if "expression depth" not in str(exc).lower():
            raise
        # Never count the oracle run as a default success. Restore the
        # connection even on failure before considering another statement.
        default = db.execute("SELECT current_setting('max_expression_depth')").fetchone()[0]
        try:
            db.execute("SET max_expression_depth=16384")
            types, rows = query()
        finally:
            db.execute(f"SET max_expression_depth={int(default)}")
        retry = dict(duckdb=dict(error=str(exc).splitlines()[0][:200]),
                     retry="DuckDB with max_expression_depth=16384")
    # Iceblood prints NULL in CSV. No fixture may use that exact label.
    assert all("NULL" not in row for row in rows)
    oracle = fingerprint(rows, ordered)
    command = [ice, "--no-init", "--verify-files", "--workers", "1", "--memory", "512",
               "--temp", folder, "--mode", "csv", ice_sql]
    run = subprocess.run(command, capture_output=True, timeout=45)
    if run.returncode:
        if run.returncode < 0 or run.stdout:
            raise RuntimeError(f"Iceblood failed with status {run.returncode} and {len(run.stdout)} output bytes")
        other = dict(error=run.stderr.decode(errors="replace").replace(str(folder), "<fixture>").strip().splitlines()[0][:200]
                     if run.stderr.strip() else f"exit {run.returncode}")
    else:
        reader = csv.reader(io.StringIO(run.stdout.decode()))
        next(reader)  # header
        other = fingerprint(([None if v == "NULL" else v for v in r] for r in reader), ordered)
    return dict(sql=sql, types=types, file_sha=file_sha, bytes=source.stat().st_size,
                duckdb=oracle, iceblood=other) | (dict(retry, oracle=oracle) if retry else {})


def study(out, ice, selected):
    if not __debug__:
        raise RuntimeError("capacity checks require assertions")
    import duckdb
    import pyarrow as pa
    import pyarrow.parquet as pq
    from qa_codes import GUEST, producer
    from qa_native import verify
    from qa_capacity_report import source_digest
    from qa_publish import publish
    from r2_pages import Local
    from space import require_space

    base = Path(".build/vm-input").resolve()
    require_space(base, base, 5 << 30)
    root = base / "analytics"
    inputs_stamp = source_digest()
    checks, queries, ready = [], [], []
    with (tempfile.TemporaryDirectory(dir=base, prefix="capacity-") as tmp,
          duckdb.connect(config={"threads": 1, "memory_limit": "512MiB"}) as db,
          producer(root) as codes):
        folder = Path(tmp)
        db.execute("SET temp_directory=?", [str(folder / "duck-temp")])
        others = {}
        for path in (base.parent.parent / "bin/zeroduck", base.parent / "zeroduck-stream-wide"):
            shutil.copy(path, folder)
            others[path.name] = hashlib.sha256(path.read_bytes()).hexdigest()
        lake = Local(folder / "lake")
        for label, table, options, sqls in inputs(selected):
            if selected and not label.startswith(tuple(selected)):
                continue
            src = folder / (label.replace('"', "_quote_") + ".parquet")
            publisher_mib = options.pop("publisher", 512)
            disk = options.pop("disk", 160)
            db.execute(f"SET max_temp_directory_size='{disk}MiB'")
            second = lookup = None
            if "lookup" in options:
                second = folder / (label + "-dimension.parquet")
                dimension(second, options.pop("lookup"))
            if "other" in options:
                second = folder / (label + "-dimension.parquet")
                codec = "snappy" if label.startswith("dimension-") else "zstd"
                pq.write_table(options.pop("other"), second, compression=codec, use_dictionary=True,
                               store_schema=False, write_statistics=False)
            settings = dict(use_dictionary=False, compression="NONE", data_page_version="1.0",
                            store_schema=False, write_statistics=False)
            if table is None:
                physical(src, options, settings)
            elif "footer" in options:
                n = options["footer"]
                with pq.ParquetWriter(src, table.schema, **settings) as writer:
                    writer.add_key_value_metadata({"x": "x" * (n - 142)})
                    writer.write_table(table)
                assert pq.ParquetFile(src).metadata.serialized_size + 8 == n
            else:
                pq.write_table(table, src, **(settings | options))
            with src.open("rb") as handle:
                file_sha = hashlib.file_digest(handle, "sha256").hexdigest()
            try:
                ordinal = {"last-index": 100, "nested-first": 2, "writer-checked-index": 2}.get(label, 1)
                if label.startswith("postings-wide-"):
                    ordinal = 2
                pin, _ = publish(lake, [src], "t", ordinal,
                                 codes, folder=folder, scratch_mib=publisher_mib)
                if second:
                    lookup, _ = publish(lake, [second], "d", 1, codes, folder=folder)
            except ValueError as exc:
                failed = dict(error=str(exc), stage="publish")
            else:
                failed = None
            for sql in sqls:
                ordered = " ORDER BY " in sql.upper()
                row = dict(name=label, ordered=ordered, scratch_mib=disk,
                           **check_case(src, file_sha, sql, db, ice, folder, ordered, second))
                if second:
                    row.update(lookup_sha=hashlib.sha256(second.read_bytes()).hexdigest(),
                               lookup_bytes=second.stat().st_size)
                checks.append(row)
                if failed:
                    row["zeroduck"] = failed
                else:
                    groups = (2 if label.startswith(("runs-", "spill-wide-")) else
                              int(label.split("-")[-1]) if label.startswith("passes-") else
                              1024 if label.startswith("spill-") else 4096)
                    side = label.split("-")[0] in SIDE
                    queries.append(dict(pin=pin, sql=sql, ordered=ordered, groups=groups,
                                        path=src.name if side else None,
                                        dimension=second.name if side and second else "",
                                        types=row["types"], lookup=lookup, disk=disk))
                    ready.append(row)
        (folder / "queries.json").write_text(json.dumps(queries))
        if platform.system() == "Linux":
            cmd = [sys.executable, "-B", "-S", __file__, "--guest", root, folder]
        else:
            cmd = ["container", "exec", "zerolang-parquet", "env",
                   "PYTHONPATH=/scripts/remote_stream:/scripts/movielens",
                   "taskset", "-c", "0", GUEST, "-B", "-S", "/scripts/analytics/qa_boundaries.py",
                   "--guest", "/inputs/analytics", "/inputs/" + folder.name]
        results = subprocess.check_output(cmd, timeout=240)
        for row, answer in zip(ready, results.splitlines(), strict=True):
            row["zeroduck"] = json.loads(answer)
            if "other_readers" in row["zeroduck"]:
                row.update(row["zeroduck"].pop("other_readers"))
    for row in checks:
        sql = row["sql"]
        row["sql_sha"] = hashlib.sha256(sql.encode()).hexdigest()
        row["sql_bytes"] = len(sql.encode())
        # Deterministic recipes above and full hashes identify large
        # generated statements, including cases differing by one space.
        if row["sql_bytes"] > 2048:
            row["sql"] = sql[:160] + "…"
        del row["types"]
    if source_digest() != inputs_stamp:
        raise RuntimeError("capacity reader or fixtures changed during the comparison")
    report = dict(duckdb=duckdb.__version__, pyarrow=pa.__version__,
                  iceblood=subprocess.check_output([ice, "--version"], text=True).strip(),
                  iceblood_sha=hashlib.sha256(ice.read_bytes()).hexdigest(), image=verify(root),
                  host=platform.system(), other_images=others, source=inputs_stamp,
                  policy=dict(workers=1, zeroduck_mib=512, duckdb_mib=512, iceblood_mb=512,
                              iceblood_scratch="no CLI quota", timing=False), cases=checks)
    out.write_text(json.dumps(report, indent=2) + "\n")
    wrong = False
    for row in checks:
        def status(key):
            result = row[key]
            if "error" in result:
                return result["error"]
            oracle = row.get("oracle", row["duckdb"])
            return "ok" if all(result[k] == v for k, v in oracle.items()) else "WRONG"
        answers = [status(k) for k in ("zeroduck", "duckdb", "iceblood", "cli", "file_list") if k in row]
        print(row["name"], " | ".join(answers))
        wrong |= "WRONG" in answers
    if not checks or wrong:
        raise ValueError("empty study or non-equivalent result, inspect " + str(out))


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--guest", nargs=2, type=Path)
    cli.add_argument("--iceblood", type=Path, default=os.environ.get("ICEBLOOD"))
    cli.add_argument("--out", type=Path)
    cli.add_argument("--only", nargs="+")
    args = cli.parse_args()
    if args.guest:
        zero_queries(*args.guest)
    elif args.iceblood and args.out:
        study(args.out, args.iceblood.resolve(), args.only)
    else:
        cli.error("expected --out and --iceblood or ICEBLOOD")
