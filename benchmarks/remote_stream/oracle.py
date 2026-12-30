"""An independent full-file DuckDB scan for each SQL case, outside the timed path."""

import argparse
import json
import sqlite3
from hashlib import sha256
from pathlib import Path

import duckdb
from cases import CASES
from r2_pages import check, write_ticket


def reference(db, sql):
    db.execute(sql)
    h = sha256()
    n = length = 0
    sample = b""
    while rows := db.fetchmany(2048):
        for row in rows:
            data = (",".join("NULL" if v is None else str(v) for v in row) + "\n").encode()
            h.update(data)
            n += 1
            length += len(data)
            if length <= 160:
                sample += data
    return dict(sha=h.hexdigest(), bytes=length, rows=n, preview=sample.decode() if length <= 160 else None)


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--source", type=Path, required=True)
    p.add_argument("--data", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    db = sqlite3.connect((a.source / "verified.sqlite").resolve().as_uri() + "?mode=ro", uri=True)
    pin = json.loads(db.execute("SELECT pin FROM meta").fetchone()[0])
    paths = [str(a.data / sha) for (sha,) in db.execute("SELECT sha FROM files ORDER BY id")]
    check(len(paths) == pin["files"], "reference file count")
    with duckdb.connect(config={"threads": 4, "memory_limit": "512MB"}) as ref:
        ref.from_parquet(paths).create_view("t")
        check(ref.execute("select count(*) from t").fetchone()[0] == pin["rows"], "reference row count")
        out = dict(duckdb=duckdb.__version__, files=len(paths), rows=pin["rows"], cases={})
        for name, case in CASES.items():
            row = reference(ref, case.sql)
            out["cases"][name] = dict(sql=case.sql, answer=row)
            print(name, row["rows"], row["sha"][:12], flush=True)
    write_ticket(a.out, out)


if __name__ == "__main__":
    main()
