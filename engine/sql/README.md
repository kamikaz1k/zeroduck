# Querying ZeroDuck with SQL

[Compare the 28 read SQL capabilities with DuckDB](CAPABILITIES.md) · [Examples and checked answers](../../benchmarks/results/sql-compact/checks/shared-capabilities.json)

Use [`bin/zeroduck`](native/README.md) on Linux ARM64. Pass one SQL string
with `-q` or `--sql` and supply the files for `t`. The string can include
newlines. Run `./zeroduck` at the [project root](../../README.md#try-sql-in-a-minute)
for a prompt on five orders. Submit one SELECT per line. Both entry points
use the same default executable. For a separate research entry point,
[use `--r2-pin`](../../benchmarks/remote_stream/README.md) to stream
matching groups from one prepared R2 snapshot. Its SQL subset is narrower.
The [remote protocol](remote/README.md) connects the planner and reader
without a list of all matching files.

```sh
bin/zeroduck -q "SELECT count(*), sum(amount) FROM t
  WHERE customer_id >= 1000 AND region IN ('CA', 'US')" examples/orders.parquet
# 3,100
bin/zeroduck -q 'select region, count(*) n from t group by 1 order by n desc limit 2' examples/orders.parquet
# "CA",3
# "US",2
bin/zeroduck -q 'SELECT count(DISTINCT customer_id) FROM t WHERE customer_id BETWEEN 999 AND 1050' examples/orders.parquet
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
| Aggregate inner join | One signed integer equality with optional filters on either key. One fact measure, optionally grouped by a signed integer dimension attribute. See [inner joins](#inner-joins). |
| Scalar count | `SELECT count(*) FROM t` with an optional filter. Without a filter this needs an eligible integer column and counts its NULL rows as well. |
| Numeric aggregation | Expressions in projection order over **one** signed integer measure. Combine `count(*)`, `count(m)`, `sum(m)`, `min(m)` and `max(m)`. One scan computes them together. Repeating or reordering expressions is allowed. |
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

## Inner joins

Use `./zeroduck --dimension DIMENSION.parquet [FACT.parquet ...]` to
open a prompt. The fact files form `t` and the single dimension file
forms `d`. Omitting the fact list selects the five bundled orders.
Single-table statements can still use `t` in the same session.

```sh
bin/zeroduck --dimension examples/customer_segments.parquet -q '
  SELECT d.segment_id, count(*), sum(f.amount), count(f.amount)
  FROM t AS f INNER JOIN d ON f.customer_id = d.customer_id
  WHERE f.customer_id >= 1000
  GROUP BY d.segment_id ORDER BY 1 ASC NULLS LAST' examples/orders.parquet
# 10,2,100,2
# 20,1,120,1
# 30,1,NULL,0
```

The customer with order amount 120 belongs to two segments. Both receive
the full amount. The last group has a match but no defined amount. NULL
join keys never match. Duplicate input files and duplicate dimension
rows count as many times as they occur.

- Use `JOIN` or `INNER JOIN`. Supply one `ON a.k=b.k` equality or
  `USING(k)`. Either relation or equality operand can come first. The
  names `fact`, `dim` and `dimension` also work. Bare and `AS` aliases
  replace their original relation names. Qualify ambiguous columns.
  `USING` merges the named key for unqualified references.
- For a self-join use two different aliases of a **single** fact file.
  For example, `SELECT count(*), sum(a.amount) FROM t a JOIN t b ON
  a.customer_id=b.customer_id` gives `4,199` on the orders. Binding a
  dimension does not change which file a self-join reads.
- Apply conjunctive filters on either join key with `WHERE` or with
  `AND` after the `ON` equality. Comparisons, `BETWEEN`, `IS NULL`,
  `IS NOT NULL` and `IN` lists can share the same side. The native reader
  uses a term vector for long conjunctions and combinations of membership
  tests and ranges. Each list forms one condition. Non-key filters and
  `OR` are unsupported for joins.
- Project fields in any order within the SQL byte budget. At least one aggregate is
  required. Use `count(*)`, `count` of either key, or `sum`, `count`,
  `min` and `max` of one fact measure. The joined keys have equal
  values, so either key can serve as that measure. The two exact
  sum/count expressions above also work. There is no join `AVG`,
  `DISTINCT`, arbitrary row projection or post-aggregation filter.
- Optionally group by one dimension column or by the join key. Use its
  name or SELECT ordinal. The group can be omitted from the projection.
  Only ascending group-key order with NULL last is supported. `LIMIT`
  accepts 0 through 131,072 and applies after merging results.
- Use flat signed INT32 or INT64 keys, attributes and measures. Supply
  integer values with signed semantics. Physical storage width alone
  cannot distinguish unsigned values, dates or scaled decimals, and
  the reader does not implement general logical type conversion.
  One build attempt holds 131,072 distinct non-NULL keys after filtering
  and up to 1,048,576 selected grouped build rows. The default reader
  retries larger builds in disjoint windows and can spill more than
  131,072 distinct non-NULL output groups. Keep both relations immutable
  until the process exits. No outer joins, chains, composite keys, string
  keys or non-equality joins.
  Supply both relations on the command line. Explicit `read_parquet`
  file lists are available only on the single-table path.

The reader builds a dimension hash table before starting the fact workers.
It then chooses a probe method using the selected keys.

* If the keys fill an integer interval and each occurs equally often, a
  scalar query can use a range check and a single accumulator per worker.
  The reduction multiplies the counts and sum by the common multiplicity.
* If the interval spans at most 131,072 values, a lookup table can
  represent holes with zero. Scalar queries still require equal
  multiplicity and use one accumulator. With one row per selected key,
  grouped queries map keys to compact group numbers. Many keys may map
  to the same attribute, including the separate NULL group. Every
  present key gets a nonzero reference.
* For a wider span, including both signed endpoints, the reader searches
  the shared dimension table. With equal multiplicities a scalar query
  still needs just one accumulator per worker. For grouped queries with
  unique keys, each entry points directly to its output group. Values
  far apart no longer force per-key aggregation.
* For unequal multiplicities or a grouped query with duplicate keys,
  each worker keeps counts, a signed 128-bit sum and extrema
  per matched key. Scalar reduction uses the exact multiplicity of each
  key. Grouped reduction visits the stored dimension rows so one key
  can contribute to several groups.

All paths avoid materializing the joined rows. See the [memory
layout](../MEMORY.md#choosing-a-probe-after-dimension-filtering),
[key transformations and timings](../../benchmarks/results/sparse/README.md)
and [earlier tests](../../benchmarks/results/sql-compact/README.md).

## Single-table predicates

- Compare a column with a literal using `=`, `<>`, `!=`, `<`, `<=`,
  `>` or `>=`. Integer literals are signed base-10 values in the
  INT64 range. A minus sign must touch the first digit.
- Use inclusive integer `BETWEEN lo AND hi` and homogeneous `IN (...)`
  lists. Positive integer lists above 16 non-NULL members can use an
  exact signed set. Adding NULL to a positive WHERE list adds no matches.
  A list containing only NULL matches no rows.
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
- The native and counted-file frontends budget 128 KiB including the
  terminating NUL. They reserve token, predicate and output storage
  from that budget. A file-argument query takes at most 65,535 paths.
  OS argument and stack limits
  also apply. SQL strings cannot contain NUL. One optional final
  semicolon is allowed. Comments and multi-statement scripts are unsupported.
- The [wide-plan regression](../../tests/sql/plan_cases.py) covers 60,000
  integer list members, 10,000 aggregate outputs, and join predicates
  on both keys. These are tested sizes. The [indexed reader](analytics/README.md)
  has a different SQL protocol and can combine many input measures. Older
  explicitly selected readers keep their original limits.
- The [physical reader limits](../../README.md#exact-countdistinct) on
  key tables, byte arenas and individual page layouts still apply.
  The [default argument reader](external/README.md) can spill exact
  distinct counts, grouped distinct measures, signed and byte-key
  frequencies, composite frequencies and complete join groups. An
  individual byte key must still fit in 1 MiB. Reject partial output
  on any failure.
- General row projection, arbitrary arithmetic, casts and expressions,
  `HAVING`, general joins, subqueries, CTEs, set operations and window
  functions are tracked in the [roadmap](../../PLAN.md).

## Streaming file lists

The one-shot [`--files-from` reader](stream/README.md) binds `t` once and
streams a counted file list independently of the argument limit. It
supports scalar aggregates on one measure, and `COUNT(*)` grouped by one
signed integer with optional ranking. It writes partial counts to local
scratch only after the configured number of non-NULL keys is exceeded.
The [end-to-end results](../../benchmarks/results/stream/README.md) include
a million logical files, 65,537 distinct files and 1.5 million groups.

## Implementation and checks

[reader.hex](reader.hex) and [frontend.hex](frontend.hex) still reproduce
the measured single-table image. The [default build](join/source.sh)
also includes the [join planner](join/plan.hex) and the existing
[grouped kernel](../join-by.hex) with [SQL entry and output paths](join/kernel.hex).
The [shared reader](join/compact/README.md) calls routines already in the
single-table scan, including the Zstandard decoder. It keeps the
[buffered path](join/buffered.hex) that shares row groups for up to
16 fact files, reuses Snappy decoding and batches complete CSV rows.

The text build uses the shared SQL frontend and join code. It changes
the Zstandard match copy and the path from text dictionary entries to
grouping records. See the [single-CPU comparison](../../benchmarks/results/analytics/strings.md)
for both codecs and the [instruction checks](../../tests/sql/text_layout.py)
for the changed reader words.

The sparse build keeps the text scan and frontend intact. It changes
join lookup and aggregation in the [packed kernel](join/compact/README.md).
The SQL grammar, worker count and key-count limits are unchanged.

The [adaptive reader](adaptive/README.md) keeps that SQL grammar and
adds a bounded fallback for a single integer grouping key with `COUNT(*)`
and for inner aggregate joins. A fitting input does not require scratch.
Supply `--scratch-mib M` or `--max-replays N` with one direct query to
limit local file lengths or additional scan attempts. The prompt uses
256 MiB of scratch and unrestricted replays.

The [external core](external/README.md) adds exact distinct
sets, grouped key-measure pairs and byte and composite frequencies.
The native reader can append excess signed keys and pairs to private
partition logs during the scan. Workers reduce independent partitions
in parallel. If the shared table still fills, a new scan can produce
sorted runs after releasing the initial log. Use `--spill-rows K` on a single
eligible `-q` statement to start in this bounded mode, even with
`--max-replays 0`. These modes require stable, immutable files.

The default is [`bin/zeroduck`](native/README.md), 88,472 bytes. Set
`ZERODUCK_SQL_READER` on the `./zeroduck` adapter to select a raw control
for a one-shot query or the prompt. Each control has its own cache in
`.build`. The standalone executable is independent of this environment variable.

| Selection | Source flag for `bash engine/sql/join/source.sh` | Executable | Bytes |
|---|---|---|---:|
| `external` (raw core) | `--external` | `zeroduck-external` | 85,056 |
| `adaptive` | `--adaptive` | `zeroduck-adaptive` | 79,216 |
| `sparse` | `--sparse` | `zeroduck-sparse` | 74,672 |
| `text` | `--text` | `zeroduck-text` | 74,204 |
| `shared` | `--shared` | `zeroduck-shared` | 74,204 |
| `decoder` | `--decoder` | `zeroduck-decoder` | 78,404 |
| `buffered` | `--buffered` | `zeroduck-joins` | 82,576 |
| `baseline` | `--bounded` | `join-bounded` | 82,576 |

For historical benchmark reproduction, calling the composition script
without a flag still selects `--shared`. The script selects directly authored
hex words. Bash supplies line framing for the prompt. The standalone CLI
accepts file arguments directly. Only the executable handles SQL tokens,
schema binding, physical plan selection, page scans and result formatting.
The first footer supplies the fact schema. For joins, the reader also
binds the dimension footer. Once a plan is bound the engine releases
those mappings and enters the scan with native descriptors and the
original ordered paths. It checks subsequent schemas as it scans.
The benchmark does not precompute a SQL plan.

See the [memory map](../MEMORY.md#sql-executable), [frontend proofs](../../verification/README.md#sql-frontend-and-workers),
[join proofs](../../verification/README.md#sql-inner-joins) and timing
results for [the shared and buffered readers](../../benchmarks/results/sql-compact/README.md).

```sh
bash tests/sql/layout.sh
.venv/bin/python tests/sql/check_queries.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_joins.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_join_codec.py --reader .build/zeroduck-external
.venv/bin/python tests/check_repl.py
# With the optional verification tools installed
.venv/bin/python tests/sql/check_plans.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_join_plans.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_join_range.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_join_attributes.py --reader .build/zeroduck-external
.venv/bin/python tests/sql/check_join_worker.py --reader .build/zeroduck-external
.venv/bin/python verification/sql.py
.venv/bin/python verification/joins.py --external --with-emulation
.venv/bin/python tests/sql/check_external.py
.venv/bin/python -B workspace/check.py external-boundaries external-report model-external
```
