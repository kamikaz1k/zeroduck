"""Create the independent S17 answer sheet with a single offline DuckDB pass."""

from collections import defaultdict
from contextlib import closing
from random import Random
import sqlite3

import duckdb

from cases import CASES
from direct_fixture import LOCAL, SOURCE, inputs
from mix_design import ITEMS, KEYS, SEED, STRATA
from oracle import reference
from r2_pages import check, digest, encode, write_ticket


def build(out):
    pin, _ = inputs(False)
    rows = defaultdict(list)
    with closing(
        sqlite3.connect(
            (SOURCE / "source2/verified.sqlite").resolve().as_uri() + "?mode=ro&immutable=1",
            uri=True,
        )
    ) as db:
        paths = [str(LOCAL / sha) for (sha,) in db.execute("select sha from files order by id")]
        check(
            len(paths) == 45 and not db.execute("select count(*) from must").fetchone()[0],
            "unexpected inventory",
        )
        for k, mask in db.execute("select key,mask from posts order by key,id"):
            rows[k].append((mask % (1 << 64)).bit_count())
    rng, held = Random(SEED), []
    for lo, hi, m, count in STRATA:
        candidates = [
            k
            for k, x in rows.items()
            if lo <= len(x) <= hi
            and max(x) == m
            and sum(x) <= 45
            and k not in {c.key for c in CASES.values()}
        ]
        held.extend(rng.sample(candidates, count))
    check(tuple(held) == KEYS and not rows[ITEMS["miss"].key], "holdout changed")
    with duckdb.connect(config={"threads": 1, "memory_limit": "256MiB"}) as db:
        db.from_parquet(paths).create_view("origin")
        # One independent filtered scan of all original files. No directory,
        # posting lists or byte selection go into these expected results.
        keys = ",".join(str(c.key) for c in ITEMS.values())
        db.execute(f"CREATE TEMP TABLE t AS SELECT * FROM origin WHERE feature_id IN ({keys})")
        cases = {
            k: {m: v for m, v in reference(db, c.sql).items() if m != "preview"}
            for k, c in ITEMS.items()
        }
        matches = dict(db.execute("SELECT feature_id, count(*) FROM t GROUP BY 1").fetchall())
    check(set(matches) == set(KEYS), "holdout inventory")
    meta = {
        k: dict(
            files=len(rows[c.key]),
            groups=sum(rows[c.key]),
            matches=matches.get(c.key, 0),
            sql=c.sql,
        )
        for k, c in ITEMS.items()
    }
    write_ticket(
        out,
        dict(
            files=len(paths),
            duckdb=duckdb.__version__,
            snapshot=digest(encode(pin)),
            cases=cases,
            items=meta,
        ),
    )
    print("Independent references", len(cases), "queries,", sum(matches.values()), "matching rows")


if __name__ == "__main__":
    from lab import LAB

    build(LAB / "mix-reference.json")
