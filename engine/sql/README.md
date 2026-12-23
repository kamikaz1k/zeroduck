# Querying ZeroDuck with SQL

[Compare the 28 read SQL capabilities with DuckDB](CAPABILITIES.md) · [Examples and checked answers](../../benchmarks/results/sql/capabilities.json)

Run `./zeroduck` at the [project root](../../README.md#try-sql-in-a-minute)
for a prompt on five orders. Give it file arguments to replace that
table. Submit one SELECT per line. `-q` accepts one statement as a single
argument and allows newlines. Both entry points run the same Linux ARM64
executable. Every query starts with text and a fixed list of input files.

```sh
./zeroduck -q "SELECT count(*), sum(amount) FROM t
  WHERE customer_id >= 1000 AND region IN ('CA', 'US')"
# 3,100
./zeroduck -q 'select region, count(*) n from t group by 1 order by n desc limit 2'
# "CA",3
# "US",2
./zeroduck -q 'SELECT count(DISTINCT customer_id) FROM t WHERE customer_id BETWEEN 999 AND 1050'
# 3
```

Use [the 18 short SQL statements](../../benchmarks/sql/cases.tsv) as
examples. The three fields in each tab-separated line are a benchmark
label, the expected result digest and SQL text. Only the last field is
a query. The [original statements](../../benchmarks/results/sql/archive.tsv)
also spell out the input paths in SQL.

## What the planner accepts

The table below describes combinations that have a physical execution
path. This is a subset of DuckDB read SQL for flat Parquet data.
Unsupported plans fail with status 2. There is no SQL engine fallback.

| Query | Supported shape |
|---|---|
| Scalar count | `SELECT count(*) FROM t` with an optional filter. Without a filter this needs an eligible integer column and counts its NULL rows as well. |
| Numeric aggregation | Up to 32 expressions in projection order over **one** signed integer measure. Combine `count(*)`, `count(m)`, `sum(m)`, `min(m)` and `max(m)`. One scan computes them together. Repeating or reordering expressions is allowed. |
| Exact scalar distinct | `count(DISTINCT k)` alone on an integer or byte column. With a filter, the filter must use that same key and fit one physical predicate. This includes integer `BETWEEN`, `IN` and an adjacent pair of compatible comparisons. |
| Grouped count | One integer or byte key, followed by `count(*)` or `count(DISTINCT m)` with an integer measure. Filters may name other columns. An unfiltered byte grouping needs an eligible integer helper column. |
| Composite frequency | Integer key, byte key, `count(*)`. A single filter on the byte key and a limit of 1–64 are required. A NULL integer is distinct from zero. |
| Grouping and ranking | Match the keys in SELECT order by name or position, e.g. `GROUP BY 1,2`. For descending count order use the count expression, its alias or its ordinal. One integer group key can also break ties in ascending order. Single-key `LIMIT` accepts 1–131072. Ties without an explicit tiebreaker have no guaranteed order or cutoff membership. |
| Presentation | A bare byte key is quoted in CSV and embedded quotes double. Use `'0x' \|\| hex(k)` for a lossless ASCII representation of arbitrary bytes. A missing key or measure prints as unquoted `NULL`. |

`COUNT(*)` includes all selected rows. `COUNT(m)` and `COUNT(DISTINCT m)`
ignore NULLs. A selected group with only NULL measures can have a distinct
count of zero. `SUM` uses the reader’s signed 128-bit total. The sum,
minimum and maximum are NULL on an empty or all-NULL selection.
The two exact fraction renderings in the suite have different NULL rules.
`concat(sum(m), '/', count(m))` produces `/0` in that case.
`sum(m)::VARCHAR || '/' || count(m)::VARCHAR` yields NULL.
Neither expression divides or rounds the result.

The planner can also fuse an outer presentation step with a ranked inner
grouping. The alias, selected key or keys, grouping and sort must agree.
It formats only the winning keys. For example, this runs on the demo.

```sql
SELECT '0x' || hex(region), n
FROM (
  SELECT region, count(*) n
  FROM t
  WHERE region <> ''
  GROUP BY 1
  ORDER BY n DESC LIMIT 2
)
ORDER BY n DESC;
```

## Predicates

- Compare a column with a literal using `=`, `<>`, `!=`, `<`, `<=`,
  `>` or `>=`. Integer literals are signed base-10 values in the
  INT64 range. A minus sign must touch the first digit.
- Use inclusive integer `BETWEEN lo AND hi` and homogeneous `IN (...)`
  lists. Each packed integer predicate can contain up to 16 terms.
  A byte list can contain empty strings, but an individual member cannot
  contain a comma. Other byte comparisons can contain commas.
- Use `IS NULL` or `IS NOT NULL` for integers. The byte path supports
  `IS NOT NULL`. An ordinary comparison with NULL does not select a row.
- `starts_with(k, 'abc')`, `contains(k, 'abc')`, the corresponding
  `decode(k)` argument forms, and `LIKE 'abc'`, `LIKE 'abc%'`,
  `LIKE '%abc%'` and `LIKE '%'` compare exact bytes. The planner
  rejects unsupported wildcard positions, including `_`. It also
  recognizes `octet_length(k) > 0`, `<> 0`, `!= 0` and `= 0`.
- One conjunction may be followed by OR terms. `A AND B OR C` is
  supported. `A OR B AND C` is rejected because the current linear
  evaluator cannot preserve its precedence. Nested Boolean expressions
  and general `NOT` are still open.

Use plain ASCII identifiers or double-quote column names containing
spaces, reserved words or quotes. Names must start with an ASCII letter
or underscore. Double a quote inside its matching delimiter, e.g.
`'O''Neil'` and `"customer""key"`. Keywords and identifiers use ASCII
case folding. The binder requires one unambiguous matching field and
preserves its on-disk spelling. String literals keep their case.

## Files, types and limits

- Prefer `FROM t`. The launcher passes the fixed list of files, with
  duplicates preserved. The native parser also accepts `read_parquet`
  with a literal path or ordered list and optional `binary_as_string=true`.
  Every path must exactly match an argument visible **inside** the
  reader. The Docker launcher mounts inputs as `/part0`, `/part1`, etc.
  An SQL literal cannot add files or change their order. GitHub sample
  blobs are downloaded and verified before the reader starts.
- Use trusted, immutable, schema-compatible files. The target types
  are signed integers and flat byte arrays. Byte matching is case-sensitive
  without Unicode normalization, collation or UTF-8 validation. Supply
  valid UTF-8 for text and `decode` semantics. Use `hex` for binary
  output. General DuckDB type coercion, temporal expressions, scaled
  decimals and floating point are outside this SQL contract.
- The frontend accepts at most 128 KiB including the terminating NUL,
  8,191 tokens and 65,535 file arguments. OS argument and stack limits
  also apply. SQL strings cannot contain NUL. One optional final
  semicolon is allowed. Comments and multi-statement scripts are unsupported.
- The [physical reader limits](../../README.md#exact-countdistinct) on
  key tables, byte arenas and individual page layouts still apply.
  There is no spill. Unsupported data or an exhausted table can fail a
  syntactically valid query. Reject partial output if the process exits
  with a failure.
- General row projection, arbitrary arithmetic, casts and expressions,
  `HAVING`, joins, general subqueries, CTEs, set operations and window
  functions are tracked in the [roadmap](../../PLAN.md).

## Implementation and checks

[reader.hex](reader.hex) and [frontend.hex](frontend.hex) are two
directly authored parts of one executable. Bash supplies paths, line
framing and argv transport. Only the executable handles SQL tokens,
schema binding, physical plan selection, page scans and result formatting.
The first footer supplies the schema. Once a plan is bound the engine
releases that file mapping and enters the scan with native descriptors
and the original ordered paths. It checks subsequent schemas as it scans.
The benchmark does not precompute a SQL plan.

See the [memory map](../MEMORY.md#sql-executable), [local proofs](../../verification/README.md#sql-frontend-and-workers)
and [end-to-end measurements](../../benchmarks/results/sql/README.md).

```sh
bash tests/sql/layout.sh
.venv/bin/python tests/sql/check_queries.py
.venv/bin/python tests/check_repl.py
# With the optional verification tools installed
.venv/bin/python tests/sql/check_plans.py
.venv/bin/python verification/sql.py
```
