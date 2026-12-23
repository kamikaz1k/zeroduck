# Open issues

## DUCKDB-001 · IS NOT NULL drops every row on two Parquet V1 fixtures

**Suspected DuckDB issue, reproduced 2026-12-21.** DuckDB CLI 2.0.1
(`8d78114e90`), Linux ARM64, one thread. No upstream report filed.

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

The SQL uses `datapage_v1-snappy-compressed-checksum.parquet`. Substituting
`datapage_v1-uncompressed-checksum.parquet` produces the same results.
Disabling statistics propagation alone still loses all rows. The cause
within the pushed-down scan is unknown. Checksums are a shared property
of the fixtures, with no established causal link.

[Both-file results](benchmarks/results/double/oracle.csv) · [Comparison script](benchmarks/double_oracle.sh) · [Fixture hashes](benchmarks/results/double/apache.tsv)

**Follow-up.** Recheck both files when upgrading DuckDB. If the discrepancy
persists, check upstream issues and prepare a report with the SQL and
fixture revision. Keep the Apache correctness oracle materialized until
the default plan agrees. Performance trials use the default optimizer.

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
