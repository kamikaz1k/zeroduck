"""Opaque result transport. Length and hash always describe unencoded bytes."""

import zlib

from r2_pages import MIB, check, digest, hexword, integer

LIMIT = 8 * MIB
PREFIX = 37


def prefix(key, attempt):
    return bytes.fromhex(hexword(key)) + bytes([integer(attempt, 1, 4)])


def pack(raw, r, codec):
    check(
        type(raw) is bytes and len(raw) == integer(r["size"], 0, LIMIT) and digest(raw) == r["sha"],
        "worker body changed",
    )
    tag = prefix(r["key"], r["attempt"])
    check(codec in ("raw", "zlib1"), "unknown transfer encoding")
    if codec == "zlib1":
        smaller = zlib.compress(raw, 1)
        if len(smaller) < len(raw):
            return b"ZDC1" + tag + smaller
    return b"ZDX1" + tag + raw


def unpack(body, r, codec):
    check(codec in ("raw", "zlib1"), "unknown transfer encoding")
    size = integer(r["size"], 0, LIMIT)
    check(
        PREFIX <= len(body) <= PREFIX + size and body[4:PREFIX] == prefix(r["key"], r["attempt"]),
        "invalid result object",
    )
    payload = body[PREFIX:]
    if body[:4] == b"ZDC1":
        check(codec == "zlib1" and len(payload) < size, "unexpected compressed result")
        stream = zlib.decompressobj()
        try:
            raw = stream.decompress(payload, size + 1)
        except zlib.error as exc:
            raise ValueError("invalid result object") from exc
        check(
            stream.eof and not stream.unused_data and not stream.unconsumed_tail,
            "incomplete or trailing result frame",
        )
    else:
        check(body[:4] == b"ZDX1", "unknown result frame")
        raw = payload
    check(len(raw) == size and digest(raw) == hexword(r["sha"]), "invalid result object")
    return raw
