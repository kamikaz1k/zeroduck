"""Rehearse all 22 DuckDB SF1 questions on Parquet before planning a larger trial.

Reference harness only. No ZeroDuck results, network access or persistent database.
"""

import argparse
from decimal import Decimal
from hashlib import sha256
import json
import math
from pathlib import Path
import re
from tempfile import TemporaryDirectory

import duckdb

TABLES = ("region", "nation", "supplier", "part", "partsupp", "customer", "orders", "lineitem")
ROOT = Path(__file__).resolve().parents[2]
VERSION = "2.0.1"


def connect(folder):
    return duckdb.connect(
        ":memory:",
        config={
            "threads": 1,
            "memory_limit": "2200MB",
            "temp_directory": str(folder / "temp"),
            "autoinstall_known_extensions": False,
        },
    )


def compare(n, result, answer):
    header, *expected = answer.splitlines()
    columns = header.split("|")
    values = result.fetchall()
    names = [col[0] for col in result.description]
    # DuckDB's answer file calls the single unaliased Q18 expression "sum".
    # Normalize only its label. The statement and values stay unchanged.
    if n == 18 and names[-1] == "sum(l_quantity)" and columns[-1] == "sum":
        names[-1] = "sum"
    if names != columns or len(values) != len(expected):
        raise ValueError(
            f"Q{n} schema or row count differs: {names}, {columns}, {len(values)}, {len(expected)}"
        )
    for row, (got, reference) in enumerate(zip(values, expected, strict=True)):
        for name, value, text in zip(names, got, reference.split("|"), strict=True):
            if isinstance(value, float):
                matches = math.isclose(value, float(text), rel_tol=1e-12, abs_tol=1e-12)
            elif isinstance(value, (Decimal, int)):
                matches = value == Decimal(text)
            else:
                matches = str(value) == text
            if not matches:
                raise ValueError(f"Q{n} row {row}, column {name} differs")
    return len(values)


def group_coverage(db, path, q6_answer, expected_rows):
    """Locate matches in the real Parquet groups of the same SF1 LINEITEM file."""
    # One closed interval per group in increasing file order, including the short tail.
    sizes = db.execute(
        """
        SELECT row_group_id, row_group_num_rows FROM parquet_metadata(?)
        WHERE path_in_schema='l_partkey' ORDER BY row_group_id
    """,
        [str(path)],
    ).fetchall()
    if [i for i, _ in sizes] != list(range(len(sizes))) or sum(n for _, n in sizes) != expected_rows:
        raise ValueError("LINEITEM row groups do not cover the file")
    if not sizes or any(n != 122880 for _, n in sizes[:-1]) or not 0 < sizes[-1][1] <= 122880:
        raise ValueError("Unexpected LINEITEM row group sizes")
    trial = db.execute(
        """
        SELECT file_row_number // 122880 AS gid, count(*),
               count(*) FILTER (WHERE l_partkey=15),
               count(*) FILTER (WHERE qualifies),
               sum(l_extendedprice * l_discount) FILTER (WHERE qualifies)
        FROM (
            SELECT *, l_shipdate >= DATE '1994-01-01' AND l_shipdate < DATE '1995-01-01'
                   AND l_discount BETWEEN 0.05 AND 0.07 AND l_quantity < 24 AS qualifies
            FROM read_parquet(?, file_row_number=true)
        ) AS rows_with_predicate
        GROUP BY gid ORDER BY gid
    """,
        [str(path)],
    ).fetchall()
    if [(g, n) for g, n, *_ in trial] != sizes:
        raise ValueError("Row ordinals disagree with Parquet metadata")
    if sum(v for *_, v in trial if v is not None) != Decimal(q6_answer.splitlines()[1]):
        raise ValueError("Q6 group decomposition does not match the reference")
    return {
        "row_group_size": 122880,
        "groups": len(sizes),
        "part_15": [row[2] for row in trial],
        "q6": [row[3] for row in trial],
    }


def reference(folder, extension):
    if duckdb.__version__ != VERSION:
        raise RuntimeError(f"Expected DuckDB {VERSION}, found {duckdb.__version__}")
    tables = {}
    fields = {}
    with connect(folder) as gen:
        if extension.is_file():
            gen.execute("LOAD '" + str(extension.resolve()).replace("'", "''") + "'")
        else:
            gen.execute("LOAD tpch")
        queries = gen.execute("""
            SELECT query_nr, query, answer FROM tpch_queries()
            JOIN tpch_answers() USING (query_nr)
            WHERE scale_factor=1 ORDER BY query_nr
        """).fetchall()
        if [q[0] for q in queries] != list(range(1, 23)):
            raise ValueError("Expected every question and its SF1 answer exactly once")
        gen.execute("CALL dbgen(sf=1)")
        for table in TABLES:
            path = folder / f"{table}.parquet"
            (rows,) = gen.execute(
                f"COPY {table} TO ? (FORMAT PARQUET, COMPRESSION SNAPPY, ROW_GROUP_SIZE 122880)",
                [str(path)],
            ).fetchone()
            tables[table] = {"rows": rows, "bytes": path.stat().st_size}

    results = []
    with connect(folder) as db:
        for table in TABLES:
            path = folder / f"{table}.parquet"
            db.read_parquet(str(path)).create_view(table)
            for name, size in db.execute(
                """
                SELECT path_in_schema, sum(total_compressed_size) FROM parquet_metadata(?)
                GROUP BY path_in_schema
            """,
                [str(path)],
            ).fetchall():
                if name in fields or not size:
                    raise ValueError("Expected distinct, nonempty flat TPC-H columns")
                fields[name] = size
        coverage = group_coverage(
            db, folder / "lineitem.parquet", queries[5][2], tables["lineitem"]["rows"]
        )
        for n, sql, answer in queries:
            rows = compare(n, db.execute(sql), answer)
            # All column names in this pinned corpus are unique across tables.
            # Count each named column once even if the same table is scanned twice.
            tokens = set(re.findall(r"[a-z_][a-z_0-9]*", re.sub(r"'(?:''|[^'])*'", "", sql.lower())))
            used = sorted(tokens.intersection(fields))
            if not used:
                raise ValueError(f"No columns found for Q{n}")
            results.append(
                {
                    "query": n,
                    "sql_sha256": sha256(sql.encode()).hexdigest(),
                    "answer_rows": rows,
                    "columns": used,
                    "column_bytes": sum(fields[k] for k in used),
                }
            )
    return {
        "reference": "DuckDB Parquet vs tpch_answers",
        "duckdb": VERSION,
        "scale_factor": 1,
        "tables": tables,
        "parquet_bytes": sum(t["bytes"] for t in tables.values()),
        "column_bytes_once_per_query": sum(q["column_bytes"] for q in results),
        "lineitem_match_counts": coverage,
        "queries": results,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extension", type=Path, default=ROOT / ".build/tpch.duckdb_extension")
    opt = parser.add_mutually_exclusive_group()
    opt.add_argument("--save", type=Path, help="Write a new report, never replace one")
    opt.add_argument("--check", type=Path, help="Compare with an existing report")
    args = parser.parse_args()
    with TemporaryDirectory(prefix="zd-tpch-") as tmp:
        report = reference(Path(tmp), args.extension)
    if args.check and report != json.loads(args.check.read_text()):
        raise ValueError("Answers passed but the SQL fingerprints, layout or query inventory changed")
    if args.save:
        args.save.parent.mkdir(parents=True, exist_ok=True)
        with args.save.open("x") as output:
            json.dump(report, output, indent=2)
            output.write("\n")
    print(f"DuckDB {VERSION} SF1 Parquet: 22/22 reference answers matched")
    print(
        f"{report['parquet_bytes']:,} bytes of Parquet, "
        f"{report['column_bytes_once_per_query']:,} bytes of named columns across the suite"
    )


if __name__ == "__main__":
    main()
