"""Unseen sparse keys for scheduling experiments. Unique, physically stored files."""

import random
from collections import defaultdict
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
import pyarrow as pa
import pyarrow.parquet as pq
from design import HOLDS
from fixtures import SCHEMA
from fixtures_lab import Publisher
from lab import LAB
from oracle import reference
from r2_pages import (
    SPAN,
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

N = 97
SEED = 813614


def pieces(i):
    rng = random.Random(SEED + i)
    keysets = [
        (2019, 3001) if i % 3 == 0 else (2019,) if i % 3 == 1 else (3001,),
        (-18,) if i % 7 == 0 else (i + 10000,),
        (125,) if 73 <= i < 96 else (i + 20000,),
        (37,) if i in (11, 21, 44, 65, 83) else (12,) if i == 68 else (i + 30000,),
    ]
    for j, keys in enumerate(keysets):
        n = 200 + i * 13 + (16384 if i % 17 == 0 else 0)
        if j == 1 and i == 49:
            n = 62777
        if j == 2:
            n = 11201
        cells = [
            None if k % 179 == 0 else (i * 12000 + k if j == 2 else rng.randrange(-1500, 1500))
            for k in range(n)
        ]
        features = [keys[k % len(keys)] if k % 11 else None for k in range(n)]
        values = [rng.randrange(-650, 655) if k % 19 else None for k in range(n)]
        yield keys, pa.table([cells, features, values], schema=SCHEMA)


def publish():
    out = LAB / "holdout"
    out.mkdir(exist_ok=True)
    if (out / "ticket").exists():
        return
    sink = Publisher(LAB / "holdout-objects")
    hits = defaultdict(int)
    raw_files = []
    sizes = rows = 0
    with TemporaryDirectory(dir=out) as tmp:
        paths = []
        for i in range(N):
            dest = Path(tmp) / f"s{i}.parquet"
            paths.append(str(dest))
            with pq.ParquetWriter(
                dest,
                SCHEMA,
                compression="snappy",
                store_schema=False,
                use_dictionary=i % 2 == 1,
                data_page_version="1.0",
            ) as writer:
                for j, (keys, part) in enumerate(pieces(i)):
                    writer.write_table(part)
                    for key in keys:
                        hits[key, i] |= 1 << j
                    rows += len(part)
            raw = dest.read_bytes()
            obj = sink.put(raw, "data")
            sizes += len(raw)
            f = pq.ParquetFile(dest)
            check(f.num_row_groups == 4, "row groups")
            tail = raw[-8 - int.from_bytes(raw[-8:-4], "little") :]
            spans = bytearray()
            for j in range(4):
                g = f.metadata.row_group(j)
                c0, c2 = g.column(0), g.column(2)
                lo = c0.dictionary_page_offset or c0.data_page_offset
                hi = (c2.dictionary_page_offset or c2.data_page_offset) + c2.total_compressed_size
                spans.extend(SPAN.pack(lo, hi, g.num_rows, sha256(raw[lo:hi]).digest()))
            raw_files.append(file_record(obj, tail, spans))
        with duckdb.connect(config={"threads": 2, "memory_limit": "384MiB"}) as db:
            db.from_parquet(paths).create_view("t")
            check(db.execute("SELECT count(*) FROM t").fetchone()[0] == rows, "holdout inventory")
            cases = {
                name: {"sql": c.sql, "answer": reference(db, c.sql)} for name, c in HOLDS.items()
            }
    check(len({f[:32] for f in raw_files}) == N, "accidental file reuse")
    meta = {
        "files": N,
        "groups": N * 4,
        "rows": rows,
        "size": sizes,
        "source": digest(b"".join(raw_files)),
        "identity": {
            "uuid": "09366cd5-f92e-4ace-b688-013c51f158ca",
            "sequence": 1,
            "snapshot": "735631",
            "field": 2,
            "manifest": digest(encode([SEED, N])),
        },
    }
    files = build_tree(sink, "file", file_leaves(raw_files, cap=16))
    posts = build_tree(
        sink, "post", posting_leaves((k, i, m) for (k, i), m in sorted(hits.items()))
    )
    ticket = seal(sink, meta, files, posts)
    write_ticket(
        out / "reference.json",
        {"files": N, "rows": rows, "bytes": sizes, "duckdb": duckdb.__version__, "cases": cases},
    )
    write_ticket(out / "ticket", dict(ticket, mode=sink.mode, run=sink.run))
    print("Independent holdout", N, "files", rows, "rows", sizes, "bytes", len(cases), "oracles")


if __name__ == "__main__":
    publish()
