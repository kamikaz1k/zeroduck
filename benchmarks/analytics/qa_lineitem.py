"""Physical SF1 input for the test lab. Never loaded by a query worker."""

import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import duckdb
from qa_cases import Q1, Q6
from r2_pages import check

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "benchmarks/tpch"))
from reference import compare as compare_tpch

PARTS = 8
ROWS = 6_001_215
GROUP = 65_536


def load(db):
    extension = ROOT / ".build/tpch.duckdb_extension"
    if extension.exists():
        db.execute("LOAD '" + str(extension).replace("'", "''") + "'")
    else:
        db.execute("LOAD tpch")
    statements = dict(
        db.execute(
            "SELECT query_nr, query FROM tpch_queries() WHERE query_nr IN (1, 6)"
        ).fetchall()
    )
    check(statements == {1: Q1, 6: Q6}, "TPC-H statement bytes changed")


def blocks(folder, sf=1, parts=PARTS, *, table="lineitem"):
    """Bound the generator by creating and retiring one DBGEN partition at a time."""
    check(table in ("lineitem", "orders"), "unsupported fixture table")
    with TemporaryDirectory(dir=folder) as tmp:
        path = Path(tmp) / (table + ".parquet")
        for step in range(parts):
            with duckdb.connect(
                config={
                    "threads": 1,
                    "memory_limit": "320MiB",
                    "max_temp_directory_size": "1GiB",
                    "temp_directory": str(Path(tmp) / "work"),
                    "autoinstall_known_extensions": False,
                }
            ) as db:
                load(db)
                db.execute("CALL dbgen(sf=?, children=?, step=?)", [sf, parts, step])
                # Both engines must receive the same payload spans. A sparse
                # copy for the stock CLI would otherwise advertise optional
                # footer-referenced Bloom data it never received.
                db.execute(
                    f"COPY {table} TO ? (FORMAT PARQUET, PARQUET_VERSION V1, "
                    f"COMPRESSION SNAPPY, WRITE_BLOOM_FILTER FALSE, ROW_GROUP_SIZE {GROUP})",
                    [str(path)],
                )
                check(
                    db.execute(
                        "SELECT count(*) FROM parquet_metadata(?) WHERE "
                        "bloom_filter_offset IS NOT NULL OR bloom_filter_length IS NOT NULL "
                        "OR column_index_offset IS NOT NULL OR offset_index_offset IS NOT NULL",
                        [str(path)],
                    ).fetchone()
                    == (0,),
                    "sparse CLI fixture advertises unstaged Parquet side data",
                )
            yield path
            path.unlink()


def confirm(db):
    load(db)
    check(
        db.execute("SELECT count(*) FROM lineitem").fetchone() == (ROWS,),
        "SF1 row count",
    )
    for n, query in ((1, Q1), (6, Q6)):
        (answer,) = db.execute(
            "SELECT answer FROM tpch_answers() WHERE scale_factor=1 AND query_nr=?", [n]
        ).fetchone()
        compare_tpch(n, db.execute(query), answer)
    return {
        "scale_factor": 1,
        "parts": PARTS,
        "row_group_size": GROUP,
        "checked_reference": [1, 6],
        "index": "l_shipdate",
        "bloom_filters": False,
    }
