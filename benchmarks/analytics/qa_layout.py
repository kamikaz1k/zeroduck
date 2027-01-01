"""Publication-time Parquet metadata and page boundaries for the flat reader.

This module runs only in the trusted publisher. Page payloads are opaque.
The production reader consumes byte spans through qa_wire.py without PyArrow.
"""

from __future__ import annotations

import struct

import pyarrow as pa
import pyarrow.parquet as pq
from qa_wire import schema
from r2_pages import GROUP_CAP, check, digest, integer

# Private page ABI, independent of the Parquet CompressionCodec enum.
CODECS = {"UNCOMPRESSED": 0, "SNAPPY": 1, "ZSTD": 2}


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


def chunk(raw, col, optional):
    codec = CODECS.get(col.compression)
    check(not col.file_path and codec is not None, "column codec or path")
    start = col.dictionary_page_offset if col.has_dictionary_page else col.data_page_offset
    end = start + col.total_compressed_size
    check(4 <= start < end < len(raw), "column extent")
    pos = start
    count = 0
    pages = []
    while pos < end:
        page = Header(raw, pos, end)
        fields = page.fields()
        size = integer(fields[3], 0, end - page.pos)
        plain = integer(fields[2], 0, 64 << 20)
        check(codec != 0 or size == plain, "uncompressed page")
        if fields[1] == 2:
            check(not pages and fields[7][2] in (0, 2), "invalid dictionary")
            kind = 1
            entries = integer(fields[7][1], 0, 1 << 20)
        else:
            check(fields[1] == 0, "expected a Parquet V1 data page")
            data = fields[5]
            check(data[2] in (0, 2, 8) and data[3] == 3, "unsupported page encoding")
            kind = 0 if data[2] == 0 else 2
            check(not kind or (pages and pages[0][4] == 1), "missing dictionary")
            entries = integer(data[1], 1, 1 << 20)
            count += entries
        pages.append([page.pos - pos, size, plain, entries, kind])
        pos = page.pos + size
    check(pos == end and count == col.num_values, "incomplete chunk")
    return [
        start,
        end,
        digest(raw[start:end]),
        int(optional),
        codec,
        pages,
    ]


def describe(raw, table, indexed):
    pf = pq.ParquetFile(pa.BufferReader(raw))
    fields = []
    for j, f in enumerate(pf.schema_arrow):
        field = pf.schema.column(j)
        kind = str(f.type)
        if pa.types.is_decimal(f.type):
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
                "int64": "INT64",
                "string": "BYTE_ARRAY",
                "date32[day]": "INT32",
            }
            check(physical.get(kind) == field.physical_type, "unsupported Parquet type")
            if kind == "date32[day]":
                check(field.logical_type.type == "DATE", "mismatched DATE annotation")
        fields.append([f.name, kind])
    schema(table, fields, indexed)
    meta = pf.metadata
    check(meta.num_columns == len(fields) and 1 <= meta.num_row_groups <= 64, "physical schema")
    size = struct.unpack_from("<I", raw, len(raw) - 8)[0] + 8
    check(8 < size <= 65535 and raw[:4] == raw[-4:] == b"PAR1", "Parquet footer")
    tail = raw[-size:]
    groups = []
    prev = 4
    for i in range(meta.num_row_groups):
        group = meta.row_group(i)
        n = integer(group.num_rows, 1, 1 << 20)
        chunks = []
        for j, (name, kind) in enumerate(fields):
            col, field = group.column(j), pf.schema.column(j)
            check(
                col.num_values == n
                and col.path_in_schema == name
                and not field.max_repetition_level
                and field.max_definition_level <= 1
                and col.physical_type == field.physical_type,
                "flat physical columns only",
            )
            part = chunk(raw, col, field.max_definition_level)
            check(prev <= part[0] < part[1] <= len(raw) - size, "overlapping chunks")
            chunks.append(part)
            prev = part[1]
        check(prev - chunks[0][0] <= GROUP_CAP, "row group exceeds 8 MiB")
        groups.append([n, chunks])
    return fields, tail, groups
