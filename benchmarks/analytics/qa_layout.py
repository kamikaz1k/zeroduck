"""Trusted publisher metadata and a bounded page-header iterator.

The iterator can reconstruct long page lists directly from a verified
chunk. Only publication requires PyArrow. Check the Zstandard frame
prefix here so an unsupported flag cannot hide in an unindexed column.
"""

from __future__ import annotations

import struct

from r2_pages import DATA_CAP, GROUP_CAP, check, digest, integer

# Private page ABI, independent of the Parquet CompressionCodec enum.
CODECS = {"UNCOMPRESSED": 0, "SNAPPY": 1, "ZSTD": 2}


class RewritePage(ValueError):
    """Recognized Parquet feature that needs a publisher-side conversion."""


class Header:
    """The compact Thrift subset used by a Parquet PageHeader."""

    def __init__(self, raw, start, end):
        self.raw, self.pos, self.end = raw, start, end

    def byte(self):
        check(self.pos < self.end, "truncated PageHeader")
        self.pos += 1
        return self.raw[self.pos - 1]

    def unsigned(self):
        n = 0
        for shift in range(0, 70, 7):
            b = self.byte()
            n |= (b & 127) << shift
            if b < 128:
                return n
        raise ValueError("oversized page integer")

    def signed(self):
        v = self.unsigned()
        return (v >> 1) ^ -(v & 1)

    def fields(self, depth=0):
        check(depth < 8, "nested PageHeader")
        last = 0
        result = {}
        while code := self.byte():
            k = code & 15
            last = last + (code >> 4) if code >= 16 else self.signed()
            check(last not in result and len(result) < 64, "invalid field id")
            if k in (1, 2):
                value = k == 1
            elif k == 3:
                value = self.byte()
            elif k in (4, 5, 6):
                value = self.signed()
            elif k == 8:
                length = self.unsigned()
                self.pos += length
                check(self.pos <= self.end, "invalid page statistics")
                value = None
            elif k == 12:
                value = self.fields(depth + 1)
            else:
                raise ValueError("unsupported PageHeader field type")
            result[last] = value
        return result


def page_layout(raw, start, end, codec, rows):
    pos = start
    count = decoded = 0
    dictionary = False
    while pos < end:
        page = Header(raw, pos, end)
        fields = page.fields()
        size = integer(fields[3], 0, end - page.pos)
        plain = integer(fields[2], 0, 64 << 20)
        decoded += plain
        check(decoded <= 64 << 20, "decoded column chunk exceeds 64 MiB")
        check(codec != 0 or size == plain, "uncompressed page")
        if fields[1] == 2:
            check(pos == start and fields[7][2] in (0, 2), "invalid dictionary")
            dictionary = True
            kind = 1
            entries = integer(fields[7][1], 0, 1 << 20)
        else:
            if fields[1] == 3:
                raise RewritePage("expected a Parquet V1 data page")
            check(fields[1] == 0, "expected a Parquet V1 data page")
            data = fields[5]
            if data[2] in (5, 6, 7, 9):
                raise RewritePage("unsupported page encoding")
            check(data[2] in (0, 2, 8) and data[3] == 3, "unsupported page encoding")
            kind = 0 if data[2] == 0 else 2
            check(not kind or dictionary, "missing dictionary")
            entries = integer(data[1], 1, 1 << 20)
            count += entries
        if codec == CODECS["ZSTD"]:
            # Match the native frame gate. In particular standard Zstd
            # checksums require a verified rewrite before publication.
            prefix = bytes(raw[page.pos:page.pos + min(size, 5)])
            if len(prefix) != 5 or prefix[:4] != b"\x28\xb5\x2f\xfd" or prefix[4] & 31:
                raise RewritePage("Zstandard frame requires verified decoding")
        yield [page.pos - pos, size, plain, entries, kind]
        pos = page.pos + size
    check(pos == end and count == rows, "incomplete chunk")


def chunk(raw, col, optional, footprint=None):
    codec = CODECS.get(col.compression)
    check(not col.file_path and codec is not None, "column codec or path")
    start = col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
    end = start + col.total_compressed_size
    check(4 <= start < end < len(raw), "column extent")
    # Small page lists are the fast path. For a long list, readers can
    # reconstruct it from the same authenticated byte range with no extra GET.
    pages = []
    for page in page_layout(raw, start, end, codec, col.num_values):
        if footprint is not None:
            footprint[0] += 24 + page[1]
            if codec:
                footprint[1] += page[2]
        if pages is not None:
            if len(pages) == 512:
                pages = None
            else:
                pages.append(page)
    return [
        start,
        end,
        digest(raw[start:end]),
        int(optional),
        codec,
        pages,
    ]


def physical_columns(pf):
    """Map top-level Arrow fields to all their consecutive Parquet leaves."""
    def count(kind):
        return sum(count(kind.field(i).type) for i in range(kind.num_fields)) if kind.num_fields else 1

    start = 0
    for field in pf.schema_arrow:
        stop = start + count(field.type)
        check(start < stop <= pf.metadata.num_columns, "physical field count")
        yield field, range(start, stop)
        start = stop
    check(start == pf.metadata.num_columns, "physical schema")


def layout(raw, table, indexed, *, subdivide=False):
    import pyarrow as pa
    import pyarrow.parquet as pq
    from qa_wire import identity

    pf = pq.ParquetFile(pa.BufferReader(raw))
    fields = []
    for f, leaves in physical_columns(pf):
        field = pf.schema.column(leaves.start)
        kind = str(f.type)
        if pa.types.is_list(f.type) or pa.types.is_large_list(f.type) or pa.types.is_struct(f.type):
            kind = "valid:nested:" + kind
        elif pa.types.is_nested(f.type):
            kind = "unavailable:" + kind
        elif pa.types.is_decimal(f.type) and f.type.precision <= 18:
            check(
                field.precision == f.type.precision and field.scale == f.type.scale,
                "mismatched DECIMAL annotation",
            )
            storage = field.physical_type.lower()
            if storage == "fixed_len_byte_array":
                storage = f"fixed{field.length}"
            kind += ":" + storage
        else:
            physical = {
                "int32": "INT32",
                "int8": "INT32",
                "int16": "INT32",
                "uint8": "INT32",
                "uint16": "INT32",
                "int64": "INT64",
                "string": "BYTE_ARRAY",
                "date32[day]": "INT32",
                "double": "DOUBLE",
                "float": "FLOAT",
                "bool": "BOOLEAN",
                "binary": "BYTE_ARRAY",
            }
            if kind not in physical:
                # Preserve the logical annotation in the signed identity.
                # A fixed-width physical value can expose validity even
                # if the arithmetic kernel cannot interpret its contents.
                width = {"INT32": 4, "INT64": 8, "INT96": 12,
                         "FIXED_LEN_BYTE_ARRAY": field.length}.get(field.physical_type)
                kind = (f"valid:fixed{width}:{kind}" if width and width <= 255
                        else "unavailable:" + kind)
            else:
                check(physical.get(kind) == field.physical_type, "unsupported Parquet type")
            if kind == "date32[day]":
                check(field.logical_type.type == "DATE", "mismatched DATE annotation")
        fields.append([f.name, kind])
    identity(table, fields, indexed)
    size = struct.unpack_from("<I", raw, len(raw) - 8)[0] + 8
    check(8 < size <= len(raw) - 4 and raw[:4] == raw[-4:] == b"PAR1", "Parquet footer")
    tail = raw[-size:]
    return fields, tail, pf, group_layout(raw, pf, fields, size, subdivide=subdivide)


def group_layout(raw, pf, fields, size, *, subdivide=False):
    meta = pf.metadata
    mapping = list(physical_columns(pf))
    prev = 4
    seen = 0
    for i in range(meta.num_row_groups):
        group = meta.row_group(i)
        n = integer(group.num_rows)
        seen += n
        # Scan slots use one 8-byte value and one validity byte per row
        # plus every decompressed payload. The posting pass is also a scan.
        footprint = [16 * len(fields), 9 * n * len(fields)]
        split = n > 1 << 20 or footprint[1] > 64 << 20
        chunks = []
        for j, ((name, kind), (_, leaves)) in enumerate(zip(fields, mapping, strict=True)):
            if kind.startswith(("unavailable:", "valid:nested:")):
                # Never hand nested values to a flat decoder. Record
                # their physical extents to preserve ordinal and range
                # checks for the supported fields that follow them.
                for k in leaves:
                    leaf = group.column(k)
                    check(not leaf.file_path and (leaf.path_in_schema == name
                          or leaf.path_in_schema.startswith(name + ".")), "nested column path")
                    if not n:
                        continue
                    lo = leaf.dictionary_page_offset if leaf.has_dictionary_page else leaf.data_page_offset
                    hi = lo + leaf.total_compressed_size
                    check(prev <= lo < hi <= len(raw) - size, "overlapping nested chunks")
                    if k == leaves.start:
                        start = lo
                    prev = hi
                if n:
                    if j == 0:
                        first = start
                    # Out-of-range codec tag is a second guard against
                    # ever projecting this opaque, possibly multi-leaf field.
                    chunks.append([start, prev, digest(raw[start:prev]), 1, -1, None])
                    if kind.startswith("valid:nested:"):
                        # Reserve space for the separately verified, flat
                        # V1 definition levels and bit-packed Boolean values.
                        footprint[0] += 256 + (n + 1) // 2
                        split |= footprint[0] > 9 << 20
                    split |= prev - first > DATA_CAP
                continue
            col, field = group.column(leaves.start), pf.schema.column(leaves.start)
            check(
                col.num_values == n
                and col.path_in_schema == name
                and not field.max_repetition_level
                and field.max_definition_level <= 1
                and col.physical_type == field.physical_type,
                "flat physical columns only",
            )
            check(not col.file_path, "external column path")
            if col.compression not in CODECS:
                check(subdivide and col.compression in ("GZIP", "BROTLI", "LZ4", "LZ4_RAW"),
                      "column codec or path")
                split = True
            if not n:
                # A schema-only file may have no pages or only a dictionary.
                # Neither offsets nor a synthetic row belong in the read path.
                continue
            lo = col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
            hi = lo + col.total_compressed_size
            check(prev <= lo < hi <= len(raw) - size, "overlapping chunks")
            prev = hi
            if j == 0:
                first = lo
            # Splittable groups use the ordinary single-range ceiling.
            # One indivisible row can use the whole task, in several GETs.
            singleton = subdivide and n == 1
            split |= hi - first > (DATA_CAP if singleton else (12 << 20 if n == 1 else GROUP_CAP))
            split |= col.total_uncompressed_size > 64 << 20
            if not split:
                try:
                    chunks.append(chunk(raw, col, field.max_definition_level, footprint))
                except RewritePage:
                    if not subdivide:
                        raise
                    split = True
                else:
                    # A singleton cannot be subdivided. Admit its selected
                    # columns against the joint input/vector arena at read time.
                    if not singleton:
                        borrowed = max(0, ((footprint[0] + 15) & ~15) - (9 << 20))
                        split = footprint[0] > (13 << 20 if n == 1 else 9 << 20)
                        split |= footprint[1] + borrowed > 64 << 20
        if split:
            check(subdivide, "row group exceeds scan memory or row limit")
        yield [n, None if split else chunks]
    check(seen == meta.num_rows, "inconsistent Parquet row counts")


def describe(raw, table, indexed):
    fields, tail, _, groups = layout(raw, table, indexed)
    return fields, tail, list(groups)
