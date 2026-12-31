"""Pinned schema and opaque native-plan transport. No SQL grammar here."""

from __future__ import annotations

import re
import struct

BLOCK = 8192
TYPES = ("", "int32", "int64", "string", "date32[day]")
DECIMAL = re.compile(
    r"decimal128\(([1-9][0-9]?), ([0-9]|[1-9][0-9])\):(int32|int64|fixed[1-8])"
)
ID = re.compile("[a-z_][a-z_0-9]*")


def field_type(kind):
    """Low byte is the SQL type. DECIMAL carries its physical width separately."""
    if kind in TYPES[1:]:
        return TYPES.index(kind)
    match = DECIMAL.fullmatch(kind) if isinstance(kind, str) else None
    if match is None:
        raise ValueError("unsupported pinned column")
    p, s, storage = match.groups()
    precision, scale = int(p), int(s)
    # Widths 1..8 denote big-endian two's complement. Codes 9 and 10
    # denote the little-endian INT32 and INT64 Parquet encodings.
    physical = (
        9 if storage == "int32" else 10 if storage == "int64" else int(storage[-1])
    )
    width = {9: 4, 10: 8}.get(physical, physical)
    if scale > precision or 10**precision > 1 << (8 * width - 1):
        raise ValueError("invalid DECIMAL precision, scale or physical width")
    return 32 + scale + (physical << 8) + (precision << 16)


def schema(table, fields, indexed):
    """Serialize the writer-verified schema in physical order (one-based fields)."""
    if (
        not isinstance(table, str)
        or not ID.fullmatch(table)
        or len(table) >= 48
        or not 1 <= len(fields) <= 63
        or type(indexed) is not int
        or not 1 <= indexed <= len(fields)
    ):
        raise ValueError("invalid pinned table or index")
    result = bytearray(struct.pack("<QQ48s", len(fields), indexed, table.encode()))
    names = set()
    for name, kind in fields:
        if (
            not isinstance(name, str)
            or not ID.fullmatch(name)
            or len(name) >= 56
            or name in names
        ):
            raise ValueError("invalid or repeated pinned column")
        names.add(name)
        result += struct.pack("<Q56s", field_type(kind), name.encode())
    return bytes(result).ljust(4096, b"\0")


def statement(header, sql):
    data = sql.encode("utf-8")
    if len(header) != 4096 or b"\0" in data or not 0 < len(data) < 16384:
        raise ValueError("expected a single statement below 16384 bytes")
    return header + data.ljust(16384, b"\0")


def join_header(probe, build, indexed):
    """Two individually verified schemas. Last header slot names the other relation."""
    left, fields = probe
    right, extra = build
    if (
        left == right
        or not fields
        or not extra
        or len(fields) + len(extra) > 62
        or not 1 <= indexed <= len(fields)
    ):
        raise ValueError(
            "expected two different tables with at most 62 columns in total"
        )
    schema(right, extra, 1)
    header = schema(left, [*fields, *extra], indexed)
    return header[:4032] + struct.pack("<QQ48s", len(fields), 0, right.encode())


def routing(plan):
    """Only the binder selects safe posting keys and mandatory columns."""
    if len(plan) != BLOCK:
        raise ValueError("invalid plan length")
    n, _, mask = struct.unpack_from("<3Q", plan)
    (count,) = struct.unpack_from("<Q", plan, 112)
    if not 1 <= n <= 63 or mask >> (n + 1) or mask & 1 or count > 16:
        raise ValueError("invalid plan projection")
    return (
        [i for i in range(1, n + 1) if mask & 1 << i],
        sorted(set(struct.unpack_from(f"<{count}i", plan, 192))),
    )


FRAME = struct.Struct("<QQ")
COLUMN = struct.Struct("<IIQ")
PAGE = struct.Struct("<6I")
END = FRAME.pack(0, 0)
PROBE = FRAME.pack(1, 0)  # Exactly once after all build frames, only in join scan mode.


def frame(rows, columns):
    """Frame verified compressed chunks without interpreting any data bytes."""
    data = bytearray()
    for field, part, raw in columns:
        lo, hi, _, optional, codec, pages = part
        data += COLUMN.pack(field, optional, len(pages))
        offset = 0
        for header, size, plain, n, kind in pages:
            offset += header
            data += PAGE.pack(size, plain, n, kind, codec, 0)
            data += raw[offset : offset + size]
            offset += size
        if offset != hi - lo or offset != len(raw):
            raise ValueError("chunk framing mismatch")
    if len(data) > 9 << 20 or not 1 <= rows <= 1 << 20:
        raise ValueError("scan frame limit")
    return FRAME.pack(len(data), rows) + data


def config(mode, capacity=4096, fd=3, scratch=64 << 20, output=8 << 20, lookup=0):
    return struct.pack("<8Q", mode, capacity, fd, scratch, output, lookup, 0, 0)
