# Analytical SQL on an immutable Parquet index

The opt-in `--analytics` path runs SQL on one table locally or on a
dedicated Linux ARM64 worker pool. A [two-table join](#local-inner-join)
is available locally. Both modes bind the query to immutable table snapshots.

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

## Local inner join

Try `bash benchmarks/analytics/qualify.sh --example-join`. It runs the
original Q12 SQL on six tiny files with NULLs and duplicates. Expected
CSV is `"MAIL",5,11` and `"SHIP",7,17`. A quoted second argument runs
your own query against those tables.

With compatible line items and orders, publish each table to the same
directory and select both snapshots for the query.

```sh
./zeroduck --publish-analytics --table lineitem --index l_shipmode \
  --objects lake --pin items-v1.json lineitem/*.parquet
./zeroduck --publish-analytics --table orders --index o_orderpriority \
  --objects lake --pin orders-v1.json orders/*.parquet
./zeroduck --analytics --objects lake --pin items-v1.json \
  --lookup-pin orders-v1.json --lookup-mib 64 --stats -q \
  "SELECT l_shipmode, o_orderpriority, COUNT(*), SUM(l_quantity)
     FROM lineitem JOIN orders ON l_orderkey = o_orderkey
    WHERE l_shipmode IN ('MAIL', 'SHIP')
    GROUP BY 1, 2 ORDER BY 1, 2"
```

* `--lookup-pin` picks the side that must fit in memory. Each query
  loads only its referenced fields plus the join key. Every matching
  row contributes, even when a key occurs several times on both sides.
  NULL keys never match. The main pin streams in batches and can use
  its indexed field to skip row groups.
* SQL table order and the order of the two keys are independent of pin
  order. Use one `[INNER] JOIN ... ON key = key` or a comma pair with the
  equality first in WHERE. Put other filters in WHERE. In the comma form
  use AND after the key comparison and parenthesize any OR underneath it.
  This prevents pruning rows permitted by a top-level OR.
* Join keys must be signed INT32 or INT64. Use different table names and
  unique field names across both tables, up to 62 fields total. Qualified
  column names, table aliases, extra ON clauses, composite keys and outer
  joins are outside this path. Select pins from consistent snapshots. A
  cross-table transaction or a shared commit timestamp is not checked.
* The native binder identifies both sides, key types, the fields to read
  and safe posting keys. Python verifies both roots, budgets their reads
  together and frames the selected compressed columns. It sends a single
  boundary marker after the last lookup batch. `qa-exec` decodes and
  joins the rows, evaluates predicates and builds the aggregate states.
  The join is local to one scan process. Passing `--worker-pool` with a
  lookup pin fails before any remote request.
* `--lookup-mib` reserves 1–64 MiB (default 64) for the saved rows.
  Heads cost another 4 MiB. Each saved row uses 12 bytes for its key and
  predecessor. Every additional selected field costs a validity byte.
  A defined number or date adds eight bytes and a defined string adds
  four bytes plus its UTF-8 length. Text is copied before the next batch
  overwrites the vectors. Full keys are compared after hashing. Worst-case
  collisions can still make a probe walk a long chain.
* An oversized lookup stops the query. Only grouping can spill to local
  disk. The single scan's combined partial result must fit in 4 MiB
  even when group state was spilled. No result is sent to the caller
  after a capacity error. The persistent table indexes are unchanged.

On the [full SF1 Q12 query](../../../benchmarks/results/analytics/local.md),
the key and order priority from 1.5 million orders took 38,099,829 bytes
of row space. A 36 MiB allowance failed cleanly. The query ran at 37 MiB
and returned both expected shipping groups.

## What the plan can express

| Operator | Supported here |
| --- | --- |
| Input | One immutable flat table with up to 63 named INT32, INT64, DATE, DECIMAL or UTF-8 string fields. Optional columns are supported. Use unique lower-case ASCII names starting with a letter or underscore. |
| WHERE | Up to 16 predicate leaves per Boolean program, 64 literals in total. Parentheses, NOT, AND and OR use SQL three-valued logic. Compare fields with literals or compatible fields. Supports `IS [NOT] NULL`, `[NOT] BETWEEN`, `[NOT] IN` with up to 16 items, `starts_with` and `contains`. Text comparisons use bytes. |
| Projection | Up to four scalar outputs, or up to four grouped keys followed by up to eight measures. Checked `+`, `-`, `*`, parentheses, numeric casts and a searched `CASE WHEN … THEN … [ELSE …] END` with one condition per CASE. CASE can nest. Only the selected arm is evaluated. Explicit `AS` aliases must be unique and must not shadow a source field. |
| Aggregates | `COUNT(*)`, `COUNT(expr)`, numeric `SUM` and `AVG`, numeric or date `MIN` and `MAX`. Group in select-list order. Use aliases or ordinals for complex expressions. A scalar aggregate on empty input returns a row with zero counts and NULL for undefined measures. |
| HAVING | One projected numeric measure compared with a constant representable at the measure's scale after the global merge. |
| Ranking | Ascending order by a prefix of the grouped keys can stream without LIMIT. Other supported rankings use one selected expression, ASC or DESC, optional ascending tie breakers in key order, NULLs last, with LIMIT 1–4,096. Include tie breakers for reproducible boundary rows. |
| Other SQL | Distributed joins, DISTINCT, DOUBLE columns, general functions, division, window functions and arbitrary ORDER BY remain outside this path. The [existing workers](../exchange/README.md) separately handle a subset of joins and distinct counts. |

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

The three [literal programs](build.sh) together occupy **25,360 ELF bytes**
(8,736 for binding, 752 for routing and 15,872 for execution). The number
excludes Python, the launcher, publication tools, TLS and container layers.
Python manages object identities, page streams, range grants, flow control,
scratch files and the test harness. SQL parsing, predicate evaluation,
Parquet value decoding, join execution, arithmetic, grouping, ranking and CSV production
are hand-authored ZeroLang machine code. DuckDB is a test control.

## Compression and text keys

The writer sets compression in each Parquet column chunk. A range read
fetches those stored bytes. Both index publication and query workers decode
V1 pages with the [same native code](executor-source.sh). Ordinary Zstandard
frames may use raw, RLE or compressed blocks with Huffman literals and FSE
sequences. Frames with checksums, external dictionary IDs or skippable
headers are outside this subset. A Parquet dictionary of column values is
independent of a Zstandard dictionary.

String `IN` uses length and exact byte equality. A mismatch in length
rules out a literal before reading its contents. For matching lengths
of 4…8, the first and last four bytes cover the whole string, even
when they overlap. Other matching lengths use the general comparison.
After exhausting the list, a NULL alternative still makes a miss unknown.
The [four-way comparison](../../../benchmarks/results/analytics/strings.md#checking-text-membership)
includes a join that never calls this filter.

For example, file A can call `North district` value 3 while file B calls it
value 8. Each worker resolves these references before counting. The
[grouping code](keys.hex) compares tags and payloads directly for NULL,
integers and strings of at most eight bytes. On the first longer string per
grouping field it can opt into a local table when the dictionary has at most
16,384 entries and at least four rows per entry on average. This is a reuse
estimate. It needs no sampling or per-query configuration. The choice stays
fixed through page changes and spill, including a switch to PLAIN pages.

* Equal length and all bytes must match before two labels share an ID.
  The frame number and value address bound memoized lookups to one frame.
  Local IDs occupy a private tag rejected by the wire validator.
* The existing 112 MiB arena holds 32,768 labels in MiB 109–111, then a
  65,536-slot lookup table and a 512 KiB memo in the last MiB. After the
  table fills, existing IDs stay valid and new labels keep their bytes.
* Workers restore text before sorting spill runs or sending results. The
  merger groups single labels directly and can assign its own IDs to
  repeated components of compound keys. This preserves exact ordering
  and the worker protocol. The 4 MiB reply limit still applies.

The [measurements](../../../benchmarks/results/analytics/strings.md)
separate direct SQL from the indexed analytical command.

## Limits and failure behavior

| Resource | Default or boundary |
| --- | --- |
| Parquet input | Up to 98,000,000 bytes, 64 row groups and a 65,535-byte footer per file. Up to 1,048,576 rows and 8 MiB of encoded columns per row group. Flat V1 PLAIN and dictionary pages with RLE levels. Uncompressed, Snappy and a [subset of Zstandard](#compression-and-text-keys). |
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
