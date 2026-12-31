"""Offline SF1 diagnostic. Count the key comparisons implied by the native join.

No query time is taken here. DuckDB operates on whole files independently
of the measured runs. This module never enters the execution package.
"""

from __future__ import annotations

import json
from pathlib import Path

from qa_join_report import FIXTURE, check, digest, integer
from qa_report import RESULTS, encode, read

SLOTS = 1 << 20


def tally(record, oracle):
    """Recompute totals from the distribution of actual chain lengths."""
    check(record["fixture"] == FIXTURE, "profile input")
    occupied = orders = rows = visits = 0
    selected = {"q12": 0, "alternate": 0}
    reduced = dict.fromkeys(selected, 0)
    last = 0
    for length, buckets, count, q12, alternate in record["histogram"]:
        integer(length, last + 1, 1_500_000)
        integer(buckets, 1, SLOTS - occupied)
        integer(count, 0, 6_001_215)
        occupied += buckets
        orders += buckets * length
        rows += count
        visits += length * count
        for name, n in (("q12", q12), ("alternate", alternate)):
            selected[name] += integer(n, 0, count)
            reduced[name] += length * n
        last = length
    check(orders == 1_500_000 and rows == 6_001_215, "incomplete profile")
    # In SF1 each shipment has exactly one order, with a non-NULL priority.
    for name, count in selected.items():
        totals = sum(a + b for _, a, b in oracle[name]["rows"])
        check(count == totals, "filter disagrees with joined reference")
    return {
        "buckets": occupied,
        "slots": SLOTS,
        "longest": last,
        "probes": rows,
        "comparisons": visits,
        "filtered_probes": selected,
        "filtered_comparisons": reduced,
    }


def audit_work(record=None):
    if record is None:
        record = json.loads((RESULTS / "join-work.json").read_bytes())
    source = read(RESULTS / "local.json.gz")["fixture"]
    check(digest(encode(source)) == FIXTURE, "profile source mismatch")
    totals = tally(record, source["oracle"])
    check(totals == record["work"], "work estimate does not match chain lengths")
    return totals


def profile(folder):
    import duckdb

    src = (folder / "fixture.json").read_bytes()
    check(digest(src) == FIXTURE, "expected the archived physical layout")
    data = json.loads(src)
    oracle = data["oracle"]
    with duckdb.connect(
        config={
            "threads": 1,
            "memory_limit": "160MiB",
            "max_temp_directory_size": "0B",
            "autoinstall_known_extensions": False,
        }
    ) as db:
        for name, keys in data["tables"].items():
            files = []
            for sha in keys:
                path = folder / "objects" / sha
                check(digest(path.read_bytes()) == sha, "changed SF1 file")
                files.append(str(path))
            db.from_parquet(files).create_view(name)
            key = name[0] + "_orderkey"
            # With every key in [0, 2^32), (k XOR (k >> 32)) is just k.
            check(
                db.execute(
                    f"SELECT count(*) FROM {name} WHERE {key} IS NULL "
                    f"OR {key} < 0 OR {key} >= 4294967296"
                ).fetchall()
                == [(0,)],
                "expected defined, nonnegative SF1 keys below 2^32",
            )

        def condition(name):
            sql = oracle[name]["sql"]
            return sql.split("o_orderkey = l_orderkey\n    AND ", 1)[1].split(
                "GROUP BY", 1
            )[0]

        # Every match has to continue through the whole bucket for duplicates.
        # Group by chain length before returning anything to the host.
        hist = db.execute(
            f"""
            WITH chains AS (
                SELECT o_orderkey % {SLOTS} AS slot, count(*) AS n
                FROM orders GROUP BY 1
            ), occupancy AS (
                SELECT n, count(*) AS buckets FROM chains GROUP BY n
            ), hits AS (
                SELECT c.n, count(*) AS probes,
                    count(*) FILTER (WHERE {condition("q12")}) AS q12,
                    count(*) FILTER (WHERE {condition("alternate")}) AS alt
                FROM lineitem JOIN chains c ON l_orderkey % {SLOTS} = c.slot
                GROUP BY c.n
            )
            SELECT n, buckets, coalesce(probes,0), coalesce(q12,0), coalesce(alt,0)
            FROM occupancy LEFT JOIN hits USING (n) ORDER BY n
            """
        ).fetchall()
    record = {"fixture": FIXTURE, "histogram": hist}
    record["work"] = tally(record, oracle)
    return record


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    args = parser.parse_args()
    print(json.dumps(profile(args.folder), indent=2))
