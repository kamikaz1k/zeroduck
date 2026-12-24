"""Prepare related lineitem and supplier projections with the signed DuckDB extension."""
from hashlib import sha256
from pathlib import Path
import sys
import tempfile

import duckdb

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT/".build/join-tests/tpch"
N = {1: 6001215, 10: 59986052}


def build(sf, folder):
    # One stream per shard for reproducible row order. Keep just one tenth
    # of the dbgen tables in memory before writing the next projection.
    with duckdb.connect(config={"threads": 1, "memory_limit": "2400MB",
                                "temp_directory": str(folder/"tmp")}) as db:
        extension = ROOT/".build/tpch.duckdb_extension"
        if extension.is_file():
            db.execute("LOAD '"+str(extension).replace("'", "''")+"'")
        else:
            db.execute("LOAD tpch")
            path, = db.execute("SELECT install_path FROM duckdb_extensions() "
                               "WHERE extension_name='tpch' AND loaded").fetchall()
            extension = Path(path[0])
        identity = sha256(extension.read_bytes()).hexdigest() if extension.is_file() else "loaded with DuckDB"
        print("DuckDB", duckdb.__version__, "tpch", identity, flush=True)
        db.execute("CREATE TABLE sellers(s_suppkey BIGINT, s_nationkey INTEGER)")
        count = 0
        for i in range(10):
            db.execute(f"CALL dbgen(sf={sf}, children=10, step={i}, overwrite=true)")
            db.execute("INSERT INTO sellers SELECT s_suppkey, s_nationkey FROM supplier")
            dest = folder/f"sf{sf}-{i}.parquet"
            # SUM of integer cents is exact. No dictionary or encoding hints.
            rows, = db.execute("""COPY (SELECT l_suppkey::BIGINT l_suppkey,
                               (l_extendedprice*100)::BIGINT price_cents FROM lineitem)
                               TO ? (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)""",
                               [str(dest)]).fetchone()
            count += rows
            print(dest.name, rows, flush=True)
            for name in ("lineitem", "orders", "customer", "supplier", "part", "partsupp", "nation", "region"):
                db.execute("DROP TABLE "+name)
        assert count == N[sf]
        stats = db.execute("""SELECT count(*), count(DISTINCT s_suppkey),
                            min(s_suppkey), max(s_suppkey), count(DISTINCT s_nationkey)
                            FROM sellers""").fetchone()
        assert stats == (10000*sf, 10000*sf, 1, 10000*sf, 25), stats
        db.execute("""COPY (SELECT * FROM sellers ORDER BY s_suppkey) TO ?
                      (FORMAT PARQUET, COMPRESSION SNAPPY)""", [str(folder/f"supplier{sf}.parquet")])
        files = [str(folder/f"sf{sf}-{i}.parquet") for i in range(10)]
        # Every fact has exactly one supplier, so the full scalar aggregate
        # must be identical to the aggregate of the source facts.
        row = db.execute("""SELECT count(*), sum(price_cents), count(price_cents),
                          min(price_cents), max(price_cents), min(l_suppkey), max(l_suppkey)
                          FROM read_parquet(?)""", [files]).fetchone()
        assert row[0] == row[2] == count and 1 <= row[5] <= row[6] <= 10000*sf
        csv = ",".join(map(str, row[:5]))+"\n"
        print("source", sf, csv.strip(), sha256(csv.encode()).hexdigest(), flush=True)


if __name__ == "__main__":
    if not __debug__ or duckdb.__version__ != "2.0.1":
        sys.exit("Use DuckDB 2.0.1 with Python assertions enabled")
    OUT.mkdir(parents=True, exist_ok=True)
    for sf in (1, 10):
        with tempfile.TemporaryDirectory(dir=OUT) as tmp:
            build(sf, Path(tmp))
            for path in Path(tmp).glob("*.parquet"):
                path.replace(OUT/path.name)
