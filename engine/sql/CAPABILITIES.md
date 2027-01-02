# ZeroDuck read SQL compared with DuckDB

This table records the earlier shared SQL reader on the five orders.
The [native CLI](native/README.md) now accepts larger lists and projections,
including multiple conjunctive membership tests on a join key. See the
[three-engine plan tests](../../benchmarks/results/partitioned/README.md)
for current limits versus DuckDB and Iceblood. The separate
[analytical worker pool](analytics/README.md) supports multiple indexed
keys, computed projections, grouped measures, AVG and HAVING on a
single table. Its [measured results](../../benchmarks/results/analytics/README.md)
use a different reader and workload.

The original ZeroDuck SQL prompt accepted one fixed aggregate template.
The current reader parses, binds, plans and executes all [18 selected queries](../../benchmarks/sql/cases.tsv)
in ZeroLang. Previously, none of the 18 worked through SQL. All 14
[additional queries](../../benchmarks/sql/other.tsv) now work in equivalent forms.
See the [benchmark](../../benchmarks/results/sql-compact/README.md) for timing and data limits.

**Working** means the stated operation works. **Limited** means the
examples include both a working form and a form the reader rejects.
**Open** means the tested operation is missing. Before refers to the
v47 SQL prompt. Its fixed pair was COUNT(*) and SUM, with one
integer comparison. It skipped NULLs in SUM but could not test
IS NULL in SQL. The positional readers have separate capabilities.
Every example is valid in DuckDB 2.0.1.

The [five orders](../../examples/orders.sql) exercise these boundaries.
Among 40 deliberately chosen statements, v47 matched one, the single-table
SQL reader matched 14 and the current reader matched 16. The other 24
returned status 2 with no output. See the [join tests and timings](../../benchmarks/results/sql-compact/README.md).
Those counts measure this test set only. They do not estimate SQL coverage.

[All SQL examples and answers](../../benchmarks/results/sql-compact/checks/shared-capabilities.json) · [SQL reference](README.md) · [Plan](../../PLAN.md) · [Interactive table](../../PROGRESS.html#sqlCapabilities)

## 1. Parsing and file binding

| Capability | Before | Now | Scope or remaining gap |
|---|---|---|---|
| Original filtered aggregate | Working | **Working** | COUNT(*) and SUM over one integer filter. |
| SQL parsing and binding | Template | **Limited** | Mixed case, whitespace, quoted fields, schema lookup. No comments. |
| Parquet input | t only | **Limited** | Bound table t or a literal list matching the supplied files. No SQL glob expansion. |

## 2. Analytical SELECT

| Capability | Before | Now | Scope or remaining gap |
|---|---|---|---|
| Integer aggregates | Fixed pair | **Working** | COUNT(*), COUNT(column), SUM, MIN and MAX in projection order over one measure. |
| Exact distinct counts | Open | **Limited** | One integer or byte key. Scalar filters must target that key. |
| Ranges and sets | Open | **Working** | Signed integer comparisons, BETWEEN and IN. Up to 16 terms per packed integer predicate. |
| String matching | Open | **Limited** | Byte comparisons, IN, starts_with, contains and selected LIKE patterns. No general wildcards. |
| Count by one key | Open | **Working** | Group by one integer or byte key. Count rows or distinct integer values. |
| Two-key grouping | Open | **Limited** | Ranked counts with an integer key and a filtered byte key. No arbitrary key list. |
| Ordering and limits | Open | **Limited** | Descending counts by expression, ordinal or alias. Limited tie ordering. No OFFSET. |
| Ranked subqueries | Open | **Limited** | A matching outer projection can format the winning keys. No general derived tables. |

## 3. Expressions, measures and rows

| Capability | Before | Now | Scope or remaining gap |
|---|---|---|---|
| Boolean expressions | One test | **Limited** | Multiple columns and selected AND/OR chains. General precedence and parentheses remain open. |
| NULL handling | Implicit | **Limited** | NULL-aware counts and sums, NULL groups and integer NULL tests. No byte-key IS NULL. |
| Formatting and casts | Open | **Limited** | Selected hex, concatenation and VARCHAR result forms. No general CAST. |
| Row projection | Open | **Open** | Column lists, SELECT * and row results remain open. |
| Distinct rows | Open | **Open** | SELECT DISTINCT is separate from COUNT(DISTINCT). |
| Multiple measures | Open | **Open** | Combining independent numeric columns in a single aggregate list. |
| Grouped measures and HAVING | Open | **Limited** | Join aggregates can group a fact measure by one dimension attribute. Single-table grouped SUM and HAVING remain open. |
| AVG and other aggregates | Open | **Open** | AVG, aggregate FILTER clauses, quantiles and statistical functions. |
| Computed expressions | Open | **Open** | Arithmetic, CASE, COALESCE and general scalar functions. |
| Dates and timestamps | Open | **Open** | Calendar literals, casts and date operations. |

## 4. Relations

| Capability | Before | Now | Scope or remaining gap |
|---|---|---|---|
| SQL joins | Open | **Limited** | One inner equijoin on a signed integer key. Bind d or self-join one file. Aggregates only. |
| CTEs | Open | **Open** | WITH and recursive common table expressions. |
| Subquery predicates | Open | **Open** | Scalar and correlated subqueries, IN (SELECT ...) and EXISTS. |

## 5. Advanced analytics

| Capability | Before | Now | Scope or remaining gap |
|---|---|---|---|
| Window functions | Open | **Open** | OVER, PARTITION BY and QUALIFY. |
| Set operations | Open | **Open** | UNION, INTERSECT and EXCEPT. |
| Grouping sets | Open | **Open** | ROLLUP, CUBE and GROUPING SETS. |
| Nested values | Open | **Open** | Lists, structs, maps and UNNEST. |

## What the syntax table leaves out

- The [default direct reader](adaptive/README.md) can finish one-key
  integer `COUNT(*)` groups and integer aggregate joins that outgrow
  its in-memory tables. It uses local scratch and may reread the inputs.
  Grouped distinct counts, strings and compound keys retain separate
  limits. [All 335 boundary and transformation cases](../../benchmarks/results/adaptive/README.md)
  matched the independent answers on the automatic and forced-general
  paths, DuckDB 2.0.1 and Iceblood 0.5.0.
- The prompt and `./zeroduck -q` accept the same SELECT statements.
  All 72 [launch checks](../../benchmarks/results/sql-compact/checks/shared-cli.log) passed across both entry points,
  with `FROM t` and explicit ordered paths for all 18 queries.
  Another 60 [join checks](../../benchmarks/results/sql-compact/checks/shared-join-cli.log)
  cover both entry points for 18 benchmarks and 12 variations.
- Supply trusted, schema-compatible local Parquet files. GitHub aliases
  fetch pinned blobs into a local cache before execution. Remote ranges
  require the separate [R2 research adapter](../../benchmarks/remote_stream/README.md).
  The regular reader has no SQL catalog, CSV, JSON or DuckDB storage reader.
- The current SQL path targets flat signed integers and bytes.
  The positional interface has separate [floating-point](../../README.md#float-and-double-measures),
  [fixed-point](../../README.md#fixed-point-decimals), [two-measure](../../README.md#two-measures-with-a-shared-filter)
  and [filtered join](../../README.md#filtered-inner-join) paths.
- The [separate streaming mode](stream/README.md) accepts a counted input
  list and spills `COUNT(*)` by one integer key. It runs one statement
  at a time. The regular reader keeps its in-memory limits. There is no
  general cost-based optimizer, SQL EXPLAIN or reusable prepared statement.
- `--r2-pin` accepts one signed INT32 `feature_id` equality on the
  three-column study schema. It streams selected row groups into one
  scalar count or sum query, or groups counts by one integer key with
  optional ranking and spill. It requires a prepared, verified snapshot.
  The [isolated worker option](../../benchmarks/elastic/README.md) returns
  counts directly. It can restart from an optional coordinator disk log.
  Both paths read from R2 without writing query state there.
- The [dedicated worker pool](../sql/exchange/README.md#distributed-sql-on-pinned-tables)
  can also deduplicate and sort a signed integer key. Inner joins on
  one or two pinned inputs can return matching keys, distinct keys, pair
  counts and grouped counts ranked by frequency. Either side can choose
  `cell_id` or `value_count`. A join still cannot project a non-key field.
  This opt-in Linux ARM64 path has a separate grammar and resource limits.

## Recheck the table

From the root after [tool setup](../../README.md#recreate-the-local-tools), run

```sh
bash tests/sql/layout.sh
.tools/zero pack --file engine/table.hex --out .build/v47 --executable
.venv/bin/python tests/sql/check_capabilities.py
```

On macOS the default uses Docker. Pass `--apple` for the existing
benchmark guest. The test compares row values, handles tied counts,
checks expected rejections and verifies the saved table. After an
intentional change, update the [examples](../../benchmarks/sql/capabilities.py),
then run the same test with `--save` and refresh the dashboard.

DuckDB references include [SELECT](https://duckdb.org/docs/2.0/sql/query_syntax/select.html),
[FROM and JOIN](https://duckdb.org/docs/2.0/sql/query_syntax/from.html),
[aggregate functions](https://duckdb.org/docs/2.0/sql/functions/aggregates.html)
and [Parquet](https://duckdb.org/docs/2.0/data/parquet/overview.html).
