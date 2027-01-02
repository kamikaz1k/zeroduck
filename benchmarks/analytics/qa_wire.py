"""Pinned schema and opaque native-plan transport. No SQL grammar here."""

from __future__ import annotations

import re
import struct

BLOCK = 8192
TYPES = ("", "int32", "int64", "string", "date32[day]", "double", "float", "bool", "binary")
DECIMAL = re.compile(
    r"decimal128\(([1-9][0-9]?), ([0-9]|[1-9][0-9])\):(int32|int64|fixed[1-8])"
)
ID = re.compile("[a-z_][a-z_0-9]*")
# These types expose only validity. No values reach arithmetic or indexes.
OPAQUE = frozenset(TYPES[5:])
FIXED = re.compile(r"valid:fixed([1-9][0-9]{0,2}):.+")


def validity_only(kind):
    return kind in OPAQUE or isinstance(kind, str) and kind.startswith("valid:")


def unavailable(kind):
    return isinstance(kind, str) and kind.startswith("unavailable:")


def identifier(name):
    """Quoted and bare identifiers use the native lexer's ASCII folding."""
    if not isinstance(name, str) or not name or "\0" in name:
        raise ValueError("invalid pinned column")
    return name.encode().lower()


def identity(table, fields, indexed, *, paged=False):
    """Authenticate the complete physical schema, even when a plan only sees a subset."""
    if type(indexed) is not int or not 1 <= indexed <= len(fields):
        raise ValueError("invalid physical index column")
    if validity_only(fields[indexed - 1][1]) or unavailable(fields[indexed - 1][1]):
        raise ValueError("unsupported Parquet type for the index field")
    if not paged and len(fields) <= 63 and not any(
        validity_only(kind) or unavailable(kind) or identifier(name) != name.encode() for name, kind in fields
    ):
        return schema(table, fields, indexed)
    if len({identifier(name) for name, _ in fields}) != len(fields):
        raise ValueError("repeated field in physical schema")
    for start in range(0, len(fields), 63):
        # Check names without making unsupported types executable. The
        # complete logical type remains in the identity below.
        schema(table, [(n, "int32" if unavailable(k) else k) for n, k in fields[start:start + 63]], 1)
    import json
    return b"ZQAW\0" + json.dumps([table, fields, indexed], separators=(",", ":")).encode()


def field_type(kind):
    """Low byte is the SQL type. DECIMAL carries its physical width separately."""
    if unavailable(kind):
        raise ValueError("selected column has an unsupported logical type")
    if isinstance(kind, str) and kind.startswith("valid:nested:"):
        # Published presence chunks use the same validity-only decoder as
        # Boolean. A LIST or STRUCT is never passed to that flat decoder.
        return TYPES.index("bool")
    if kind in TYPES[1:]:
        return TYPES.index(kind)
    if kind in ("int8", "int16", "uint8", "uint16"):
        return 1  # Narrow signed and unsigned values all fit a physical signed INT32.
    fixed = FIXED.fullmatch(kind) if isinstance(kind, str) else None
    if fixed and int(fixed[1]) <= 255:
        return 9 | (int(fixed[1]) << 8)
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


# Every name, output, filter or literal consumes at least a token and a
# delimiter. The SELECT prefix pays for implicit index fields. These are
# wire safety checks derived from the size of a single statement. They do
# not constrain the physical schema, which is discovered one page at a time.
STATEMENT_BYTES = 1 << 16  # includes the terminating zero
# Referenced names plus one implicit index name per relation. Reserve a
# statement's worth for each so SQL padding cannot displace a field.
NAME_BYTES = 3 * STATEMENT_BYTES
MAX_ITEMS = STATEMENT_BYTES // 2
ACTIVE_FIELDS = MAX_ITEMS
ROW_BYTES = 64 * MAX_ITEMS
SCALAR_BYTES = 16 * STATEMENT_BYTES
DISCOVERY = 1 << 19  # distinct from every one-based column ID


def field_bytes(n):
    """Bytes for one field array. Index zero is reserved."""
    return ((n // 4096) + 1) * 4096 if n > 63 else 0


def schema(table, fields, indexed):
    """Serialize the writer-verified schema in physical order (one-based fields)."""
    if (
        not isinstance(table, str)
        or not ID.fullmatch(table)
        or len(table) >= 48
        or not 1 <= len(fields) <= ACTIVE_FIELDS
        or type(indexed) is not int
        or not 1 <= indexed <= len(fields)
    ):
        raise ValueError("invalid pinned table or index")
    result = bytearray(struct.pack("<QQ48s", len(fields), indexed, table.encode()))
    names = set()
    pool = bytearray()
    end = max(4096, (len(fields) + 2) * 64)
    for name, kind in fields:
        key = identifier(name)
        if key in names:
            raise ValueError("invalid or repeated pinned column")
        names.add(key)
        if len(key) >= 56:
            record = struct.pack("<II", 0, end + len(pool))
            pool.extend(key)
            pool.append(0)
        else:
            record = key
        result += struct.pack("<Q56s", field_type(kind), record)
    if not pool:
        return bytes(result).ljust(4096, b"\0")
    struct.pack_into("<I", result, 12, len(pool))
    return bytes(result).ljust(end, b"\0") + pool


def pooled_bytes(header):
    return int.from_bytes(header[12:16], "little")


def statement(header, sql):
    data = sql.encode("utf-8")
    count = int.from_bytes(header[:8], "little")
    # Keep the fixed physical identity of old pins. At binding time
    # always reserve one final 64-byte slot for the other relation.
    width = max(4096, (count + 2) * 64)
    if 63 <= count <= ACTIVE_FIELDS and len(header) == width - 64:
        header += bytes(64)
    pool = pooled_bytes(header)
    if not 1 <= count <= ACTIVE_FIELDS or len(header) != width + pool:
        raise ValueError("invalid schema width")
    if b"\0" in data or not 0 < len(data) < STATEMENT_BYTES:
        raise ValueError("expected a single statement below 65536 bytes")
    extra = max(0, len(data) + 1 - 16384)
    if pool > NAME_BYTES:
        raise ValueError("active field names exceed the 192 KiB name pool")
    if extra:
        header = header[:4] + struct.pack("<I", extra) + header[8:]
    return header + data.ljust(16384 + extra, b"\0")


def join_header(probe, build, indexed):
    """Two individually verified schemas. Last header slot names the other relation."""
    left, fields = probe
    right, extra = build
    if (
        left == right
        or not fields
        or not extra
        or len(fields) + len(extra) > ACTIVE_FIELDS
        or not 1 <= indexed <= len(fields)
    ):
        raise ValueError(
            f"expected two different tables with at most {ACTIVE_FIELDS} active columns in total"
        )
    schema(right, extra, 1)
    header = schema(left, [*fields, *extra], indexed)
    end = max(4032, (len(fields) + len(extra) + 1) * 64)
    return header[:end] + struct.pack("<QQ48s", len(fields), 0, right.encode()) + header[end+64:]


def validate_size(plan):
    """Count whole descriptor and literal arrays, never partial overflows."""
    if len(plan) < BLOCK:
        raise ValueError("truncated analytical plan")
    predicates = int.from_bytes(plan[40:48], "little")
    literals, scalar = struct.unpack_from("<II", plan, 120)
    keys, measures = struct.unpack_from("<QQ", plan, 24)
    outputs = keys + measures
    fields = int.from_bytes(plan[:8], "little")
    size = BLOCK + (predicates * 64 if predicates > 16 else 0)
    size += literals * 16 if literals > 64 else 0
    size += scalar if scalar > 5040 else 0
    size += outputs * 64 if outputs > 12 else 0
    size += 3 * field_bytes(fields)
    if (not 1 <= fields <= ACTIVE_FIELDS or not 1 <= outputs <= MAX_ITEMS
            or predicates > MAX_ITEMS or literals > MAX_ITEMS or scalar > SCALAR_BYTES or scalar % 16
            or int.from_bytes(plan[96:104], "little") != 64*keys + 32*measures
            or len(plan) != size):
        raise ValueError("invalid plan length")


def routing(plan):
    """Only the binder selects safe posting keys and mandatory columns."""
    validate_size(plan)
    n, _, mask = struct.unpack_from("<3Q", plan)
    (count,) = struct.unpack_from("<Q", plan, 112)
    if not 1 <= n <= ACTIVE_FIELDS or mask >> (n + 1) or mask & 1 or count > 16:
        raise ValueError("invalid plan projection")
    ids = [i for i in range(1, min(n, 63) + 1) if mask & 1 << i]
    if n > 63:
        flags = plan[-field_bytes(n):]
        if (flags[0] or any(flags[n + 1:]) or max(flags) > 1
                or ids != [i for i in range(1, 64) if flags[i]]):
            raise ValueError("invalid wide projection")
        ids += [i for i in range(64, n + 1) if flags[i]]
    return ids, sorted(set(struct.unpack_from(f"<{count}i", plan, 192)))


FRAME = struct.Struct("<QQ")
COLUMN = struct.Struct("<IIQ")
PAGE = struct.Struct("<6I")
END = FRAME.pack(0, 0)
PROBE = FRAME.pack(1, 0)  # Exactly once after all build frames, only in join scan mode.
CONFIRM_BUILD = FRAME.pack(0xA11, 0)  # Also return the tag before opening any probe ranges.


def single_size(columns):
    """Admission for one row at PCs 432, 448, 478 and 4728 in qa-exec."""
    framed = COLUMN.size * len(columns)
    decoded = 9 * len(columns)  # value slot and validity byte for each vector
    for part in columns:
        codec, pages = part[4:6]
        if pages is None:
            raise ValueError("large single-row scan needs page headers, republish the pin")
        for _, size, plain, _, _ in pages:
            framed += PAGE.size + size
            if codec:
                decoded += plain
    # The native input starts at +20 MiB, vectors at +29 MiB or the
    # aligned input end, and dictionary scratch starts at +93 MiB.
    return framed, max(9 << 20, (framed + 15) & ~15) + decoded


def posting_parts(part, raw):
    """One large, already authenticated publisher column. Keep data as views."""
    framed, need = single_size([part])
    if need > 73 << 20:
        raise ValueError("posting frame exceeds the shared scan arena")
    lo, hi, _, optional, codec, pages = part
    data = memoryview(raw)
    if not 0 <= lo < hi <= len(data):
        raise ValueError("posting column bounds")
    pieces = [FRAME.pack(framed, 1), COLUMN.pack(1, optional, len(pages))]
    for header, size, plain, n, kind in pages:
        lo += header
        pieces.append(PAGE.pack(size, plain, n, kind, codec, 0))
        pieces.append(data[lo:lo + size])
        lo += size
    if lo != hi or sum(map(len, pieces)) != framed + FRAME.size:
        raise ValueError("posting column extent")
    return tuple(pieces)


def frame(rows, columns, *, window=None):
    """Frame verified compressed chunks without interpreting any data bytes."""
    data = bytearray()
    frame_limit = (13 if rows == 1 else 9) << 20
    for field, part, raw in columns:
        lo, hi, _, optional, codec, pages = part
        start = len(data)
        data += COLUMN.pack(field, optional, 0)
        if pages is None:
            from qa_layout import page_layout
            pages = page_layout(raw, 0, len(raw), codec, rows)
        offset = 0
        count = 0
        for count, (header, size, plain, n, kind) in enumerate(pages, 1):
            if len(data) + PAGE.size + size > frame_limit:
                raise ValueError("scan frame exceeds 9 MiB")
            offset += header
            data += PAGE.pack(size, plain, n, kind, codec, 0)
            data += raw[offset : offset + size]
            offset += size
        COLUMN.pack_into(data, start, field, optional, count)
        if offset != hi - lo or offset != len(raw):
            raise ValueError("chunk framing mismatch")
    if len(data) > frame_limit or not 1 <= rows <= 1 << 20:
        raise ValueError("scan frame limit")
    if window is not None:
        first, stop = window
        if not 0 <= first < stop <= rows:
            raise ValueError("invalid join build window")
        return FRAME.pack((first << 32) | len(data), (stop << 32) | rows) + data
    return FRAME.pack(len(data), rows) + data


def text_keys(plan):
    """Only a projected or grouped text key can carry extension records."""
    keys, measures = struct.unpack_from("<QQ", plan, 24)
    count = keys + measures
    end = len(plan) - 3 * field_bytes(int.from_bytes(plan[:8], "little"))
    first = (256 if count <= 12 else end - count * 64) + 48
    return any(
        int.from_bytes(plan[p:p + 8], "little") == 3
        for p in range(first, first + 64 * keys, 64)
    )


def group_slots(plan, requested):
    """A wider row reduces the number of resident groups before spilling."""
    stride = int.from_bytes(plan[96:104], "little")
    if not stride:
        return requested  # The lab-only reference adapter has no native row.
    if not 32 <= stride <= ROW_BYTES or stride % 32:
        raise ValueError("invalid partial stride")
    return min(requested, 1 << (((16 << 20) // stride).bit_length() - 1))


def config(mode, capacity=4096, fd=3, scratch=64 << 20, output=8 << 20, lookup=0, labels=0, rank=(0, 0)):
    return struct.pack("<7Q2I", mode, capacity, fd, scratch, output, lookup, labels, *rank)
