"""Sparse logical row-group test for the independent ZeroLang ZDP1 lookup."""

import json
import struct
import numpy as np

from fixtures import WORK, require
from pages import DIR, LEAF, PIN, directory, pack_page

GROUPS = 133_027_248
HOT = 131_072
SPECIAL = {1: 1, 26: 1023, 68: 1024, 512 * 68 + 1: 1025, (1 << 32) * 68 + 1: HOT}


def header(page):
    require(page[:4] == b"ZDT1")
    return b"ZDP1" + page[4:]


def ordinals(key, n):
    # Spread the hits over the entire domain. No full row-group map.
    span = GROUPS // n
    values = np.arange(n, dtype="<u8") * span + (key % span)
    values[0] = 0
    if n > 1:
        values[-1] = GROUPS - 1
    return values.tobytes()


def small(folder):
    # Check 64-bit group numbers above the model as well. A wrong field,
    # reordered/duplicate ID or overflow must fail before any output.
    groups = (1 << 33) + 13
    key = -(1 << 62)
    ids = [0, 1 << 32, groups - 1]
    offset = DIR + LEAF
    root = header(pack_page(1, 0, 0, 64, 1, directory([(key, key, DIR, DIR)])))
    leaf = header(pack_page(0, DIR, DIR, 64, 1, struct.pack("<qQ", key, offset)))
    record = struct.pack("<qQQQ3Q", key, PIN, groups, len(ids), *ids)
    raw = root + leaf + record
    (folder / "large.zdp").write_bytes(raw)
    (folder / "large.req").write_bytes(struct.pack("<qQQ", key, PIN, groups))
    (folder / "large.out").write_bytes(record[24:])
    for name, where, v in [
        ("pin", offset + 8, 1),
        ("key", offset, 1),
        ("groups", offset + 16, 123),
        ("empty", offset + 24, 0),
        ("too_many", offset + 24, HOT + 1),
        ("outside", offset + 48, groups),
        ("duplicate", offset + 40, 0),
        ("descending", offset + 48, 1),
        ("alignment", DIR + 72, offset + 1),
        ("high_bit", DIR + 72, 1 << 63),
    ]:
        case = bytearray(raw)
        struct.pack_into("<Q", case, where, v)
        (folder / (name + ".bad")).write_bytes(case)
    (folder / "partial.bad").write_bytes(raw[:-1])
    # A duplicate spanning the first two chunks is easy to miss in a loop.
    split = struct.pack("<qQQQ", key, PIN, groups, 1025)
    split += np.arange(1024, dtype="<u8").tobytes() + struct.pack("<Q", 1023)
    (folder / "boundary.bad").write_bytes(root + leaf + split)


def main():
    folder = WORK / "post"
    folder.mkdir(exist_ok=True)
    small(folder)
    base = WORK / "depth" / "depth4.zdt"
    buf = bytearray(base.read_bytes())
    end = len(buf)
    pos = 0
    counts = {}
    # Keep every physical address and generation as in the bitmap test.
    # Populate all 67 lists on each of the 1,024 materialized leaves.
    while pos < end:
        rank, _, count = struct.unpack_from("<3Q", buf, pos + 32)
        require(buf[pos : pos + 4] == b"ZDT1")
        buf[pos : pos + 4] = b"ZDP1"
        if not rank:
            for j in range(count):
                at = pos + 64 + 16 * j
                (k,) = struct.unpack_from("<q", buf, at)
                n = SPECIAL.get(k, 30)
                require(k not in counts)
                counts[k] = n
                require(len(buf) % 64 == 0)
                struct.pack_into("<Q", buf, at + 8, len(buf))
                buf.extend(struct.pack("<qQQQ", k, PIN, GROUPS, n))
                buf.extend(ordinals(k, n))
                buf.extend(bytes((-len(buf)) % 64))
        pos += DIR if rank else LEAF
    require(set(SPECIAL) <= counts.keys() and pos == end)
    (folder / "depth.zdp").write_bytes(buf)
    checks = hits = values = 0
    with (folder / "depth.req").open("wb") as q, (folder / "depth.out").open("wb") as reply:
        for k, v in struct.iter_unpack("<qQ", base.with_suffix(".req").read_bytes()):
            require(v == PIN)
            q.write(struct.pack("<qQQ", k, v, GROUPS))
            n = counts.get(k, 0)
            checks += 1
            reply.write(struct.pack("<Q", n))
            if n:
                # Independent scalar oracle for every selected ordinal.
                width = GROUPS // n
                expected = [i * width + k % width for i in range(n)]
                expected[0] = 0
                if n > 1:
                    expected[-1] = GROUPS - 1
                reply.write(struct.pack(f"<{n}Q", *expected))
                hits += 1
                values += n
    require(hits == 3072 and checks == 4101)
    output = dict(
        groups=GROUPS,
        physical_bytes=len(buf),
        list_count=len(counts),
        probes=checks,
        returned_ids=values,
        matched=hits,
        ordinary=30,
        counts=sorted(SPECIAL.values()),
        max_ordinal=GROUPS - 1,
        boundary_ordinal=(1 << 33) + 12,
        bad=len(list(folder.glob("*.bad"))),
        max_list_bytes=8 * HOT,
    )
    (WORK / "postings.json").write_text(json.dumps(output, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    main()
