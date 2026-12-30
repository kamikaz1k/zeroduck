"""Generate pinned three-column fixtures and independent original-file DuckDB answers."""

import argparse
import json
import random
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from cases import Case
from oracle import reference
from r2_pages import (
    SPAN,
    Local,
    build_tree,
    check,
    digest,
    encode,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
    write_ticket,
)

SCHEMA = pa.schema(
    [
        pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
        for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
    ]
)
QUERIES = {
    "winner": Case(7, True, 1).sql,
    "complete": Case(7, True).sql,
    "null-keys": Case(8, True).sql,
    "empty": Case(123, True).sql,
    "missing": Case(123, False).sql,
    "sum": Case(7, False).sql,
    "nullable": Case(9, False).sql,
    "all-null": Case(8, False).sql,
    "sum-only": "SELECT SUM(value_count) FROM t WHERE feature_id=9",
    "count-only": "SELECT COUNT(*) FROM t WHERE feature_id=7",
    "limits": Case(-2147483648, True, 3).sql,
    "high": Case(10, True, 10).sql,
}
SEED = 17731


def tables(version):
    rng = random.Random(SEED)
    for i in range(12):
        # 42 is runner-up on each file and the winner globally. Pin 2
        # changes file 0. File 11 is the same object as file 10.
        j = min(i, 10)
        if i != 11:
            groups = [
                [(j, 7, -3)] * (5 + j % 2) + [(42, 7, 1)] * 4,
                [(None, 8, None), (None, 8, None), (None, None, 44)],
                [
                    (-(1 << 31), -(1 << 31), 10),
                    ((1 << 31) - 1, -(1 << 31), 1),
                    (None, -(1 << 31), 9),
                    (0, 0, j),
                ],
                [
                    (rng.randint(-4, 5), 9, rng.choice((None, -1000000, -2, 0, 5)))
                    for _ in range(1 + i * 11)
                ],
            ]
            if i == 0:
                groups.append([(k, 10, k) for k in range(9201)])
                if version == 2:
                    groups[0].extend([(11, 7, 8)] * 200)
        yield groups


def snapshot(folder, version, *, sink=None):
    folder.mkdir(parents=True)
    (folder / "data").mkdir()
    store = sink if sink is not None else Local(folder / "objects", folder / "data")
    files, paths, forced = [], [], []
    hits = defaultdict(int)
    nrows = total = slots = 0
    for i, groups in enumerate(tables(version)):
        sink = pa.BufferOutputStream()
        with pq.ParquetWriter(
            sink,
            SCHEMA,
            compression="snappy",
            store_schema=False,
            use_dictionary=bool(min(i, 10) % 2),
            data_page_version="1.0",
        ) as w:
            for rows in groups:
                w.write_table(pa.table(list(map(list, zip(*rows))), schema=SCHEMA))
        raw = sink.getvalue().to_pybytes()
        obj = store.put(raw, "data")
        paths.append(str(store.data / obj.sha))
        tail = raw[-8 - int.from_bytes(raw[-8:-4], "little") :]
        f = pq.ParquetFile(pa.BufferReader(raw))
        spans = bytearray()
        must = 0
        for j, rows in enumerate(groups):
            group = f.metadata.row_group(j)
            cols = [group.column(k) for k in range(3)]
            lo = cols[0].dictionary_page_offset or cols[0].data_page_offset
            hi = (cols[2].dictionary_page_offset or cols[2].data_page_offset) + cols[
                2
            ].total_compressed_size
            spans.extend(SPAN.pack(lo, hi, len(rows), sha256(raw[lo:hi]).digest()))
            # The only occurrence of key 10 is unindexed. The other gaps
            # force mandatory and covered groups to coexist in a file.
            if j == 4 or (i == 3 and j == 0) or (i == 8 and j == 3):
                must |= 1 << j
            else:
                for _, key, _ in rows:
                    if key is not None:
                        hits[key, i] |= 1 << j
            nrows += len(rows)
            slots += 1
        if must:
            forced.append((0, i, must))
        files.append(file_record(obj, tail, spans))
        total += len(raw)
    check(len(set(paths)) == len(paths) - 1, "duplicate occurrence missing")
    meta = {
        "files": len(paths),
        "groups": slots,
        "rows": nrows,
        "size": total,
        "source": digest(b"".join(files)),
        "identity": {
            "uuid": "7991fdfe-28da-4e94-b893-db1255b66012",
            "sequence": version,
            "snapshot": str(version),
            "field": 2,
            "manifest": digest(encode([SEED, version])),
        },
    }
    inventory = build_tree(store, "file", file_leaves(files, cap=2), fan=2)
    posts = build_tree(
        store, "post", posting_leaves((k, i, mask) for (k, i), mask in sorted(hits.items()))
    )
    scan = build_tree(store, "post", posting_leaves(forced))
    pin = seal(store, meta, inventory, posts, scan)
    pin["mode"] = store.mode
    if store.mode == "R2":
        pin["run"] = store.run
    write_ticket(folder / "pin", pin)

    # This original ordered file list predates the index. Never enumerate
    # the index to decide what the oracle should read.
    with duckdb.connect(config={"threads": 1}) as db:
        db.from_parquet(paths).create_view("t")
        check(db.execute("SELECT count(*) FROM t").fetchone()[0] == nrows, "oracle inventory")
        cases = {name: {"sql": sql, "answer": reference(db, sql)} for name, sql in QUERIES.items()}
    write_ticket(
        folder / "reference.json",
        {"duckdb": duckdb.__version__, "rows": nrows, "files": len(files), "cases": cases},
    )
    check(
        cases["winner"]["answer"]["preview"] == ("42,48\n" if version == 1 else "11,200\n"),
        "global ranking fixture changed",
    )
    print(
        json.dumps({"snapshot": version, "files": len(files), "rows": nrows, "oracle": len(cases)}),
        flush=True,
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    dest = parser.parse_args().out
    snapshot(dest / "first", 1)
    snapshot(dest / "second", 2)
    # A byte group must fail binding even when the feature predicate is valid.
    text = pa.table(
        {
            "cell_id": ["alpha", "beta"],
            "feature_id": pa.array([7, 7], pa.int32()),
            "value_count": pa.array([1, 3], pa.int32()),
        }
    )
    pq.write_table(text, dest / "strings.parquet", store_schema=False, compression="snappy")
