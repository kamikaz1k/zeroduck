# Analytical SQL on an immutable Parquet index

The opt-in `--analytics` path uses one schema-bound plan for local files and
a dedicated Linux ARM64 worker pool. The query is SQL. You do not need to
supply a list of row groups, a predicate template or a partial aggregate.

## A small example

From the repository root with the [workspace tools](../../../workspace/README.md)
and [Linux runtime](../../../benchmarks/scatter/README.md) ready, run

```sh
bash engine/sql/analytics/build.sh
bash benchmarks/analytics/qualify.sh --example
```

This makes four disposable sales files, indexes them, runs the query in
Linux, and removes its fixtures. On a development Mac it uses the existing
Apple Linux guest. To try another query, pass a quoted statement as the last
argument.

```sh
bash benchmarks/analytics/qualify.sh --example \
  "SELECT region, count(*), sum(revenue * quantity)
     FROM sales
    WHERE region IN ('US','UK') AND starts_with(extra,'k/')
    GROUP BY 1 HAVING count(*) > 5 ORDER BY 3 DESC, 1 LIMIT 10"
```

For a date and price query on 213 synthetic line items, use

```sh
bash benchmarks/analytics/qualify.sh --example-dates \
  "SELECT l_shipmode, COUNT(*), SUM(l_extendedprice * l_discount) AS revenue
     FROM lineitem
    WHERE l_shipdate >= DATE '1994-01-01'
      AND l_shipdate < DATE '1994-01-01' + INTERVAL 1 YEAR
      AND (l_discount BETWEEN .05 AND .07 OR l_quantity < 10)
    GROUP BY 1 ORDER BY 1"
```

The fixture has NULLs, negative prices and dates before 1970. The
[full-size comparison](../../../benchmarks/results/analytics/lineitem.md)
uses eight generated SF1 files and the exact Q1 and Q6 statements.

On Linux ARM64 you can also use your own compatible files. Publication
copies and verifies the selected files and builds an immutable directory.
Allow disk space for those copies, index pages and the publication
workspace. Use a new pin filename for each publication. Readers using a
previous pin keep seeing its snapshot.

```sh
./zeroduck --publish-analytics --table sales --index region \
  --objects lake --pin sales-v1.json part-*.parquet

./zeroduck --analytics --objects lake --pin sales-v1.json --stats -q \
  "SELECT region, product_category, SUM(revenue), AVG(quantity)
     FROM sales
    WHERE region IN ('US','UK') AND revenue > 100
    GROUP BY region, product_category
   HAVING SUM(revenue) > 10000
    ORDER BY SUM(revenue) DESC, 1, 2 LIMIT 20"
```

CSV goes to stdout after the entire query succeeds. There is no header.
A bare empty field means SQL NULL. Text is always quoted, including the
empty string. The optional JSON receipt goes to stderr. Use `--no-index` to
scan the pinned inventory without posting-list pruning. It still checks
column hashes. Publication and queries are separate actions.

## What the plan can express

| Operator | Supported here |
| --- | --- |
| Input | One immutable flat table with up to 63 named INT32, INT64, DATE, DECIMAL or UTF-8 string fields. Optional columns are supported. Use unique lower-case ASCII names starting with a letter or underscore. |
| WHERE | Up to 16 predicate leaves per Boolean program, 64 literals in total. Parentheses, NOT, AND and OR use SQL three-valued logic. Compare fields with literals or compatible fields. Supports `IS [NOT] NULL`, `[NOT] BETWEEN`, `[NOT] IN` with up to 16 items, `starts_with` and `contains`. Text comparisons use bytes. |
| Projection | Up to four scalar outputs, or up to four grouped keys followed by up to eight measures. Checked `+`, `-`, `*`, parentheses, numeric casts and a searched `CASE WHEN … THEN … [ELSE …] END` with one condition per CASE. CASE can nest. Only the selected arm is evaluated. Explicit `AS` aliases must be unique and must not shadow a source field. |
| Aggregates | `COUNT(*)`, `COUNT(expr)`, numeric `SUM` and `AVG`, numeric or date `MIN` and `MAX`. Group in select-list order. Use aliases or ordinals for complex expressions. A scalar aggregate on empty input returns a row with zero counts and NULL for undefined measures. |
| HAVING | One projected numeric measure compared with a constant representable at the measure's scale after the global merge. |
| Ranking | Ascending order by a prefix of the grouped keys can stream without LIMIT. Other supported rankings use one selected expression, ASC or DESC, optional ascending tie breakers in key order, NULLs last, with LIMIT 1–4,096. Include tie breakers for reproducible boundary rows. |
| Other SQL | Joins, DISTINCT, DOUBLE columns, general functions, division, window functions and arbitrary ORDER BY remain outside this path. The [existing workers](../exchange/README.md) separately handle a subset of joins and distinct counts. |

### Dates and money

* DATE uses a Parquet INT32 day count. Literals accept ISO dates from
  0001-01-01 through 9999-12-31, either `DATE '…'` or `CAST('…' AS DATE)`.
  A literal may add or subtract a whole DAY, MONTH or YEAR interval. Month
  and year shifts clamp to the last valid day. Timestamp and time zone
  semantics are outside this reader.
* DECIMAL supports 1–18 digits, scale 0 through precision, using Parquet
  INT32, INT64 or fixed-width big-endian coefficients of 1–8 bytes. All
  files in one pin must agree on the physical representation. INTEGER,
  BIGINT and DECIMAL casts check the destination range. Fractions round
  to nearest, with ties away from zero, when explicitly reducing scale.
* Arithmetic keeps scaled integers. A product adds scales. Row expressions
  reject scales above 18 or decimal coefficients of magnitude 10^18 or
  greater. Some expressions DuckDB can evaluate at higher precision fail
  here. SUM and the numerator for AVG use checked signed 128-bit totals.
  We compare exact decimal results without a floating-point conversion
  and validate AVG separately as a floating-point result.
* A statement must also fit its 8 KiB plan. The parser limits Boolean
  nesting to 16 and scalar nesting to 24 levels. Text, CASE expressions
  and other scalar operations share the plan's variable-length space.

## Where the work happens

1. **Publish.** The writer reads Parquet metadata and emits the ordered
   schema, the original footer, column byte ranges, checksums, page
   boundaries and file identities into a paged catalog. The native reader
   emits a routing code for each defined value of the indexed field.
   PyArrow independently checks the number of values and the distinct
   routing codes per row group. A disagreement aborts publication. A
   group that is all NULL, deliberately excluded or too wide for the
   posting budget enters the mandatory scan list. The root is written
   after its children. The local CLI installs a fresh pin with an exclusive
   link. This publisher builds a new snapshot. Incremental Iceberg
   maintenance of this layout remains open.
2. **Bind.** `qa-bind` parses the SQL once on the coordinator against the
   schema from the pinned root. Its 8 KiB plan has field numbers, widths,
   expression descriptors, predicates, literals, projection bits and
   aggregate-state offsets. No pointers cross machines. The driver sends
   the statement, schema and plan fingerprint with each task. The worker
   independently binds them and checks the fingerprint before scanning.
   Bad SQL can cost an index root GET. It causes no Parquet reads.
3. **Route.** The binder chooses one safe indexed equality or membership
   list from a conjunction. Signed integers, day counts and scaled
   coefficients use the low 32 bits. Strings
   use a 32-bit hash of the UTF-8 bytes. `qa-route` selects postings and
   unions the masks for each file with its mandatory mask. Duplicate keys
   and overlapping groups do not multiply reads. A collision such as
   `'Aa'` and `'BB'` only admits extra candidates. Negation and OR can
   disable pruning. A condition inside CASE cannot restrict the input.
   The scanner evaluates the full
   predicate on each row before computing projected arithmetic.
4. **Execute.** Each task gets only the selected contiguous column ranges.
   The scan checks their hashes, decompresses the supported pages, handles
   definition levels, builds typed keys and folds the projected measures.
   A full hash table becomes a sorted run in an anonymous local file.
   Scans and the final merge share the same native program `qa-exec`.
   A worker sends one bounded direct reply. Returning raw projected rows
   can exhaust that reply sooner than returning grouped results.
5. **Finish.** The coordinator incrementally merges partial records. It
   propagates counts of defined values, signed 128-bit totals, minima and
   maxima. It divides by the global count for AVG, so a worker seeing one
   value does not carry the same weight as one seeing a thousand. Exact
   rational comparisons precede decimal formatting. HAVING and the bounded
   ranking heap see complete groups, including groups split across runs.

The three [literal programs](build.sh) together occupy **18,768 ELF bytes**
(8,336 for binding, 752 for routing and 9,680 for execution). The number
excludes Python, the launcher, publication tools, TLS and container layers.
Python manages object identities, page streams, range grants, flow control,
scratch files and the test harness. SQL parsing, predicate evaluation,
Parquet value decoding, arithmetic, grouping, ranking and CSV production
are hand-authored ZeroLang machine code. DuckDB is a test control.

## Limits and failure behavior

| Resource | Default or boundary |
| --- | --- |
| Parquet input | Up to 98,000,000 bytes, 64 row groups and a 65,535-byte footer per file. Up to 1,048,576 rows and 8 MiB of encoded columns per row group. Flat V1 PLAIN and dictionary pages with RLE levels and Snappy or no compression. |
| Working set | Bounded, checked decoding arena. A valid compressed row group can still exceed decoded-vector space. A single file's inventory descriptor has to fit one 256 KiB page. Text in a projected or grouped key has a 56-byte limit. |
| Compute | Up to four readers plus one coordinator. The scheduler reserves 256 MiB and 32 file handles per slot. `--memory-mib` and `--descriptors` reduce admission. A local process needs at least two slots. These reservations rely on deployment limits for enforcement. |
| Temporary disk | `--scratch-mib 160` shared across active slots. Up to 48 MiB per reader and 64 MiB for the final merge. `--scratch-mib 0` disables spill. `--groups` is a power of two from 2 to 32,768, default 4,096. At most 256 sorted runs per native invocation. |
| Network and output | By default 64 MiB of index pages, 4 GiB of Parquet, 512 MiB of worker messages, 4 MiB per decoded partial and 8 MiB of final CSV. The transport reserves the maximum possible send and reply before dispatch and releases unused space on receipt. |
| Query | One UTF-8 statement below 16,384 bytes. Default deadline 180 s. The complete result must fit. Oversize tasks, unsupported pages, arithmetic overflow, missing ranges, deadline expiry and failed slots stop the query. |

The caller sees a result only after all stages succeed. A failure closes
outstanding direct worker connections. A dedicated worker checks for a
disconnect between reads and watches its native child while it runs. An
already issued storage request can still complete. A network partition
can delay cleanup until the deadline. This mode has no retry ledger or
object-store checkpoint. Query scratch is local and disposable.

## Dedicated endpoints

From Linux ARM64 use `--worker-pool pool.json` in place of `--objects lake`
with a trusted remote ZQA1 pin that includes the storage mode, immutable
run ID and actual object tags. The same [private pool configuration](../../../benchmarks/platforms/README.md)
and a dedicated `/task` endpoint per reader are required. Package both
roles with `benchmarks/platforms/bundle.py --analytics --docker`, adding
`--coordinator` for the coordinator. Serve the worker with `pod.py` behind
the existing authenticated TLS boundary. The benchmark uses a read-only
HTTPS mirror with a private Linux volume. A pin created by the local CLI
addresses local content and cannot be used as a cloud pin by renaming it.

This experimental path assumes a trusted publisher, workers and input
schema. It has separate ZQA1 tickets. ZDR1 readers and the default SQL
reader keep their existing interfaces. Live R2 access, managed deployments
and a second physical host have yet to be checked for these statements.
See the [measurements](../../../benchmarks/results/analytics/README.md)
and [local proof boundaries](../../../verification/analytics_proofs.py).
