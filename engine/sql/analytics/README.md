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

* `--lookup-pin` selects the build side. Each query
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
  unique active field names across both tables. Qualified
  column names, table aliases, extra ON clauses, composite keys and outer
  joins are outside this path. Select pins from consistent snapshots. A
  cross-table transaction or a shared commit timestamp is not checked.
* The native binder identifies both sides, key types, the fields to read
  and safe posting keys. Python verifies both roots, budgets their reads
  together and frames the selected compressed columns. The native worker
  confirms each complete build before the first probe GET. The join runs
  locally, one build window at a time. Passing `--worker-pool` with a
  lookup pin fails before any remote request.
* Each build has 64 MiB for saved rows by default. An explicit
  `--lookup-mib` of 1–64 requires the build to fit in one pass.
  Heads cost another 4 MiB. Each saved row uses 12 bytes for its key and
  predecessor. Every additional selected field costs a validity byte.
  A defined number or date adds eight bytes and a defined string adds
  four bytes plus its UTF-8 length. Text is copied before the next batch
  overwrites the vectors. Full keys are compared after hashing. Worst-case
  collisions can still make a probe walk a long chain.
* Without an explicit cap, the one recoverable overflow is a native
  build-full signal **before any probe or partial output**. Bisect the
  disjoint build row interval, retry each half and rescan the same probe.
  Every matching pair belongs to one build interval. Failed builds and
  repeated reads count against the same GET, byte and time limits. The
  128 MiB plus one byte case took five builds and three probe passes.
  A single oversized row, a later failure or a depleted grant still
  stops the query. No object-storage writes are involved.

On the [full SF1 Q12 query](../../../benchmarks/results/analytics/local.md),
the key and order priority from 1.5 million orders took 38,099,829 bytes
of row space. A 36 MiB allowance failed cleanly. The query ran at 37 MiB
and returned both expected shipping groups.

## What the plan can express

| Operator | Supported here |
| --- | --- |
| Input | Flat signed integers, small unsigned integers, DATE, DECIMAL and UTF-8 strings. The binder pages the physical schema and packs active fields separately from SQL. Names use ASCII case folding. Double quotes support spaces and doubled quotes. |
| Validity | COUNT and null tests for DOUBLE, FLOAT, Boolean, binary and selected fixed-width encodings. New pins support outer null tests and counts on LIST and STRUCT. Field access, list operations and indexing those types are unsupported. |
| WHERE | SQL three-valued parentheses, NOT, AND and OR. Literal or compatible field comparisons, `IS [NOT] NULL`, `[NOT] BETWEEN`, `[NOT] IN`, `starts_with` and `contains`. IN lists above 16 lose that posting shortcut and keep full row checks. |
| Projection | Project expressions or combine grouping keys and measures within the statement budget. Checked `+`, `-`, `*`, parentheses, numeric casts and searched CASE with one condition per CASE. Only the selected arm is evaluated. Explicit aliases must be unique and cannot shadow a source field. |
| Aggregates | `COUNT(*)`, `COUNT(expr)`, numeric `SUM` and `AVG`, numeric or date `MIN` and `MAX`. Group in select-list order. Use aliases or ordinals for complex expressions. A scalar aggregate on empty input returns a row with zero counts and NULL for undefined measures. |
| HAVING | One projected numeric measure compared with a constant representable at the measure's scale after the global merge. |
| Ranking | Ascending order by a prefix of grouped keys can stream. Other supported rankings use one selected expression, ASC or DESC, optional ascending tie breakers in key order and NULLs last. Ranking can spill with or without a positive LIMIT. Specify tie breakers for reproducible results. |
| Other SQL | Distributed joins, DISTINCT, floating-point arithmetic, general functions, division, windows and arbitrary ORDER BY are open. The [exchange readers](../exchange/README.md) have separate join and distinct operators. |

### Planning capacity

The SQL wire format allows 65,535 UTF-8 bytes plus a terminator.
The header gets 4 KiB and pooled names get 192 KiB, independent of
SQL length. The wire format pads shorter statements to 16 KiB. Each active
field has a separate 64-byte entry. Unused fields need no entry.
The 20 MiB binder processes names in windows, then emits field metadata
in 4,096-entry pages. Field numbers start at one. Join sides share the
active column allowance.

The [wire checks](../../../benchmarks/analytics/qa_wire.py) derive
32,768 descriptors per array from the maximum statement and the shortest
list item plus separator. This covers fields, outputs, predicates and
literals. The scalar program gets 1 MiB. The nesting budget remains
1,024 levels and CASE uses a level. An invalid bind emits no plan.
Individual rows, transport grants and temporary disk have their own
checks. These bounds still apply even if the SQL fits.

The [wide plan tests](../../../tests/sql/indexed_plans.py) exercise
4,097 physical fields, 32,750 output expressions, 32,720 list values,
7,201 conditions and nullable columns on both sides of a join. These
are separate trials. The engine evaluates one plan for all outputs,
preserving row order, aggregate groups and NULLs.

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

## Where the work happens

1. **Publish.** The trusted writer records schema, physical identities,
   page extents and checksums. It splits large files into immutable
   segments and uses multiple 64-group windows per file. Long page lists
   are reconstructed from authenticated chunks. Groups too large for
   the ordinary scan frame, or using recognized alternative encodings,
   can be rewritten in smaller pieces. The writer re-reads and compares
   **every** column of each conversion before publishing.
   For LIST, STRUCT and binary in an oversized single row it also writes
   an authenticated presence chunk. It verifies each null position
   against the original column. A present list with zero entries counts
   as one. So does a present struct with only null children. The reader
   can request this separate data object only for a validity-only field.
   Reading an unrelated field skips that object.
   Native posting codes are checked independently with PyArrow. A large
   indexed column can reach the producer in bounded pieces, so a missing
   key can still skip that group after publication. Verified
   batches of up to 131,072 distinct keys enter a local SQLite workspace.
   Repeated masks are combined by bitwise OR. When the workspace fills,
   abandon the incomplete posting trees and require a full scan.
   The root is installed after its children. This builds a new snapshot.
   Incremental Iceberg maintenance of ZQA1 is still open.
2. **Bind.** `qa-bind` discovers referenced names when necessary. The
   driver authenticates the full schema and projects physical ordinals
   into the compact active schema. An 8 KiB base plan carries optional
   arrays for wider projections, expressions and field information.
   Workers rebind the statement and check the plan digest before scanning.
   A rejected query can cost index reads but fetches no data columns.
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
   Small replies can use a single message. Large replies travel directly
   in complete record batches up to 64 KiB or one checked wider record
   per frame. Synchronous handoff slows
   upstream reads when the merger is busy. No remote scratch is needed.
5. **Finish.** The coordinator incrementally merges partial records. It
   propagates counts of defined values, signed 128-bit totals, minima and
   maxima. It divides by the global count for AVG, so a worker seeing one
   value does not carry the same weight as one seeing a thousand. Exact
   rational comparisons precede decimal formatting. HAVING and the bounded
   ranking heap see complete groups, including groups split across runs.

The three [literal programs](build.sh) together occupy **29,664 ELF bytes**
(9,792 for binding, 752 for routing and 19,120 for execution). The number
excludes Python, the launcher, publication tools, TLS and container layers.
Python manages object identities, page streams, range grants, flow control,
scratch files and the test harness. SQL parsing, predicate evaluation,
Parquet value decoding, join execution, arithmetic, grouping, ranking and CSV production
are hand-authored ZeroLang machine code. DuckDB and Iceblood are test controls.

## Compression and text keys

The writer sets compression in each Parquet column chunk. A range read
fetches those stored bytes. Both index publication and query workers decode
V1 pages with the [same native code](executor-source.sh). Ordinary Zstandard
frames may use raw, RLE or compressed blocks with Huffman literals and FSE
sequences. Frames with checksums, external dictionary IDs or skippable
headers are outside this subset. A Parquet dictionary of column values is
independent of a Zstandard dictionary.

During publication the writer checks the frame prefix even on columns
outside the index. A checksummed frame takes the verified rewrite path.
The trusted decoder must be able to read the input, including its checksum,
before a new pin is returned. Republish older snapshots to gain the checks,
the presence chunks and the larger single-row range hashes.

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
* The 162 MiB execution arena includes the compact dictionary for
  32,768 labels, a lookup table and a memo. On saturation, new short
  labels keep their bytes. Labels longer than 56 bytes use separate
  chains. A 31 MiB arena holds their exact bytes plus 16 bytes per
  distinct value. Additional extents use the stage's scratch grant.
* Internal offsets stay private. A worker sends long keys in continuation
  records followed by the keyed row. The merger checks field type, byte
  counts and task boundaries before interning in its own arena. A text
  task holds the merge input from its first record through its delimiter.
  Scans can overlap even when delivery has to wait.

The [measurements](../../../benchmarks/results/analytics/strings.md)
separate direct SQL from the indexed analytical command.

## Limits and failure behavior

| Resource | Default or boundary |
| --- | --- |
| Parquet input | 98,000,000 bytes per stored segment, 64 groups per mask. The writer can split either. Ordinary groups have up to 1,048,576 rows, 8 MiB encoded, a 9 MiB frame and a 64 MiB vector budget. Single-row exceptions still have to fit the selected scan and vector grants. |
| Read tasks | Up to 16 groups or 12 MiB selected per ordinary task. Larger single rows get a separate task. Every range stays within 8 MiB. The worker verifies each range and the combined column hash. |
| Single row | A shared 73 MiB holds the frame and vectors. The frame includes column and page headers. Vectors start at the larger of 9 MiB or the frame length rounded up to 16 bytes. Add nine bytes per selected column and the decoded payloads of compressed pages. The reader refuses an oversized projection before issuing its data requests. |
| Request | Split a batch before signing when a request could exceed 1,024 grants, a 1 MiB job description or 3,000,000 bytes on the wire. Individual groups still have to fit. |
| Compute | Up to four readers and one coordinator. Reserve 256 MiB and 32 descriptors per slot. `--memory-mib` and `--descriptors` reduce admission. Enforcing process memory still needs deployment controls. |
| Temporary disk | `--scratch-mib 160` shared across active slots. Local workers take equal whole-MiB shares. Dedicated worker grants are additionally capped at 48 MiB. The merger takes the balance. Zero forbids spill. `--groups` requests a power of two from 2 to 32,768, default 4,096. Wide rows lower the actual resident count. |
| Run merging | Ordinary rows use 256 cursors and 16-way consolidation. Rows wider than 64 KiB use eight cursors and 8-way consolidation within the same 16 MiB. A second pass can require twice the stored run bytes. Label, ranking and result files also consume local scratch. The receipt reports file sizes, not cumulative device writes. |
| Network | By default 64 MiB and 16,384 reads of index pages, 4 GiB and 32,768 data reads, 512 MiB of worker exchange. The old small-reply envelope can switch to streaming when the full reservation would not fit. ZQW2 charges the request, every compressed or raw frame and final receipt against the lane's grant. |
| Output | Streamed partials by default. The CLI keeps 8 MiB of final CSV in memory and stages additional bytes on local disk before delivery. A caller requesting in-memory bytes only retains the 8 MiB ceiling. Explicit `--partial-mib` and `--output-mib` remain hard limits. |
| Query | Default deadline 180 seconds. Expired deadlines, missing ranges, corrupted replies, arithmetic overflow and exhausted grants stop the query. See [planning capacity](#planning-capacity). |

See the [capacity register and differential checks](../../../benchmarks/analytics/CAPACITY.md)
for edge cases, failure controls, measured limits and unmeasured cases.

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
