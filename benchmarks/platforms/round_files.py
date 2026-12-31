"""Independent, untimed DuckDB check of every original two-row source file.

This code runs only against the local synthetic fixture, never the index,
object service or query workers. Reject a changed row even if the final
distinct count would have been unchanged.
"""

import argparse
import sqlite3
from collections import Counter
from contextlib import closing
from hashlib import sha256
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from oracle import reference
from r2_pages import check, hexword, write_ticket

INVENTORY = Path(".build/iceflow/inventory")
BATCH = 512
SIZES = (4097, 40970, 409700)
SQL = "SELECT COUNT(DISTINCT cell_id) FROM t WHERE feature_id=7"


def batch(db, rows, root, fingerprint, first):
    paths = []
    expected = Counter()
    size = 0
    for seq, (i, sha, n) in enumerate(rows, first):
        check(i == seq and 0 < n < 4096, "file sequence or length changed")
        name = hexword(sha)
        path = root / "data" / name[:2] / (name + ".parquet")
        data = path.read_bytes()
        check(len(data) == n and sha256(data).hexdigest() == sha, "file digest changed")
        fingerprint.update(bytes.fromhex(sha))
        paths.append(str(path))
        expected[str(path), i, 7, 1] += 1
        expected[str(path), -i, -i, i] += 1
        size += n
    db.execute(
        "CREATE OR REPLACE TEMP TABLE physical AS SELECT filename,cell_id,feature_id,value_count "
        "FROM read_parquet(?,filename=true)",
        [paths],
    )
    check(
        db.execute("SELECT count(*) FROM physical").fetchone()[0] == 2 * len(paths),
        "wrong row count",
    )
    actual = Counter(db.execute("SELECT * FROM physical").fetchall())
    check(actual == expected, "wrong data, duplicate, missing or swapped rows")
    db.execute("INSERT INTO t SELECT cell_id,feature_id,value_count FROM physical")
    return size


def verify(through, root=INVENTORY):
    check(
        duckdb.__version__ == "2.0.1" and through in SIZES, "reference version or count"
    )
    uri = (root / "expected.sqlite").resolve().as_uri() + "?mode=ro"
    result = {}
    fingerprint = sha256()
    files = size = 0
    # A connection kept for the whole inventory retained about 498 bytes
    # of OBJECT_CACHE per file in DuckDB 2.0.1. Keep the rows in one small
    # private database and reopen the reader at most every 32,768 files.
    # This still runs the unmodified SQL over every original row at once.
    config = dict(threads=1, memory_limit="128MiB", max_temp_directory_size="0B")
    window = 64 * BATCH
    peak = 0
    with (
        closing(sqlite3.connect(uri, uri=True)) as source,
        TemporaryDirectory(dir=root.parent) as temp,
    ):
        file = str(Path(temp) / "originals.duckdb")
        with duckdb.connect(file, config=config) as db:
            db.execute(
                "CREATE TABLE t (cell_id INTEGER, feature_id INTEGER, value_count INTEGER)"
            )
        for goal in SIZES:
            while files < goal:
                stop = min(files + window, goal)
                cursor = source.execute(
                    "SELECT i,h,size FROM source WHERE i>? AND i<=? ORDER BY i",
                    (files, stop),
                )
                with duckdb.connect(file, config=config) as db:
                    while rows := cursor.fetchmany(BATCH):
                        size += batch(db, rows, root, fingerprint, files + 1)
                        files += len(rows)
                    check(files == stop, "missing source files")
                    cache = db.execute(
                        "SELECT memory_usage_bytes FROM duckdb_memory() WHERE tag='OBJECT_CACHE'"
                    ).fetchone()[0]
                    peak = max(peak, cache)
                capacity = sum(
                    p.stat().st_size for p in Path(temp).iterdir() if p.is_file()
                )
                check(capacity <= 48 * 1024**2, "verifier database size")
                print("verified", files, "cache", cache, "db", capacity, flush=True)
            with duckdb.connect(file, read_only=True, config=config) as db:
                n = db.execute("SELECT count(*) FROM t").fetchone()[0]
                check(files == goal and n == 2 * goal, "missing source files")
                answer = reference(db, SQL)
            check(answer["preview"] == f"{goal}\n", "wrong unique key count")
            result[str(goal)] = dict(
                files=files,
                rows=n,
                size=size,
                manifest=fingerprint.hexdigest(),
                answer=answer,
            )
            print("checkpoint", files, n, size, flush=True)
            if goal == through:
                break
        print("maximum sampled cache", peak, flush=True)
    return dict(version=duckdb.__version__, sql=SQL, results=result)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("out", type=Path)
    p.add_argument("--through", type=int, default=SIZES[-1], choices=SIZES)
    args = p.parse_args()
    check(not args.out.exists(), "new output required")
    write_ticket(args.out, verify(args.through))
