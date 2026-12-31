"""Pinned schema and opaque native-plan transport. No SQL grammar here."""

from __future__ import annotations

import re
import struct

BLOCK = 8192
TYPES = ("", "int32", "int64", "string")
ID = re.compile("[a-z_][a-z_0-9]*")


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
            or kind not in TYPES[1:]
        ):
            raise ValueError("invalid or repeated pinned column")
        names.add(name)
        result += struct.pack("<Q56s", TYPES.index(kind), name.encode())
    return bytes(result).ljust(4096, b"\0")


def statement(header, sql):
    data = sql.encode("utf-8")
    if len(header) != 4096 or b"\0" in data or not 0 < len(data) < 16384:
        raise ValueError("expected a single statement below 16384 bytes")
    return header + data.ljust(16384, b"\0")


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


def config(mode, capacity=4096, fd=3, scratch=64 << 20, output=8 << 20):
    return struct.pack("<8Q", mode, capacity, fd, scratch, output, 0, 0, 0)
