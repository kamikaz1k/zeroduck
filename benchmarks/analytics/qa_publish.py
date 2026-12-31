"""Build a bounded analytical inventory from trusted, immutable Parquet.

Runs outside the reader. Independent PyArrow verification is mandatory.
Only posting metadata is staged in SQLite for external ordering.
"""

from __future__ import annotations

import base64
import sqlite3
import struct
import tempfile
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from qa_index import FORMAT, LENGTH
from qa_layout import describe
from qa_wire import frame, schema
from r2_pages import (
    DATA_CAP,
    RAW,
    build_tree,
    check,
    check_node,
    digest,
    encode,
    file_leaves,
    integer,
    posting_leaves,
    signed_mask,
    store_page,
)


def code(value):
    """Independent publisher witness for the binder's int32 address space."""
    if isinstance(value, date):
        value = (value - date(1970, 1, 1)).days
    if isinstance(value, Decimal):
        sign, digits, _ = value.as_tuple()
        value = int("".join(map(str, digits))) * (-1 if sign else 1)
    if isinstance(value, str):
        h = 0
        for c in value.encode():
            h = (31 * h + c) & 0xFFFFFFFF
        value = h
    return ((value + (1 << 31)) % (1 << 32)) - (1 << 31)


def publish(
    sink,
    sources,
    table,
    field,
    codes,
    *,
    force=(),
    folder=None,
    max_keys=131072,
    page_cap=8192,
    fan=128,
    scratch_mib=512,
):
    """Return a ticket only after the last validated leaf and root are stored."""
    integer(field, 1, 63)
    integer(max_keys, 1, 1 << 20)
    integer(scratch_mib, 1, 4096)
    check(codes is not None, "expected native posting producer")
    force = set(force)
    files = groups = rows = size = postings = mandatory = 0
    fields = None
    fingerprint = sha256()
    with tempfile.TemporaryDirectory(dir=folder) as work:
        db = sqlite3.connect(Path(work) / "posts")
        try:
            db.execute("pragma page_size=4096")
            db.execute(f"pragma max_page_count={scratch_mib * 256}")
            db.execute("pragma cache_size=-4096")
            db.execute("pragma journal_mode=off")
            db.execute(
                "create table posts(k integer,i integer,m integer,primary key(k,i)) without rowid"
            )
            db.execute("create table scan(i integer primary key,m integer)")

            def inventory():
                nonlocal files, groups, rows, size, fields, postings, mandatory
                for i, source in enumerate(sources):
                    if isinstance(source, bytes):
                        raw = source
                    else:
                        path = Path(source)
                        check(0 < path.stat().st_size <= DATA_CAP, "file byte cap")
                        raw = path.read_bytes()
                    check(0 < len(raw) <= DATA_CAP, "file byte cap")
                    cols, tail, parts = describe(raw, table, field)
                    if fields is None:
                        fields = cols
                    check(fields == cols, "mixed physical schemas")
                    header = schema(table, fields, field)
                    column = fields[field - 1][0]
                    statement = f'SELECT "{column}" FROM "{table}"'
                    pf = pq.ParquetFile(pa.BufferReader(raw))
                    hits = {}
                    forced = 0
                    for j, (n, chunks) in enumerate(parts):
                        rows += n
                        groups += 1
                        if (i, j) in force:
                            force.remove((i, j))
                            forced |= 1 << j
                            continue
                        p = chunks[field - 1]
                        source = frame(n, [(field, p, raw[p[0] : p[1]])])
                        observed = codes(header, statement, source)
                        check(
                            len(observed) <= n * 4 and not len(observed) % 4,
                            "invalid key stream",
                        )
                        arrow = pf.read_row_group(
                            j, columns=[column], use_threads=False
                        ).column(0)
                        unique = pc.unique(arrow)
                        check(
                            len(observed) // 4 == n - arrow.null_count,
                            "incorrect index occupancy",
                        )
                        # The full witness compares distinct routing codes. Very
                        # wide groups bypass pruning instead of trusting a prefix.
                        if len(unique) - unique.null_count > max_keys:
                            forced |= 1 << j
                            continue
                        expected = {code(v.as_py()) for v in unique if v.is_valid}
                        actual = {k for (k,) in struct.iter_unpack("<i", observed)}
                        check(expected == actual, "native posting witness mismatch")
                        if not actual:
                            # No posting can represent the all-NULL case.
                            # Keep a completely empty key space readable.
                            forced |= 1 << j
                            continue
                        if (
                            len(hits) + len(actual) > max_keys
                            and len(hits.keys() | actual) > max_keys
                        ):
                            forced |= 1 << j
                            continue
                        for k in actual:
                            hits[k] = hits.get(k, 0) | (1 << j)
                    if forced:
                        db.execute("insert into scan values(?,?)", (i, signed_mask(forced)))
                        mandatory += forced.bit_count()
                    db.executemany(
                        "insert into posts values(?,?,?)",
                        ((k, i, signed_mask(m)) for k, m in hits.items()),
                    )
                    postings += len(hits)
                    obj = sink.put(raw, "data")
                    check(obj.sha == digest(raw) and obj.size == len(raw), "wrong data receipt")
                    fingerprint.update(bytes.fromhex(obj.sha))
                    body = encode([obj.ref(), base64.b64encode(tail).decode(), parts])
                    check(len(body) + 4 <= RAW, "analytical file descriptor exceeds 256 KiB")
                    size += len(raw)
                    files += 1
                    yield LENGTH.pack(len(body)) + body

            inventory_root = build_tree(sink, "file", file_leaves(inventory()), fan=fan)
            check(not force and files > 0, "unknown mandatory group or empty inventory")
            db.commit()
            mask = (1 << 64) - 1
            visible = (
                (k, i, m & mask) for k, i, m in db.execute("select * from posts order by k,i")
            )
            required = (
                (0, i, m & mask) for i, m in db.execute("select * from scan order by i")
            )
            hits = build_tree(sink, "post", posting_leaves(visible, page_cap), fan=fan)
            scan = build_tree(sink, "post", posting_leaves(required, page_cap), fan=fan)
        finally:
            db.close()
    check_node(inventory_root, "file")
    check(inventory_root[:3] == [0, files - 1, files], "incomplete inventory")
    source = fingerprint.hexdigest()
    identity = {
        "field": field,
        "manifest": source,
        "schema": digest(schema(table, fields, field)),
    }
    meta = {
        "files": files,
        "groups": groups,
        "rows": rows,
        "size": size,
        "source": source,
        "identity": identity,
        "schema": [table, fields],
        "postings": postings,
        "mandatory": mandatory,
    }
    root = {
        "format": FORMAT,
        "meta": meta,
        "inventory": inventory_root,
        "hits": hits,
        "scan": scan,
        "templates": None,
    }
    return {
        "format": FORMAT,
        "identity": identity,
        "root": store_page(sink, encode(root)),
    }, meta


def main():
    import argparse

    from qa_codes import producer
    from r2_pages import Local, write_ticket

    p = argparse.ArgumentParser(
        description="Publish immutable local ZQA1 objects and a fresh pin"
    )
    p.add_argument("--table", required=True)
    p.add_argument("--index", required=True, help="name of the column to index")
    p.add_argument("--native-dir", type=Path, default=Path(".build/vm-input/analytics"))
    p.add_argument("--pin", type=Path, required=True)
    p.add_argument("--objects", type=Path, required=True)
    p.add_argument("--scratch-dir", type=Path)
    p.add_argument("--scratch-mib", type=int, default=512)
    p.add_argument("files", nargs="+", type=Path)
    args = p.parse_args()
    check(not args.pin.exists(), "choose a fresh pin file")
    check(len({path.resolve() for path in args.files}) == len(args.files), "duplicate file")
    fields = pq.ParquetFile(args.files[0]).schema_arrow.names
    check(fields.count(args.index) == 1, "unknown or ambiguous index column")
    with producer(args.native_dir) as codes:
        pin, meta = publish(
            Local(args.objects),
            args.files,
            args.table,
            fields.index(args.index) + 1,
            codes,
            folder=args.scratch_dir,
            scratch_mib=args.scratch_mib,
        )
    write_ticket(args.pin, pin)
    print(
        f"Published {meta['rows']:,} rows in {meta['groups']:,} groups, "
        f"{meta['mandatory']:,} always scanned"
    )


if __name__ == "__main__":
    main()
