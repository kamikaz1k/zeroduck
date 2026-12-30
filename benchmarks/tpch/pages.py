"""Generate verified test pages. The real query walk runs inside both ZeroLang images."""

import json
import random
import struct

import numpy as np

from fixtures import WORK, SEED, LO, HI, require, digest

BRANCH = 512
DIR, LEAF = 64 + 64 * BRANCH, 64 + 16 * BRANCH
MAGIC, PIN = int.from_bytes(b"ZDT1", "little"), 2**40 + 139
PAIR = np.dtype([("key", "<i8"), ("mask", "<u8")])
PAGES = (16_346_388_115_568 + 2047) // 2048
PAGE_STRIDE = 7392  # Only for logical addressing in the scale fixture.
KEYS = 68  # ~30 postings per key in the planning model.


def pack_page(level, off, logical, width, count, data, pin=PIN):
    require(1 <= count <= BRANCH and 1 <= width <= 64 and 0 <= level <= 4)
    require(len(data) == count * (64 if level else 16))
    head = struct.pack("<8Q", MAGIC, pin, off, logical, level, width, count, 0)
    return (head + data).ljust(DIR if level else LEAF, b"\0")


def directory(entries):
    return b"".join(struct.pack("<qqQQ32x", hi, lo, here, tag) for lo, hi, here, tag in entries)


def complete(path, pairs, width, pin=PIN):
    """A complete local pack for up to 64 file occurrences, not a global posting format."""
    require(len(pairs) and pairs.dtype == PAIR and 1 <= width <= 64)
    require(np.all(pairs["key"][1:] > pairs["key"][:-1]))
    require(np.all(pairs["mask"] != 0) and int(pairs["mask"].max()) < 1 << width)
    chunks = [pairs[i : i + BRANCH] for i in range(0, len(pairs), BRANCH)]
    sizes = [len(chunks)]
    while len(sizes) < 2 or sizes[-1] > 1:
        sizes.append((sizes[-1] + BRANCH - 1) // BRANCH)
    levels = len(sizes) - 1
    require(levels <= 4)
    offset = sum(sizes[1:]) * DIR
    with path.open("wb") as f:
        current = []
        for group in chunks:
            current.append((int(group[0][0]), int(group[-1][0]), offset, offset))
            f.seek(offset)
            f.write(pack_page(0, offset, offset, width, len(group), group.tobytes(), pin))
            offset += LEAF
        for level in range(1, levels + 1):
            offset = sum(sizes[level + 1 :]) * DIR
            prev, current = current, []
            for i in range(0, len(prev), BRANCH):
                block = prev[i : i + BRANCH]
                current.append((block[0][0], block[-1][1], offset, offset))
                f.seek(offset)
                f.write(pack_page(level, offset, offset, width, len(block), directory(block), pin))
                offset += DIR
    audit(path, pairs, width, pin)
    return dict(
        bytes=path.stat().st_size,
        directories=levels,
        leaves=len(chunks),
        full_path_bytes=DIR * levels + LEAF,
        digest=digest(path),
    )


def audit(path, expected, width, pin=PIN):
    """Reconstruct the entire sorted relation before trusting any negative lookup."""
    raw = path.read_bytes()
    populated, pages = [], set()

    def visit(address, level):
        require(address not in pages and address % 64 == 0)
        pages.add(address)
        ident, version, base, tag, depth, files, n, spare = struct.unpack_from("<8Q", raw, address)
        require(
            (ident, version, base, tag, depth, files, spare)
            == (MAGIC, pin, address, address, level, width, 0)
        )
        require(0 < n <= BRANCH and 0 <= level <= 4)
        size, stride = (DIR, 64) if level else (LEAF, 16)
        offset = address + 64
        require(address + size <= len(raw))
        require(not any(raw[offset + n * stride : address + size]))
        if level == 0:
            leaf = np.frombuffer(raw, PAIR, n, offset)
            populated.append(leaf)
            return int(leaf[0][0]), int(leaf[-1][0])
        start = end = None
        for i in range(n):
            hi, lo, child, tag = struct.unpack_from("<qqQQ", raw, offset + i * stride)
            require(tag == child and child > address and lo <= hi and (end is None or end < lo))
            require(not any(raw[offset + i * stride + 32 : offset + (i + 1) * stride]))
            require(visit(child, level - 1) == (lo, hi))
            if start is None:
                start = lo
            end = hi
        return start, end

    (depth,) = struct.unpack_from("<Q", raw, 32)
    require(1 <= depth <= 4)
    visit(0, depth)
    require(DIR * (len(pages) - len(populated)) + LEAF * len(populated) == len(raw))
    require(
        np.array_equal(np.concatenate(populated), expected), "packed index differs from full extraction"
    )


def answers(path, queries, replies):
    require(len(queries) == len(replies))
    path.with_suffix(".req").write_bytes(b"".join(struct.pack("<qQ", key, pin) for key, pin in queries))
    path.with_suffix(".out").write_bytes(b"".join(struct.pack("<4Q", *row) for row in replies))


def synthetic(folder, name, leaves, samples=1024):
    """Write only touched subtrees. Every unsampled pointer fails with a short read."""
    rng = random.Random(SEED + leaves)
    ids = {0, leaves - 1, leaves // 2}
    for factor in (512, 512**2, 512**3, 2**32):
        ids.update(i for i in (factor - 1, factor, factor + 1) if i < leaves)
    while len(ids) < min(samples, leaves):
        ids.add(rng.randrange(leaves))
    require(1 <= len(ids) <= samples)
    levels = [leaves]
    while len(levels) == 1 or levels[-1] > 1:
        levels.append((levels[-1] + BRANCH - 1) // BRANCH)
    depth = len(levels) - 1
    require(1 <= depth <= 4)
    active = [sorted({i // BRANCH**rank for i in ids}) for rank in range(depth + 1)]
    address = {}
    cursor = 0
    for rank in range(depth, -1, -1):
        for number in active[rank]:
            address[rank, number] = cursor
            cursor += DIR if rank else LEAF

    def tag(rank, number):
        # Absolute logical byte offsets identify pages in the modeled layout.
        if rank == depth:
            return 0
        if rank:
            return (sum(levels[rank + 1 :]) + number) * DIR
        return sum(levels[1:]) * DIR + number * PAGE_STRIDE

    def payload(i, slot):
        return 1 << ((i * 7 + slot * 3) % 64)

    path = folder / (name + ".zdt")
    with path.open("wb") as f:
        for rank in range(depth, -1, -1):
            for i in active[rank]:
                here = address[rank, i]
                require(f.tell() == here)
                if rank == 0:
                    records = [(KEYS * i + j + 1, payload(i, j)) for j in range(KEYS) if j != 9]
                    body = b"".join(struct.pack("<qQ", k, m) for k, m in records)
                else:
                    records = []
                    span = BRANCH ** (rank - 1)
                    for child in range(i * BRANCH, min(levels[rank - 1], (i + 1) * BRANCH)):
                        low = child * span * KEYS + 1
                        high = min((child + 1) * span, leaves) * KEYS
                        off = address.get((rank - 1, child), cursor + 64)
                        records.append((low, high, off, tag(rank - 1, child)))
                    body = directory(records)
                f.write(pack_page(rank, here, tag(rank, i), 64, len(records), body))
    require(cursor == path.stat().st_size)
    # Send the left edge, right edge, one interior hit and an interior miss
    # per leaf. Expected destinations follow the source ordinal, not the tree.
    trials = [(i, j) for i in sorted(ids) for j in (0, 67, 25, 9)]
    rng.shuffle(trials)
    queries, results = [], []
    for i, j in trials:
        queries.append((i * KEYS + j + 1, PIN))
        results.append((payload(i, j) if j != 9 else 0, depth + 1, address[0, i], tag(0, i)))
    for k in [LO, -1, 0, leaves * KEYS + 1, HI]:
        queries.append((k, PIN))
        results.append((0, 1, 0, 0))
    answers(path, queries, results)
    return dict(
        leaves=leaves,
        levels=depth,
        real_leaves=len(ids),
        populated_pages=len(address),
        sampled_bytes=cursor,
        largest_tag=tag(0, leaves - 1),
        checks=len(results),
        hits=3 * len(ids),
        misses=len(ids) + 5,
        directory_bytes=DIR,
        leaf_bytes=LEAF,
        first_read_bytes=depth * DIR + LEAF,
        upper_two_bytes=sum(levels[-2:]) * DIR if depth >= 2 else DIR,
        with_upper_two_bytes=max(depth - 2, 0) * DIR + LEAF,
    )


def errors(folder):
    """Sparse seeks, split frames, and failures. All offsets are relative to this test directory."""
    folder.mkdir(exist_ok=True)
    addr = (1 << 32) + DIR
    remote = 59_000_000_000_000
    record = struct.pack("<qQ", 15, 1)
    leaf = pack_page(0, addr, remote, 1, 1, record)
    root = pack_page(1, 0, 0, 1, 1, directory([(15, 15, addr, remote)]))
    (folder / "root").write_bytes(root)
    (folder / "leaf").write_bytes(leaf)
    answers(folder / "high.zdt", [(15, PIN)], [(1, 2, addr, remote)])
    full = pack_page(1, 0, 0, 1, 1, directory([(15, 15, DIR, remote)])) + pack_page(
        0, DIR, remote, 1, 1, record
    )
    (folder / "ok").write_bytes(full)
    for name, offset, value in [
        ("magic", 0, 0),
        ("wrong_generation", 8, PIN + 1),
        ("root_depth", 32, 5),
        ("root_zero", 32, 0),
        ("width", 40, 65),
        ("entries", 48, 513),
        ("empty", 48, 0),
        ("reserved", 56, 1),
        ("range", 72, 16),
        ("loop", 80, 0),
        ("misaligned", 80, DIR + 1),
        ("negative", 80, 2**63),
        ("foreign_tag", 88, remote + 1),
        ("child_generation", DIR + 8, PIN + 1),
        ("wrong_address", DIR + 16, DIR + 64),
        ("wrong_depth", DIR + 32, 1),
        ("wrong_width", DIR + 40, 2),
        ("zero_mask", DIR + 72, 0),
        ("overflow_mask", DIR + 72, 2),
    ]:
        data = bytearray(full)
        struct.pack_into("<Q", data, offset, value)
        (folder / (name + ".bad")).write_bytes(data)
    (folder / "short_root.bad").write_bytes(full[: DIR - 1])
    (folder / "short_leaf.bad").write_bytes(full[:-1])
    (folder / "unbuilt.req").write_bytes(struct.pack("<qQ", KEYS + 1, PIN))
    (folder / "stale.req").write_bytes(struct.pack("<qQ", 15, PIN - 1))
    (folder / "zero.req").write_bytes(struct.pack("<qQ", 15, 0))
    (folder / "torn.req").write_bytes(struct.pack("<qQ", 15, PIN)[:-1])


def main():
    real = {}
    trace = json.loads((WORK / "input.json").read_text())
    for name, info in trace.items():
        source = WORK / name
        pairs = np.fromfile(source / "records", PAIR)
        pin = int.from_bytes(b"sf1-v001" if name == "sf1" else b"wide0001", "little")
        real[name] = complete(source / "index.zdt", pairs, info["files"], pin)
        # Include every SF1 and widened key. Check the file selection for
        # each against the independent full decode. Check the exact read
        # count and destination as well to expose accidental full scans.
        n = len(pairs)
        req = np.empty(n, dtype=[("key", "<i8"), ("pin", "<u8")])
        req["key"], req["pin"] = pairs["key"], pin
        expect = np.empty((n, 4), dtype="<u8")
        expect[:, 0], expect[:, 1] = pairs["mask"], 1 + real[name]["directories"]
        base = real[name]["bytes"] - LEAF * real[name]["leaves"]
        expect[:, 2] = expect[:, 3] = base + (np.arange(n) // BRANCH) * LEAF
        req.tofile(source / "full.req")
        expect.tofile(source / "full.out")
    folder = WORK / "depth"
    folder.mkdir(exist_ok=True)
    sparse = [
        synthetic(folder, f"depth{i}", n) for i, n in enumerate([512, 262144, 134217728, PAGES], 1)
    ]
    errors(WORK / "errors")
    report = dict(actual=real, synthetic=sparse, rejected=len(list((WORK / "errors").glob("*.bad"))) + 3)
    (WORK / "pages.json").write_text(json.dumps(report, indent=2) + "\n")
    for row in sparse:
        print(
            row["levels"],
            "directory levels",
            row["checks"],
            "probes",
            row["sampled_bytes"],
            "bytes",
            flush=True,
        )


if __name__ == "__main__":
    main()
