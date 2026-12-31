# Open issues

## DUCKDB-001 · Contradictory Parquet page indexes on two V1 fixtures

**Reclassified 2026-12-23.** Two Apache fixtures label populated pages as
all-NULL. DuckDB 2.0.1 trusts the index. This is a possible defensive
improvement for inconsistent files. We have no evidence here of a wrong
answer on a valid file. No upstream report filed.

Originally reproduced 2026-12-21 with the DuckDB CLI (`8d78114e90`)
on Linux ARM64. The same revision in Python on macOS ARM64 reproduced
both outcomes with one thread. Both files are outside the timed suite.

Run the [standalone SQL](benchmarks/repros/duckdb-001.sql) from the
`data` directory of [Apache parquet-testing at the tested revision](https://github.com/apache/parquet-testing/tree/dd09f3582a7aa86ad6cc6d8445972c845b7b9698/data).
With this project's existing CLI and fixtures, run from the project root.

```sh
docker run --rm -i --platform linux/arm64 --network none --read-only \
  --cap-drop=ALL --security-opt=no-new-privileges --user 65534:65534 \
  -v "$PWD/.build:/bench:ro" -w /bench/parquet-testing/data \
  rust:1.90-slim-bookworm /bench/duckdb -batch -csv -nullvalue NULL \
  < benchmarks/repros/duckdb-001.sql
```

The unfiltered scan shows that all 5,120 rows have a defined `a`.
Adding `WHERE a IS NOT NULL` should leave all three aggregates unchanged.

| Scan | COUNT(*) | SUM(a) | COUNT(a) |
|---|---:|---:|---:|
| Unfiltered | 5,120 | 43,118,090,240 | 5,120 |
| Filtered, default optimizer | 0 | NULL | 0 |
| Filtered after materializing column a | 5,120 | 43,118,090,240 | 5,120 |
| Filtered with filter pushdown disabled | 5,120 | 43,118,090,240 | 5,120 |
| Filtered with only page indexing disabled | 5,120 | 43,118,090,240 | 5,120 |

The SQL uses `datapage_v1-snappy-compressed-checksum.parquet`. Substituting
`datapage_v1-uncompressed-checksum.parquet` produces the same results.
Disabling statistics propagation alone still loses all rows.
`parquet_page_index` reports `null_page = true` and `null_count = -1` on
both 2,560-row pages of the required INT32 column `a` in each file.
Each [Parquet column index](https://github.com/apache/parquet-format/blob/master/src/main/thrift/parquet.thrift#L1220-L1228)
flag says the page contains only nulls. PyArrow read all 5,120 defined
values with page checksum verification enabled. Even a correct payload
checksum cannot establish that the separate index is truthful.

[DuckDB's page filter](https://github.com/duckdb/duckdb/blob/8d78114e90a53823803660bf821f6073ac87da8c/extension/parquet/parquet_page_index.cpp#L123-L157)
uses the flag to exclude pages for predicates that require a value.
Turning off just the index restores the result with filter pushdown
enabled. See the [two-file replay](benchmarks/results/double/page-index-check.json).

[Both-file results](benchmarks/results/double/oracle.csv) · [Comparison script](benchmarks/double_oracle.sh) · [Fixture hashes](benchmarks/results/double/apache.tsv)

**Follow-up.** Keep the Apache correctness oracle materialized and retain
the default optimizer for timing. A new reproduction with consistent
metadata would justify reopening this as a wrong-result bug.

## Observation · Pushed predicates on deliberately inconsistent page bounds

Reproduced 2026-12-22 with stock DuckDB CLI 2.0.1 (`8d78114e90`),
Linux ARM64. **These files are deliberately malformed.** This is a
diagnostic for the correctness oracle. It is insufficient evidence for
a DuckDB bug on valid Parquet.

The [fixture generator](tests/page_bounds.py) writes 401 pairs of
`a` and `z` with a correct footer and page checksum. It changes the page
maximum to `c` while varying the metadata around it. Run from the project root.

```sh
.venv/bin/python tests/table_fixtures.py
docker run --rm -i --network none --read-only --cap-drop ALL \
  --security-opt=no-new-privileges --platform linux/arm64 --user 65534:65534 \
  -v "$PWD/.build:/bench:ro" -w /bench/query-tests rust:1.90-slim-bookworm \
  /bench/duckdb -batch -bail -csv < benchmarks/repros/duckdb-page-bounds.sql
```

The [reproduction](benchmarks/repros/duckdb-page-bounds.sql) returned
401 matches on the original file and on all six materialized columns for
`s > 'm'`. Pushing that predicate into the Parquet reader gave zero on
the five variants with missing column orders, missing null count, reversed
bounds, inexact minimum or inexact maximum. It returned 401 with the
obsolete maximum field. Page checksums protect the payload, leaving the
header outside that check.

Keep the comparison materialized for these negative tests. A separate,
well-formed reproduction would justify revisiting this as a potential
optimizer issue. ZeroLang's own pruning also relies on truthful metadata.
Timing trials retain DuckDB's default optimizer.

## Observation · Large-scale TPC-H generator keys

29 December 2026 · [Reproduction SQL](benchmarks/repros/tpch-key-domain.sql).
In a fresh in-memory database on macOS ARM64 using DuckDB 2.0.1, one
SF 100,000 child returned **5,999,202 rows**, with 3,002,019 part IDs
and 2,945,857 supplier IDs outside their specified positive ranges.
The loaded TPCH extension SHA-256 was
`222f94a739d0bd063b9cbd01680cc95ed9e12385aedca891712d81e08573d318`.

[TPC-H 3.0.1 §9.2.4.3](https://www.tpc.org/TPC_Documents_Current_Versions/pdf/TPC-H_v3.0.1.pdf#page=123)
notes a generator anomaly for these columns and extended price at
SF 30,000 and 100,000. That observation alone does not explain every
out-of-range key. Treat this as a generator qualification problem.
No SQL reader defect has been established. No upstream report filed.
Recheck the pinned and current generators before using large-scale
reference data. The [1 PB plan](TPCH-PB-PLAN.md#m0-freeze-the-test)
requires domain and referential-integrity checks on every shard.

## Observation · Object cache in the independent file check

30 December 2026 · DuckDB 2.0.1 on macOS ARM64. A separate verifier
opened fresh sets of 512 two-row Parquet files in the same in-memory
database. With one thread, 128 MiB of memory and disk spill disabled,
it stopped for lack of memory after the 229,386-file progress mark.
Both [distributed benchmark paths](benchmarks/results/platforms/rounds.md)
had already completed under their equal budgets.

On a short repeat, DuckDB reported 4,079,616 bytes of `OBJECT_CACHE`
after 8,192 files. Rereading those same files left the counter unchanged.
Two further sets of 8,192 new files took it to 8,159,232 and 12,238,848
bytes. That's 498 bytes per new file on this fixture. This is a
connection-lifetime resource observation. We haven't established a leak
or a correctness defect. No upstream report filed.

With the [synthetic inventory](benchmarks/results/platforms/rounds.md#reproduce-the-audit)
already present, this small local reproduction uses the verifier's
row-by-row checks and leaves the source unchanged.

```sh
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/census"
.venv/bin/python -B - <<'PY'
from contextlib import closing
from hashlib import sha256
import sqlite3
import duckdb
from round_files import INVENTORY, batch
uri = (INVENTORY / "expected.sqlite").resolve().as_uri() + "?mode=ro"
cfg = dict(threads=1, memory_limit="128MiB", max_temp_directory_size="0B")
with closing(sqlite3.connect(uri, uri=True)) as s, duckdb.connect(config=cfg) as db:
    db.execute("CREATE TEMP TABLE t(cell_id INTEGER, feature_id INTEGER, value_count INTEGER)")
    for offset in (0, 0, 8192, 16384):
        rows = s.execute("SELECT i,h,size FROM source WHERE i>? ORDER BY i LIMIT 8192", (offset,))
        for j in range(16):
            batch(db, rows.fetchmany(512), INVENTORY, sha256(), offset + 512*j + 1)
        print(offset, db.execute(
            "SELECT memory_usage_bytes FROM duckdb_memory() WHERE tag='OBJECT_CACHE'"
        ).fetchone()[0])
PY
```

The [independent verifier](benchmarks/platforms/round_files.py) closes
the database at most every 32,768 files. It keeps the actual rows in a
small private DuckDB file for the final SQL query. This workaround
changes no timed query or worker limit.
