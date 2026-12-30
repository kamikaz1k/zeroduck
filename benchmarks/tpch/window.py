"""Connect real Parquet to sparse IDs in a bounded, pre-admitted file list."""

import json
import struct
import numpy as np
import pyarrow as pa
import pyarrow.parquet as pq

from fixtures import WORK, SF_ROWS, require, digest
from pages import BRANCH, DIR, LEAF, directory, pack_page
from postings import GROUPS, header

N = 1024
K = 200_000
PIN = int.from_bytes(b"win-v001", "little")
MAP_BYTES = 64 + N * 8
OUT = WORK / "window"


def source_files():
    data = pa.concat_tables(
        [
            pq.read_table(path, columns=["l_partkey", "l_extendedprice"])
            for path in sorted((WORK / "sf1").glob("*.parquet"))
        ]
    )
    require(len(data) == SF_ROWS)
    pairs = []
    total = 0
    # The ID inputs are the actual contents of each rewritten two-column file.
    for slot in range(N):
        begin, end = slot * SF_ROWS // N, (slot + 1) * SF_ROWS // N
        piece = data.slice(begin, end - begin)
        path = OUT / f"{slot:04d}.parquet"
        pq.write_table(
            piece, path, use_dictionary=False, compression="snappy", store_decimal_as_integer=True
        )
        restored = pq.read_table(path)
        require(restored.equals(piece), path)
        total += path.stat().st_size
        keys = np.unique(restored["l_partkey"].combine_chunks().to_numpy())
        pairs.append(keys * N + slot)
    records = np.sort(np.concatenate(pairs))
    require(records[0] >= N and records[-1] < (K + 1) * N)
    return data, total, records


def mapping(domain, ids):
    return struct.pack("<4Q", PIN, domain, N, 0) + ids.tobytes() + bytes(32)


def page(level, offset, n, body):
    return header(pack_page(level, offset, offset, 64, n, body, PIN))


def pack(records, ids):
    # Use reduced directory fanout to force all four directory levels
    # against actual SF1 answers. The sparse scale fixture uses fanout 512.
    sizes = [(K + BRANCH - 1) // BRANCH]
    while sizes[-1] > 1:
        sizes.append((sizes[-1] + 4) // 5)
    require(len(sizes) == 5)
    offsets = {}
    end = 0
    for rank in range(4, -1, -1):
        offsets[rank] = end
        end += sizes[rank] * (DIR if rank else LEAF)
        if rank == 4:
            end += MAP_BYTES
    locations = np.searchsorted(records, np.arange(1, K + 2) * N)
    require(np.all(np.diff(locations) > 0))
    with (OUT / "index.zdp").open("wb") as f:
        f.seek(DIR)
        f.write(mapping(GROUPS, ids))
        f.seek(end)
        entries = []
        for i in range(K):
            start, stop = locations[i : i + 2]
            group_ids = ids[records[start:stop] % N]
            entries.append((i + 1, f.tell()))
            f.write(struct.pack("<qQQQ", i + 1, PIN, GROUPS, len(group_ids)))
            f.write(group_ids.tobytes())
            f.write(bytes(-f.tell() % 64))
        for rank in range(5):
            upper = []
            stride = 5 if rank else BRANCH
            for i in range(sizes[rank]):
                chunk = entries[i * stride : (i + 1) * stride]
                where = offsets[rank] + i * (DIR if rank else LEAF)
                if rank:
                    body = directory(chunk)
                    low, high = chunk[0][0], chunk[-1][1]
                else:
                    body = b"".join(struct.pack("<qQ", *e) for e in chunk)
                    low, high = chunk[0][0], chunk[-1][0]
                f.seek(where)
                f.write(page(rank, where, len(chunk), body))
                upper.append((low, high, where, where))
            entries = upper
        require(entries == [(1, K, 0, 0)])
    return sizes


def controls(selected):
    # A superset is safe. Force the full 8 KiB list with high IDs, then
    # damage a known selective list to make scan fallback observable.
    domain = (1 << 33) + 13
    ids = np.arange(N, dtype="<u8") * (domain - 1) // (N - 1)
    leaf = DIR + MAP_BYTES
    start = leaf + LEAF
    raw = (
        page(1, 0, 1, directory([(15, 15, leaf, leaf)]))
        + mapping(domain, ids)
        + page(0, leaf, 1, struct.pack("<qQ", 15, start))
        + struct.pack("<qQQQ", 15, PIN, domain, N)
        + ids.tobytes()
    )
    (OUT / "all.zdp").write_bytes(raw)
    raw = raw[: start + 24] + struct.pack("<Q", len(selected)) + ids[selected].tobytes()
    (OUT / "narrow.zdp").write_bytes(raw)
    cases = [
        ("pin", DIR, 0),
        ("domain", DIR + 8, 0),
        ("width", DIR + 16, N - 1),
        ("reserved", DIR + 24, 1),
        ("duplicate", DIR + 40, 0),
        ("bound", DIR + 32 + 8 * (N - 1), domain),
        ("id", start, 1),
        ("version", start + 8, 1),
        ("limit", start + 16, domain - 1),
        ("too_many", start + 24, N + 1),
        ("empty", start + 24, 0),
        ("repeated", start + 40, int(ids[selected[0]])),
        ("unknown", start + 40, 1),
        ("late", len(raw) - 8, domain),
    ]
    for name, offset, value in cases:
        broken = bytearray(raw)
        struct.pack_into("<Q", broken, offset, value)
        (OUT / (name + ".bad")).write_bytes(broken)
    (OUT / "short.bad").write_bytes(raw[:-1])
    (OUT / "shortmap.bad").write_bytes(raw[: DIR + 33])
    # A short nonempty list that covers only the first candidate. This list
    # is deliberately inconsistent with the data. Use only with a stale pin.
    (OUT / "untrusted.old").write_bytes(raw[: start + 24] + struct.pack("<QQ", 1, 0))
    return len(cases) + 2


def main():
    OUT.mkdir(exist_ok=True)
    data, size, records = source_files()
    ids = np.arange(N, dtype="<u8") * (GROUPS - 1) // (N - 1)
    require(ids[0] == 0 and ids[-1] == GROUPS - 1 and np.all(np.diff(ids) > 0))
    levels = pack(records, ids)
    # Independent oracle from the original rows, without reading the new
    # files, the directory, or the builder's key/group pairs.
    keys = data["l_partkey"].combine_chunks().to_numpy()
    slots = ((np.arange(SF_ROWS) + 1) * N - 1) // SF_ROWS
    expected = np.unique(keys * N + slots)
    require(np.array_equal(expected, records))
    stops = np.searchsorted(expected, np.arange(1, K + 2) * N)
    with (OUT / "all.req").open("wb") as q, (OUT / "all.out").open("wb") as reply:
        for i in range(K):
            selected = ids[expected[stops[i] : stops[i + 1]] % N]
            q.write(struct.pack("<qQQ", i + 1, PIN, GROUPS))
            reply.write(struct.pack("<Q", len(selected)) + selected.tobytes())
        q.write(struct.pack("<qQQ", K + 1, PIN, GROUPS))
        reply.write(struct.pack("<Q", 0))
    queries = []
    with (OUT / "cases.tsv").open("w") as f:
        for t in json.loads((WORK / "input.json").read_text())["sf1"]["trials"]:
            key = t["key"]
            choices = np.unique(slots[keys == key])
            require(int(np.sum(keys == key)) == t["count"])
            print(key, format(len(choices), "x"), t["count"], t["total"], sep="\t", file=f)
            queries.append(dict(key=key, files=len(choices), count=t["count"], total=t["total"]))
    selected, amounts = np.unique(slots[keys == 15], return_counts=True)
    require(1 not in selected and 0 not in selected)
    invalid = controls(selected)
    report = dict(
        files=N,
        rows=SF_ROWS,
        parquet_bytes=size,
        domain=GROUPS,
        memberships=len(records),
        keys=K,
        raw_checks=K + 1,
        levels=levels,
        index_bytes=(OUT / "index.zdp").stat().st_size,
        sha256=digest(OUT / "index.zdp"),
        bad=invalid,
        trials=queries,
        part_15=list(zip(selected.tolist(), amounts.tolist())),
    )
    (WORK / "window.json").write_text(json.dumps(report, indent=2) + "\n")
    print(report)


if __name__ == "__main__":
    main()
