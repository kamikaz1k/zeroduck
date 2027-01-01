"""Build a bounded analytical inventory from trusted, immutable Parquet.

Runs outside the reader. Independent PyArrow verification is mandatory.
Only posting metadata is staged in SQLite for external ordering.
"""

from __future__ import annotations

import base64
import sqlite3
import struct
import tempfile
from collections import Counter
from datetime import date
from decimal import Decimal
from hashlib import sha256
from pathlib import Path

import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq
from qa_index import FIELD_PAGE, FORMAT, LENGTH
from qa_layout import chunk, layout, physical_columns
from qa_wire import frame, identity as schema_identity, posting_parts, schema, single_size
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

POSTING_WINDOW = 131072


def posting_batches(column, observed, policy):
    """Compare native codes with independently decoded rows in physical order.

    The native producer skips NULLs. Each verified window contributes a
    set of routing codes. A repeated key can be merged with earlier windows.
    A caller-specified distinct limit still applies to the complete group.
    """
    check(len(observed) == (len(column) - column.null_count) * 4, "incorrect index occupancy")
    step = POSTING_WINDOW if policy is None else len(column)
    offset = 0
    for start in range(0, len(column), step):
        rows = column.slice(start, step)
        unique = pc.unique(rows)
        if policy is not None and len(unique) - unique.null_count > policy:
            yield None
            return
        end = offset + (len(rows) - rows.null_count) * 4
        expected = {code(v.as_py()) for v in unique if v.is_valid}
        actual = {k for (k,) in struct.iter_unpack("<i", memoryview(observed)[offset:end])}
        check(expected == actual, "native posting witness mismatch")
        yield actual
        offset = end
    check(offset == len(observed), "unverified posting suffix")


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


def slices(tail, physical, count, groups, fields):
    """One physical object may have many independent 64-bit posting masks.

    Bound the inventory record as well as the group count. Reconstruct page
    lists for unusually wide groups on demand. Slices never duplicate data.
    """
    first = 0
    batch = []
    # Full footers serve the historical lab control on its original files.
    # The native worker needs only the exact byte extent before the footer.
    footer = base64.b64encode(tail).decode() if count <= 64 and len(tail) <= 65535 else None
    amount = 0
    for rows, chunks in groups:
        if not rows or chunks is None:
            if batch:
                yield first, [len(tail), physical, first, count], batch
                first += len(batch)
                batch, amount = [], 0
            if rows:
                yield first, None, rows
            first += 1
            continue
        group = [rows, chunks]
        # An auxiliary validity chunk carries one additional Blob reference.
        # Leave room before batching opaque source descriptors into masks.
        wide = rows == 1 and chunks[-1][1] - chunks[0][0] > 12 << 20
        extra = 224 * sum(kind.startswith("valid:nested:") or (wide and kind == "binary")
                          for _, kind in fields)
        width = len(encode(group)) + 1 + extra
        if width > RAW // 2 and rows != 1:
            for chunk in chunks:
                chunk[-1] = None
            width = len(encode(group)) + 1 + extra
        if batch and (
            len(batch) == 64 or amount + width > RAW // 2
            or chunks[-1][1] - batch[0][1][0][0] > DATA_CAP
        ):
            yield first, [len(tail), physical, first, count], batch
            first += len(batch)
            batch, amount = [], 0
        batch.append(group)
        amount += width
    check(first + len(batch) == count, "missing row group")
    if batch:
        yield first, footer if footer and not first else [len(tail), physical, first, count], batch


def compact_values(values):
    """Retain only the dictionary entries referenced by this slice.

    Number by first occurrence so the independent readback can use a
    different physical dictionary order. Never expand repeated strings.
    """
    if not pa.types.is_dictionary(values.type):
        return values
    ids = pc.drop_null(pc.unique(values.indices))
    indices = pc.index_in(values.indices, value_set=ids)
    return pa.DictionaryArray.from_arrays(indices, pc.take(values.dictionary, ids))


def verified_piece(source, piece, dictionary):
    audit = pq.ParquetFile(pa.BufferReader(piece), read_dictionary=dictionary)
    readback = audit.read(use_threads=False)
    check(readback.num_rows == source.num_rows and readback.num_columns == source.num_columns,
          "row group dimensions changed")
    for values, chunked in zip(source.columns, readback.columns, strict=True):
        original = compact_values(values)
        decoded = compact_values(chunked.combine_chunks())
        if pa.types.is_floating(original.type):
            # Compare bitwise, including negative zero and NaN payloads.
            integer_type = pa.int32() if original.type.bit_width == 32 else pa.int64()
            original, decoded = original.view(integer_type), decoded.view(integer_type)
        check(original.equals(decoded), "row group rewrite mismatch")


def reblock(raw, pf, group, table, field, fields):
    """Rewrite only a group that cannot fit a native frame. Publisher only.

    Decode and compare *all* fields, including unindexed and nullable ones.
    No partial rewrite is ever reachable through a pin.
    """
    meta = pf.metadata.row_group(group)
    # Bound the row count even for tiny, highly compressed inputs. Halve
    # again below if variable-length columns are larger than the estimate.
    rows = max(1, min(65536, (4 << 20) * meta.num_rows // max(1, meta.total_byte_size)))
    integral = any(kind.endswith((":int32", ":int64")) for _, kind in fields)
    dictionary = [field.name for field, leaves in physical_columns(pf)
                  if len(leaves) == 1 and meta.column(leaves.start).has_dictionary_page]
    variable = [name for name, kind in fields if kind in ("string", "binary") and name in dictionary]
    if variable:
        pf = pq.ParquetFile(pa.BufferReader(raw), read_dictionary=variable)

    def write(batch):
        if variable and batch.nbytes > 7 << 20:
            batch = pa.RecordBatch.from_arrays(
                [compact_values(values) for values in batch.columns], schema=batch.schema
            )
        if batch.nbytes <= 7 << 20 or batch.num_rows == 1:
            buf = pa.BufferOutputStream()
            pq.write_table(
                pa.Table.from_batches([batch]), buf, compression="snappy", use_dictionary=dictionary,
                store_decimal_as_integer=integral, data_page_version="1.0", write_statistics=False,
                store_schema=False,
            )
            piece = buf.getvalue().to_pybytes()
            # Keep an indivisible row intact after a verified rewrite.
            # The reader admits the selected chunks under its own grant.
            cols, tail, part, sizes = layout(piece, table, field, subdivide=True)
            check(cols == fields, "cannot preserve physical schema while splitting")
            ((n, chunks),) = sizes
            if chunks is not None:
                check(n == batch.num_rows, "row group length changed")
                verified_piece(batch, piece, variable)
                yield piece, part, len(tail), [[n, chunks]]
                return
        check(batch.num_rows > 1, "one Parquet row exceeds the native scan slot")
        half = batch.num_rows // 2
        yield from write(batch.slice(0, half))
        yield from write(batch.slice(half))

    seen = 0
    for batch in pf.iter_batches(batch_size=rows, row_groups=[group], use_threads=False):
        seen += batch.num_rows
        yield from write(batch)
    check(seen == meta.num_rows, "incomplete row group rewrite")


def fragments(sink, raw, table, field, fields, pf, tail, groups, i, stats):
    """Yield one posting mask, data object and independent witness at a time."""
    def store(data):
        check(0 < len(data) <= DATA_CAP, "data segment size")
        ref = sink.put(data, "data")
        check(ref.sha == digest(data) and ref.size == len(data), "wrong data receipt")
        stats.update(objects=1, stored_bytes=len(data))
        return ref

    original = None
    for first, footer, parts in slices(tail, i, pf.num_row_groups, groups, fields):
        if footer is None:
            stats.update(rewritten_groups=1, rewritten_rows=parts)
            for data, part, length, batch in reblock(raw, pf, first, table, field, fields):
                desc = [length, i, first, pf.num_row_groups]
                yield first, desc, batch, store(data), data, part, 0
        elif len(raw) > DATA_CAP:
            # Cut at a row-group boundary. Every compressed page stays
            # byte-identical. The original object identity is in the pin.
            start, stop = parts[0][1][0][0], parts[-1][1][-1][1]
            data = raw[start:stop]
            for _, chunks in parts:
                for chunk in chunks:
                    chunk[0] -= start
                    chunk[1] -= start
            desc = [len(tail), i, first, pf.num_row_groups, len(raw), start]
            stats.update(segments=1)
            yield first, desc, parts, store(data), data, pf, first
        else:
            if original is None:
                original = store(raw)
            yield first, footer, parts, original, raw, pf, first


def presence_chunk(sink, pf, group, name, kind, rows, storage):
    """Store a verified top-level validity vector outside the unchanged data.

    Only fields for which the native binder forbids value operations can
    use this representation. Keep null lists distinct from empty lists
    and null structs distinct from structs whose children are all null.
    """
    valid = []
    for batch in pf.iter_batches(batch_size=8192, row_groups=[group], columns=[name], use_threads=False):
        slot = batch.schema.get_field_index(name)
        check(slot >= 0, "missing presence source")
        valid.append(batch.column(slot).is_valid())
    bits = pa.concat_arrays(valid)
    check(len(bits) == rows, "presence row count")
    # Use a real V1 page for the ordinary validity decoder. Binary is
    # eligible only for a single oversized row. No synthetic SQL value
    # may ever escape as an answer.
    binary = kind == "binary"
    check(rows == 1 if binary else kind.startswith("valid:nested:"), "presence type")
    values = pc.if_else(bits, b"" if binary else False, None)
    buf = pa.BufferOutputStream()
    pq.write_table(pa.table({"present": values}), buf, compression="NONE", use_dictionary=False,
                   store_schema=False, write_statistics=False, data_page_version="1.0")
    raw = buf.getvalue().to_pybytes()
    mirror = pq.ParquetFile(pa.BufferReader(raw))
    actual = mirror.read(use_threads=False).column(0).combine_chunks()
    check(actual.is_valid().equals(bits), "presence verification")
    desc = chunk(raw, mirror.metadata.row_group(0).column(0), 1)
    data = raw[desc[0]:desc[1]]
    check(len(data) <= 256 + (rows + 1) // 2, "presence representation size")
    ref = sink.put(data, "data")
    check(ref.sha == desc[2] and ref.size == len(data), "presence receipt")
    storage.update(presence_chunks=1, presence_bytes=ref.size, objects=1, stored_bytes=ref.size)
    return [0, ref.size, *desc[2:], ref.ref()]


def field_pages(sink, columns):
    """Only an exceptionally wide directory needs another level."""
    if len(encode(columns)) <= RAW // 2:
        return columns
    # Count alone cannot bound a page of names. Keep the existing encoding
    # for standard pages. Smaller strides still support direct ordinal reads.
    step = FIELD_PAGE
    while step > 1 and any(len(encode(columns[i:i + step])) > RAW
                           for i in range(0, len(columns), step)):
        step //= 2
    refs = [store_page(sink, encode(columns[i:i + step]))
            for i in range(0, len(columns), step)]
    descriptor = {"count": len(columns), "pages": refs}
    if step != FIELD_PAGE:
        descriptor["step"] = step
    return descriptor


def publish(
    sink,
    sources,
    table,
    field,
    codes,
    *,
    force=(),
    folder=None,
    max_keys=None,
    page_cap=8192,
    fan=128,
    scratch_mib=512,
):
    """Return a ticket only after the last validated leaf and root are stored."""
    integer(field, 1)
    if max_keys is not None:
        integer(max_keys, 1, 1 << 20)
    integer(scratch_mib, 1, 4096)
    check(codes is not None, "expected native posting producer")
    force = set(force)
    requested = force.copy()
    storage = Counter()
    files = masks = groups = rows = size = postings = mandatory = 0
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

            exhausted = False

            def stage(query, values):
                nonlocal exhausted
                if exhausted:
                    return
                try:
                    db.executemany(query, values)
                except sqlite3.OperationalError as exc:
                    if exc.sqlite_errorcode != sqlite3.SQLITE_FULL:
                        raise
                    # SQLite may have rolled back the entire transaction.
                    # Never reuse any part of it for exclusion decisions.
                    exhausted = True

            def inventory():
                nonlocal files, masks, groups, rows, size, fields, mandatory
                for i, source in enumerate(sources):
                    if isinstance(source, bytes):
                        raw = source
                    else:
                        path = Path(source)
                        check(path.stat().st_size > 0, "empty Parquet file")
                        # The file stays immutable throughout publication.
                        # A view pins the mapping without a file-sized copy.
                        with pa.memory_map(str(path), "r") as mapped:
                            raw = memoryview(mapped.read_buffer()).cast("B")
                    check(len(raw) > 0, "empty Parquet file")
                    cols, tail, pf, physical_groups = layout(raw, table, field, subdivide=True)
                    if fields is None:
                        fields = cols
                    check(fields == cols, "mixed physical schemas")
                    # The native posting producer needs only the indexed
                    # column. Its physical ordinal may exceed a plan mask.
                    header = schema(table, [("posting_key", fields[field - 1][1])], 1)
                    column = fields[field - 1][0]
                    text = fields[field - 1][1] == "string"
                    original = pq.ParquetFile(pa.BufferReader(raw), read_dictionary=[column]) if text else pf
                    statement = f'SELECT posting_key FROM "{table}"'
                    fingerprint.update(sha256(raw).digest())
                    size += len(raw)
                    files += 1
                    storage.update(source_groups=pf.num_row_groups)
                    if not pf.metadata.num_rows:
                        storage.update(empty_files=1)
                    start_rows = rows
                    for first, footer, parts, obj, data, witness, base in fragments(
                        sink, raw, table, field, fields, pf, tail, physical_groups, i, storage
                    ):
                        if masks != i and isinstance(footer, str):
                            footer = [len(tail), i, first, pf.num_row_groups]
                        hits = {}
                        forced = 0

                        def flush():
                            stage("insert into posts values(?,?,?) on conflict(k,i) "
                                  "do update set m=posts.m | excluded.m",
                                  ((k, masks, signed_mask(m)) for k, m in hits.items()))
                            hits.clear()

                        verifier = original if witness is pf else (
                            pq.ParquetFile(pa.BufferReader(data), read_dictionary=[column]) if text else witness
                        )
                        for j, (n, chunks) in enumerate(parts):
                            rows += n
                            groups += 1
                            wide = n == 1 and chunks[-1][1] - chunks[0][0] > 12 << 20
                            if wide:
                                storage.update(wide_rows=1)
                            for k, (name, kind) in enumerate(fields):
                                if kind.startswith("valid:nested:") or (wide and kind == "binary"):
                                    chunks[k] = presence_chunk(sink, witness, base + j, name, kind, n, storage)
                                elif wide and not kind.startswith("unavailable:"):
                                    part = chunks[k]
                                    lo, hi = part[:2]
                                    if hi - lo > 8 << 20:
                                        # Verify each bounded range *before* handing
                                        # its bytes to the native stream. Retain the
                                        # whole chunk fingerprint as a second check.
                                        part[2] = [part[2], *(digest(data[x:min(hi, x + (8 << 20))])
                                                              for x in range(lo, hi, 8 << 20))]
                                        storage.update(range_hashes=len(part[2]) - 1)
                            if (i, first + j) in requested:
                                force.discard((i, first + j))
                                forced |= 1 << j
                                continue
                            if exhausted:
                                continue
                            p = chunks[field - 1]
                            if n == 1 and single_size([p])[1] > 73 << 20:
                                # Cannot obtain a native posting. Keep full
                                # coverage for queries on other columns.
                                forced |= 1 << j
                                continue
                            if n == 1 and p[1] - p[0] > 12 << 20:
                                packet = posting_parts(p, data)
                            else:
                                packet = frame(n, [(1, p, data[p[0] : p[1]])])
                            observed = codes(header, statement, packet)
                            del packet
                            check(
                                len(observed) <= n * 4 and not len(observed) % 4,
                                "invalid key stream",
                            )
                            arrow = verifier.read_row_group(
                                base + j, columns=[column], use_threads=False
                            ).column(0)
                            check(len(arrow) == n, "witness row count")
                            if not observed:
                                forced |= 1 << j
                            for actual in posting_batches(arrow, observed, max_keys):
                                if actual is None or (max_keys is not None
                                        and len(hits) + len(actual) > max_keys
                                        and len(hits.keys() | actual) > max_keys):
                                    forced |= 1 << j
                                    continue
                                if max_keys is None and len(hits) + len(actual) > POSTING_WINDOW:
                                    flush()
                                for k in actual:
                                    hits[k] = hits.get(k, 0) | (1 << j)
                        if forced:
                            stage("insert into scan values(?,?)", [(masks, signed_mask(forced))])
                            mandatory += forced.bit_count()
                        flush()
                        descriptor = [[n, field_pages(sink, chunks)] for n, chunks in parts]
                        body = encode([obj.ref(), footer, descriptor])
                        check(len(body) + 4 <= RAW, "analytical descriptor exceeds 256 KiB")
                        masks += 1
                        yield LENGTH.pack(len(body)) + body
                    check(rows - start_rows == pf.metadata.num_rows, "incomplete physical source")

            inventory_root = build_tree(sink, "file", file_leaves(inventory()), fan=fan)
            check(not force and files > 0, "unknown mandatory group or empty inventory")
            if exhausted:
                mandatory = groups
                hits = scan = None
            else:
                db.commit()
                postings = db.execute("select count(*) from posts").fetchone()[0]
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
    if masks:
        check_node(inventory_root, "file")
        check(inventory_root[:3] == [0, masks - 1, masks], "incomplete inventory")
    else:
        check(inventory_root is hits is scan is None and storage["empty_files"] == files,
              "invalid empty inventory")
    source = fingerprint.hexdigest()
    directory = field_pages(sink, fields)
    identity = {
        "field": field,
        "manifest": source,
        "schema": digest(schema_identity(table, fields, field, paged=isinstance(directory, dict))),
    }
    meta = {
        "files": files,
        "groups": groups,
        "rows": rows,
        "size": size,
        "source": source,
        "identity": identity,
        "schema": [table, directory],
        "postings": postings,
        "mandatory": mandatory,
    }
    if masks != files:
        meta["masks"] = masks
    if exhausted:
        meta["scan_all"] = "publisher scratch exhausted"
    if (storage["segments"] or storage["wide_rows"] or storage["rewritten_groups"] or storage["empty_files"]
            or storage["presence_chunks"] or groups < storage["source_groups"]):
        meta["storage"] = dict(storage)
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
