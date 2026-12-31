"""Make a private local Iceberg v2 lake with distinct physical Parquet files.

The expected inventory is derived from emitted bytes before Iceberg
registration. The publisher never reads this oracle. Limit setup batches
and check free space before starting each commit.
"""

import argparse
import shutil
import sqlite3
from hashlib import sha256
from pathlib import Path
from time import monotonic

import pyarrow as pa
import pyarrow.parquet as pq
from ice_catalog import SCHEMA as TABLE_SCHEMA
from pyiceberg.catalog.sql import SqlCatalog
from r2_pages import check

SCHEMA = pa.schema(
    [
        f.with_metadata({"PARQUET:field_id": str(i)})
        for i, f in enumerate(TABLE_SCHEMA, 1)
    ]
)
TABLE = "stream.cells"
MILESTONES = (4095, 4096, 4097, 4098, 40970, 40971, 409700, 409701)


def catalog(root):
    return SqlCatalog(
        "pub", uri="sqlite:///" + str(root / "catalog.sqlite"), warehouse=root.as_uri()
    )


def physical(i, *, dictionary=True):
    # One common feature and a unique negative key, with signed cell IDs.
    table = pa.table([[i, -i], [7, -i], [1, i]], schema=SCHEMA)
    f = pa.BufferOutputStream()
    pq.write_table(
        table,
        f,
        compression="snappy",
        use_dictionary=dictionary,
        data_page_version="1.0",
        store_schema=False,
    )
    return f.getvalue().to_pybytes()


def path_for(root, h):
    return root / "data" / h[:2] / (h + ".parquet")


def make(root, n, *, steps=MILESTONES, batch=4097):
    root = root.resolve()
    root.mkdir(parents=True, exist_ok=False)
    for i in range(256):
        (root / "data" / f"{i:02x}").mkdir(parents=True)
    c = catalog(root)
    c.create_namespace("stream")
    t = c.create_table(TABLE, schema=SCHEMA, properties={"format-version": "2"})
    with sqlite3.connect(root / "expected.sqlite") as db:
        db.executescript("""
            PRAGMA cache_size=-4096;
            CREATE TABLE source(i INTEGER PRIMARY KEY,h TEXT NOT NULL UNIQUE,size INTEGER NOT NULL);
            CREATE TABLE steps(n INTEGER PRIMARY KEY,snap INTEGER UNIQUE,seq INTEGER UNIQUE);
        """)
        pos = 0
        start = monotonic()
        for goal in sorted({n, *(k for k in steps if k <= n)}):
            while pos < goal:
                check(
                    shutil.disk_usage(root).free >= 36 * (1 << 30),
                    "fixture disk reserve",
                )
                files = []
                end = min(goal, pos + batch)
                for i in range(pos + 1, end + 1):
                    data = physical(i)
                    h = sha256(data).hexdigest()
                    db.execute("INSERT INTO source VALUES(?,?,?)", (i, h, len(data)))
                    path = path_for(root, h)
                    with path.open("xb") as f:
                        check(f.write(data) == len(data), "short fixture write")
                    files.append(path.as_uri())
                # A fresh directory, exclusive creates and the UNIQUE key
                # establish uniqueness independently of the table scan.
                t.add_files(files, check_duplicate_files=False)
                snap = t.current_snapshot()
                check(int(snap.summary["total-data-files"]) == end, "catalog size")
                db.execute(
                    "INSERT INTO steps VALUES(?,?,?)",
                    (end, snap.snapshot_id, snap.sequence_number),
                )
                db.commit()
                pos = end
                print(
                    "Committed",
                    pos,
                    snap.sequence_number,
                    round(monotonic() - start, 2),
                    "seconds",
                    flush=True,
                )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("--files", type=int, default=4098, choices=MILESTONES)
    a = p.parse_args()
    make(a.root, a.files)
