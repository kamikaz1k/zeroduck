"""Exercise both file churn and high group cardinality without any aliases.

Each physical file adds 256 unique cells plus one vote for a repeated key.
A second feature in the same row group must be rejected by the SQL reader.
This is a synthetic test of the physical file tree, independent of Iceberg.
"""

import argparse
import secrets
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from itertools import zip_longest
from pathlib import Path
from tempfile import TemporaryDirectory
from time import monotonic

from cases import CASES
from r2_pages import (
    SPAN,
    Directory,
    Local,
    build_tree,
    check,
    chunks,
    digest,
    file_leaves,
    file_record,
    posting_leaves,
    seal,
    write_ticket,
)
from r2_stream_store import binding

WIDTH = 256
CASE = CASES["full-output"]


def expected(n, width=WIDTH):
    # One common winner, followed by the unique keys in ascending order.
    h = sha256()
    size = 0
    for i in range(-1, n * width):
        row = f"{i},{n if i == -1 else 1}\n".encode()
        h.update(row)
        size += len(row)
    return dict(sha=h.hexdigest(), rows=n * width + 1, bytes=size, preview=None)


def build(wire, folder, n, *, width=WIDTH):
    import duckdb
    import pyarrow as pa
    import pyarrow.parquet as pq
    from oracle import reference

    schema = pa.schema(
        [
            pa.field(name, pa.int32(), metadata={"PARQUET:field_id": str(i)})
            for i, name in enumerate(("cell_id", "feature_id", "value_count"), 1)
        ]
    )
    start = monotonic()

    def make(i):
        buf = pa.BufferOutputStream()
        table = pa.table(
            [
                [-1, *range(i * width, (i + 1) * width), -2],
                [CASE.key] * (width + 1) + [0],
                [i] * (width + 2),
            ],
            schema=schema,
        )
        pq.write_table(
            table,
            buf,
            compression="snappy",
            use_dictionary=bool(i % 2),
            store_schema=False,
            data_page_version="1.0",
        )
        data = buf.getvalue().to_pybytes()
        pf = pq.ParquetFile(pa.BufferReader(data))
        check(
            pf.num_row_groups == 1 and pf.read_row_group(0, use_threads=False).equals(table),
            "generated rows changed",
        )
        tail = data[-(8 + int.from_bytes(data[-8:-4], "little")) :]
        cols = [pf.metadata.row_group(0).column(j) for j in range(3)]
        offsets = [c.dictionary_page_offset or c.data_page_offset for c in cols]
        a, b = offsets[0], offsets[-1] + cols[-1].total_compressed_size
        spans = SPAN.pack(a, b, table.num_rows, sha256(data[a:b]).digest())
        (local / f"{i}.parquet").write_bytes(data)
        obj = wire.put(data, "data")
        check(wire.span(obj, 0, obj.size, "data") == data, "sample readback")
        return obj, tail, spans

    # The test writer retains a small, fixed fixture for the independent
    # DuckDB scan and publication audit. Neither enters the query process.
    rows = n * (width + 2)
    with TemporaryDirectory(dir=folder) as tmp, ThreadPoolExecutor(max_workers=8) as pool:
        local = Path(tmp)
        files = []
        for batch in chunks(range(n), 32):
            files.extend(pool.map(make, batch))
            if len(files) % 512 == 0 or len(files) == n:
                print(len(files), "unique Parquet files verified", flush=True)
        check(len({f[0].sha for f in files}) == n, "reused physical file")
        with duckdb.connect(config={"threads": 2, "memory_limit": "384MiB"}) as db:
            db.from_parquet(str(local / "*.parquet")).create_view("t")
            check(db.execute("SELECT count(*) FROM t").fetchone()[0] == rows, "missing rows")
            answer = reference(db, CASE.sql)
            check(answer == expected(n, width), "independent high-cardinality result")
    h = sha256()
    for i, (obj, _, _) in enumerate(files):
        h.update(i.to_bytes(8, "little") + bytes.fromhex(obj.sha) + (1).to_bytes(8, "little"))
    source = h.hexdigest()
    identity = dict(
        uuid="f72160a3-78ea-4aa9-826a-e4fa3ecd10bf",
        sequence=1,
        snapshot=str(n),
        field=2,
        manifest=digest(source.encode()),
    )
    meta = dict(
        files=n, rows=rows, groups=n, source=source, identity=identity, size=sum(f[0].size for f in files)
    )
    tree = build_tree(wire, "file", file_leaves(file_record(*r) for r in files))
    hits = ((k, i, 1) for k in (0, CASE.key) for i in range(n))
    posts = build_tree(wire, "post", posting_leaves(hits))
    ticket = seal(wire, meta, tree, posts)
    ticket["mode"] = wire.mode
    d = Directory(wire, ticket)
    check(not d.alias and d.count == n, "invalid physical tree")
    for i, (obj, tail, spans) in enumerate(files):
        check(d.locate(i) == (obj, tail, list(SPAN.iter_unpack(spans))), "incorrect descriptor")
    for key in (0, CASE.key):

        def matches(records):
            return (r for r in records if r[0] <= key <= r[1])

        for actual, want in zip_longest(d.records("hits", matches), ((i, 1) for i in range(n))):
            check(actual == want, "incomplete physical posting")
    out = dict(
        files=n,
        rows=rows,
        groups=n,
        size=meta["size"],
        mode=wire.mode,
        build_verify_s=monotonic() - start,
        audit_index_gets=d.gets,
        audit_index_bytes=d.size,
    )
    if wire.mode == "R2":
        ticket["run"] = wire.w.run
        out.update(publish=wire.w.stats(), http=dict(wire.metrics))
    write_ticket(
        folder / "reference.json",
        dict(
            files=n,
            rows=rows,
            duckdb=duckdb.__version__,
            plan_sha=source,
            cases={"distinct": dict(sql=CASE.sql, answer=answer)},
        ),
    )
    write_ticket(folder / "source.json", out)
    write_ticket(folder / "pin", ticket)
    print("checked", n, "files,", out["size"], "bytes,", answer["rows"], "result rows")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True)
    p.add_argument("--files", type=int, choices=(65, 4097), default=4097)
    p.add_argument("--r2", action="store_true")
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=False)
    if args.r2:
        run = secrets.token_hex(8)
        (args.out / "run").write_text(run)
        with binding(run, publish=True) as wire:
            build(wire, args.out, args.files)
    else:
        build(Local(args.out / "objects"), args.out, args.files)
