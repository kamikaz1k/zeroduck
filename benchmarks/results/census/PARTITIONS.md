# Can a reader skip most of the index?

28 December 2026 · [How to reproduce](../../census/README.md#partitioned-directory) · [Design](../../../INDEX-SCALE.md) · [Prior read controls](CAPACITY.md) · [Summary](partitions.json) · [Raw timings](partitions.json.gz)

**Yes for a localized lookup. The distribution of matches matters more than
the sparsity of the matrix.** On the final CELLxGENE snapshot, a key with one
matching row group needed 73 KB of packed index reads versus 497 KB with the
flat directory. The 60-match key occurred in 21 of the 28 active partitions.
It needed 563 KB packed versus 499 KB flat. Of 21,304 present features,
16,536 (77.6%) appeared in every active partition.

**Decision.** Leave the [resident reader](#checking-the-fast-paths) in
place for a table that fits. Use the packed reader when a node cannot
afford the complete inventory. For a search with [four matching groups](#holding-the-number-of-matches-fixed-on-real-data),
spreading the groups across four partitions doubled cold index GETs but
changed the warm median by less than 9 ms for either engine. The [update
window](#reads-while-waiting) has a much bigger impact on network use.
The 3.60 GB rewrite reached a reader in 28.03 seconds. A selective
query scanning the new files immediately took 142–158 seconds. The
[wait experiment](#waiting-for-the-index-instead-of-scanning-immediately)
shows the trade for both engines.

All 768 R2 SQL answers matched. The 16 local timing checks passed.
Recorded requests cost about $0.044 at list rates. The
[operation ledger](#recorded-network-cost) covers both engines, the
write experiments, scale tests and validation.

[Four configurations](#four-sql-configurations-on-private-r2) ·
[Cache pressure](#preserving-the-fast-path-under-cache-pressure) ·
[Update lag](#update-lag-and-missed-notifications) ·
[Shared connection](#sharing-the-connection) ·
[Scale limits](#how-far-the-directory-scales)

## What a reader requests

The table is the [same unpartitioned Iceberg v2 table](ICEBERG.md). The
experiment reuses its five real snapshots on private R2. No data files
moved and no Iceberg metadata changed. An independent writer consumes a
notification for a snapshot and follows the changed Iceberg manifests.
The writer and reader use separate client state on one machine.

1. The writer assigns each immutable file to one of 32 logical partitions
   by the high bits of its content digest. Membership stays stable for
   unchanged files. No query value influences the partition choice.
2. The writer folds the distinct INT32 keys in each row group into
   compressed posting pages. Each entry is a key plus a bit mask of the
   groups containing it. A second set of masks tells a reader which
   partitions might contain the key. ZeroLang creates and probes the masks.
3. The writer publishes the new pages and child directories first, then
   the immutable snapshot root. A child maps active mask positions to
   files, row groups and split offsets. The root binds these objects to
   the table UUID, snapshot, sequence, manifest list and inventory totals.
   Readers can pin the previous root until they finish.
4. A reader with a pinned Iceberg snapshot fetches the root, checks the
   routing masks, fetches selected child directories and probes their
   posting pages. A file must still be live in the child. The SQL engines
   still evaluate the predicate on the selected Parquet ranges.
   The standalone cold path loads footers only for positive files.
5. Compaction can leave stale positive bits in a reused routing page.
   Live mappings discard retired file positions. On snapshot 5, 3,957
   features opened at least one unnecessary partition, with at most 10
   extra partitions for one key. These checks cost network trips. They
   never add a retired row to the answer.

A partition can reuse routing masks from up to eight generations. Beyond
that, or when new groups contain more than 131,072 distinct keys in a
partition, the writer records a conservative key range. The reader must
check the child for any key inside that range. This bounds the routing
history at the expense of more candidate partitions. The fallback does
not depend on the feature IDs in this dataset.

The host handles Iceberg metadata, range requests, compression, verification
and benchmark scheduling. The SQL engines are the ZeroLang ARM64 reader
and the DuckDB 2.0.1 ARM64 CLI in the same isolated Linux guest. This is an
optional research adapter. There is no change to the release SQL CLI.

## Cold and warm index reads

The flat reader still starts with a complete list of files. The separate
layout stores logical pieces as individual objects. The packed layout
groups changed pages by key into immutable objects, packs changed child
directories in partition order and joins nearby byte requests. It pays for
gaps up to 8 KiB, within the query budget. No prior object is moved. The
reader verifies each requested slice against its own digest.

| Snapshot 5 | Directory | GETs | Received | Cold median | Warm median / p95 |
|---|---|---:|---:|---:|---:|
| One group | Flat | 21 | 497 KB | 577 ms | 0.61 / 4.87 ms |
| | Separate | 9 | 69 KB | 336 ms | 1.52 / 16.81 ms |
| | Packed | 8 | 73 KB | 345 ms | 1.50 / 10.07 ms |
| 60 groups | Flat | 21 | 499 KB | 338 ms | 0.43 / 3.76 ms |
| | Separate | 70 | 532 KB | 1,500 ms | 1.40 / 6.19 ms |
| | Packed | 11 | 563 KB | 471 ms | 0.59 / 4.49 ms |
| All 2,271 groups | Flat | 21 | 497 KB | 441 ms | 0.44 / 2.29 ms |
| | Separate | 76 | 553 KB | 1,278 ms | 1.42 / 8.27 ms |
| | Packed | 11 | 568 KB | 503 ms | 1.41 / 12.81 ms |

Six orders of the three layouts. Each cold trial opens a fresh root with
empty page and directory caches, then repeats the lookup 24 times. All
3,240 repeats across the complete five-snapshot comparison had zero index
GETs. Warm timing includes the ZeroLang call. These timings exclude the
initial catalog pin (105 ms on S5), the flat reader's inventory load (350 ms
on S5), footers, Parquet and SQL. The first two are separate one-off
observations. Six cold trials do not give a reliable tail estimate.
All comparisons use the same warm R2 transport.

**Fewer GETs can still take longer.** The packed reader has dependent
steps. It must first learn the candidate partitions, then resolve their
directories before reading leaf pages. For the scattered search, packing
cut GETs from 70 to 11 and paired latency by 69% compared with separate
objects. The flat directory with its file inventory ready was faster.
The existing in-memory path avoids this work entirely for a small table.

## Four SQL configurations on private R2

We ran the same single-column filter with COUNT and SUM in ZeroDuck
and DuckDB, each with the index and with a scan. The shared adapter
plans which Parquet ranges to read. Each engine is charged for the
**whole fresh transfer**, range planning and its own SQL call through
answer validation. Within one trial the two engines share that download.
No later trial reuses the data. Both engines parse SQL in an already
running guest. These measurements compare pruning under equal access to
the same index. They do not compare the engines' native remote clients.

The 71-file snapshot contains 2,271 row groups. Every full scan read
4,737,193,797 bytes in 660 GETs. First we measured separate directory
objects, then we reran the workloads after packing nearby pieces together.
The two-group scan is common to both since its work is independent of any
index. The remaining scans ran once per version. In each version the
selective indexed figures are medians of six fresh downloads per key and
layout. The all-groups indexed route ran once per version.

### Packed directory

| Matching groups | ZeroDuck scan | ZeroDuck indexed | DuckDB scan | DuckDB indexed | Indexed data / GETs |
|---|---:|---:|---:|---:|---:|
| 1 | 159.63 s | 194 ms | 155.73 s | 194 ms | 2.52 MB / 1 |
| 2 | 201.75 s | 247 ms | 190.02 s | 240 ms | 5.15 MB / 2 |
| 60 | 155.36 s | 4.54 s | 151.38 s | 4.43 s | 139.90 MB / 56 |
| 2,271 | 185.38 s | 151.01 s | 184.89 s | 157.29 s | 4.74 GB / 660 |

Both engines read 97.05% fewer data bytes on the 60-group search. Each
finished about 34 times faster than its own scan here. That comparison
measures using the shared index. It cannot establish a 34× difference
between two engines or two index formats.

**The last row saved zero bytes.** The indexed download took 142.38 s
and the unindexed download took 175.36 s. Both read the identical data.
The 32.98 s difference in transfer time accounts for most of the apparent
gain. No broad-query speedup should be inferred. Likewise, the scans below
were collected at a different time and under a different host load. Compare
layouts using the rotated comparisons instead of subtracting these tables.

### Separate objects, first comparison

| Matching groups | ZeroDuck scan | ZeroDuck indexed | DuckDB scan | DuckDB indexed | Indexed data / GETs |
|---|---:|---:|---:|---:|---:|
| 1 | 192.05 s | 191 ms | 203.75 s | 190 ms | 2.52 MB / 1 |
| 2 | 201.75 s | 305 ms | 190.02 s | 298 ms | 5.15 MB / 2 |
| 60 | 187.81 s | 5.85 s | 200.99 s | 6.02 s | 139.90 MB / 56 |
| 2,271 | 203.26 s | 202.60 s | 204.94 s | 211.38 s | 4.74 GB / 660 |

### Checking the fast paths

Each of the six orders of the three index readers ran once per search.
We alternated which engine ran first. All readers had their respective
index and footer caches warmed. After priming, none needed an extra
index request across the 54 warm trials in either comparison.

| Matching groups | Engine | Resident | Flat | Packed | Paired change vs resident | Paired change vs flat |
|---|---|---:|---:|---:|---:|---:|
| 1 | ZeroDuck | 192 ms | 228 ms | 194 ms | −4.8% | −14.8% |
| 1 | DuckDB | 197 ms | 220 ms | 194 ms | −2.1% | −12.0% |
| 2 | ZeroDuck | 252 ms | 230 ms | 247 ms | −4.8% | +2.4% |
| 2 | DuckDB | 251 ms | 238 ms | 240 ms | −3.6% | −2.0% |
| 60 | ZeroDuck | 4.59 s | 4.43 s | 4.54 s | −1.3% | −0.9% |
| 60 | DuckDB | 4.46 s | 4.49 s | 4.43 s | −0.2% | −0.8% |

Times are medians. Changes use the median of packed time divided by each
control time **in the same round**, minus one. A positive change means
slower. The packed lookup itself cost an additional 0.28, 0.54 and 0.55 ms
over flat in paired medians. Median packed data fetches took 178, 223 and
4,310 ms respectively. The small single-key lookup cost is measurable,
but variations in the transfers dominate the final times. None of the
paired SQL slowdowns exceeded 5%. Six trials give little information about
long tails. For context the worst of the six packed samples was 260 ms,
262 ms and 4.83 s for ZeroDuck, and 252 ms, 270 ms and 5.04 s for DuckDB.

A separate first-query check with a cold packed index and **no file list**
needed 8 index GETs plus 3 metadata requests for the one matching file.
It took 0.91 s through both SQL checks. For 60 groups, 11 index GETs
were followed by 114 metadata requests for 38 files. Both answers were
checked after 6.78 s. The same projected data volumes were read as in
the warm runs. These times include the two SQL calls in sequence. They
start with a pinned snapshot, like the cold index table above. An ID
outside the indexed range required one 11,646-byte root read and 62 ms.
The adapter could return COUNT 0 and SUM NULL without opening a Parquet
file or starting either SQL call.

## Holding the number of matches fixed on real data

We used the original membership lists to find the largest group count
with at least three real feature IDs at both locality extremes. That
count was four. Three features hit one partition and 61 hit four
partitions. We read both flat and packed indexes for all 64. The median
packed index reads were 7 GETs and 71 KB for the localized set and 13 GETs
and 157 KB for the scattered set. The flat reader used 21 GETs for both.
The localized sample is too small for a general distribution claim.

We chose the SQL pair **before timing** by requiring the same Parquet GET
count and minimizing the difference in projected bytes. Neither directory
timings nor the extra partitions opened affected the choice. Both queries
returned COUNT 4 and SUM 4.

| Snapshot 5 | Localized ID 18607 | Scattered ID 2938 |
|---|---:|---:|
| Actual / candidate partitions | 1 / 3 | 4 / 6 |
| Files / row groups | 2 / 4 | 4 / 4 |
| Cold packed index GETs / bytes | 8 / 89,667 | 16 / 166,292 |
| Cold additional header and footer GETs + HEADs | 4 + 2 | 8 + 4 |
| Parquet data GETs / bytes | 4 / 10,357,602 | 4 / 10,350,973 |
| ZeroDuck scan | 185.27 s | 178.13 s |
| ZeroDuck packed | 686 ms | 694 ms |
| DuckDB scan | 198.79 s | 173.59 s |
| DuckDB packed | 695 ms | 699 ms |

The warm medians above use six fresh transfers per key and zero index
GETs. The data volumes differ by 6,629 bytes (0.064%). One cold run
including both SQL calls, selective footers and the directory, without a
file inventory, took 1.20 s for localized and 1.21 s for scattered. Each
scan ran once. The slowest localized warm trial approached two seconds
on both engines. File layout changes cold admission cost. These samples
show little difference in median time after admission.

During validation the timing harness initially compared full file paths
to short content IDs. Both SQL answers passed, but a post-query range
check rejected the trial. The corrected harness compares the pinned plan
and original source plan before any timed SQL read. The discarded attempt
is excluded from the timing and network traces, apart from the recorded
setup. Its expected data transfer was four GETs and 10,357,602 bytes.

## Preserving the fast path under cache pressure

A repeat can miss the cache even when it has free bytes. The 65,536-file
case needed **65 short pages**. With 64 slots, every pass reloaded pages
even though the decoded contents took only 839 KB. ZeroLang already
supports 256 slots. Using them removed those downloads within the same
4 MiB payload limit.

With six different keys in rotation, the final snapshot exceeded the
decoded byte limit. A fixed 2 MiB guest cache plus 2 MiB of verified
compressed pages eliminated its repeat downloads, but slowed the first
snapshot from 0.74 to 14.81 ms. The decoded working set had fit before.
We kept the 256-slot reader and added an **adaptive option**. It starts
with all 4 MiB decoded and switches only after a capacity eviction.
The host retains compressed bytes in the new allowance. Each use still
checks the page, decodes it and probes it with ZeroLang. No query results
are cached. Clearing the cache restores the original allowance.

| Workload | Repeat lookups | 64 slots | 256 slots | Fixed split | Adaptive | 256 vs adaptive median |
|---|---:|---:|---:|---:|---:|---:|
| Real snapshot 1 | 36 | 84 | 0 | 0 | 0 | 0.97 → 0.78 ms |
| Real snapshot 5 | 36 | 216 | 198 | 0 | 72 | 152.84 → 21.68 ms |
| Synthetic 65,536 files | 16 | 48 | 0 | 0 | 0 | 1.38 → 0.92 ms |
| Synthetic 1,953,125 files | 16 | 376 | 296 | 0 | 52 | 314.95 → 72.81 ms |

The four middle columns count **repeat index GETs**. Each pair used both
orders and the identical sequence of keys. The reference with 256 slots
ran again for each policy. The last column uses the pair run with adaptive
caching. Each real mix admits six queries and repeats that mix three times
per order. The two synthetic profiles use the 32-partition and eight-
partition probes respectively. Each admission has eight repeats per order.
The first pass is excluded from the table and included in total traffic.

The adaptive cache still needs to acquire compressed pages after the first
eviction. All four workloads reached zero GETs on their last pass. The
final real mix fell from 3.61 MB to 3.31 MB of repeat traffic, a smaller
byte reduction than the request count suggests. For the larger synthetic
mix the worst repeat in the adaptive trial took 392 ms versus 351 ms for
256 slots alone. An initial burst or a different access pattern can favor
a different policy. There is no automatic switch back until a cache clear.

## Update lag and missed notifications

For these individual runs the clock starts when the adapter receives a
replayed notification for an existing snapshot. It includes discovery, new
object writes and the first verified lookup by an independent reader
with its previous cache. It excludes compaction time, delivery delay before
the notification and the time to run SQL. The last column estimates the
packed writer and first reader's request charges.

| Input | New groups | Changed partitions | Separate lag | Packed lag | Packed writer download | Request cost |
|---|---:|---:|---:|---:|---:|---:|
| Initial 4.78 GB | 3,416 | 32 | 60.88 s | 48.32 s | 207.73 MB | $0.00133 |
| 1.22 GB rewrite | 576 | 24 | 9.99 s | 12.33 s | 36.03 MB | $0.00024 |
| 1.24 GB rewrite | 576 | 24 | 12.54 s | 11.62 s | 36.97 MB | $0.00024 |
| 1.16 GB rewrite | 576 | 23 | 12.13 s | 9.47 s | 37.20 MB | $0.00024 |
| 3.60 GB rewrite | 1,439 | 31 | 19.41 s | 28.03 s | 93.04 MB | $0.00057 |

The largest rewrite retired 54 files and added 45. The writer rebuilt 1,439
groups out of 2,271, even though the changed files touched 31 of 32
partitions. It kept 20 prior posting blocks. Packing cut writer PUT attempts
from 53 to 4 and reader GETs from 49 to 6. The packed writer sent 2.07 MB.
The combined request estimate fell about 30% from $0.00082.

The last packed publication was slower. The same 1,439 dictionary GETs
averaged 153 ms each versus 80 ms on the earlier run, including concurrent
requests. Summing those times would double-count parallel work. The reader
itself took 0.50 s after publication versus 1.43 s. Treat each full PUT
measurement as a sample.

### Repeated update control

A second run alternated all six orders of flat, separate and packed.
For each layout the small set contains two passes per small compaction.
The large set contains six passes over the same 3.60 GB replacement.
Each trial downloaded the real input from R2, rebuilt the index and
compared every would-be output's size and digest against an existing
object using HEAD. No catalog commit or object upload occurs in this
control. All 36 trials reproduced all expected objects.

| Directory | Small median | Large median | Large reader after rebuild | Large dictionary request |
|---|---:|---:|---:|---:|
| Flat | 9.29 s | 20.79 s | 222 ms | 109 ms |
| Separate | 9.93 s | 20.46 s | 1,512 ms | 101 ms |
| Packed | 8.48 s | 24.77 s | 366 ms | 134 ms |

Columns are separate medians. The final column uses each trial's mean
request duration. The host was busy with other work, especially in the
middle of the run. A packed replay ranged from 14.11 to 44.62 seconds for
the same large input. The paired median time relative to flat was 1.9%
higher for small changes and 18.2% higher for large ones. The individual
medians and the median of paired ratios can point in different directions.
The robust gain here is fewer requests. There is no clear overall writer
latency improvement.

### Reads while waiting

While the index is behind, the reader follows the manifest chain, cancels
intermediate changes, discards retired hits and includes **every group** of
each uncovered replacement. A query may be expensive even when its answer
is empty. All 60 fallback plans matched an independent inventory for six
keys over every forward pair of retained snapshots. Advancing from snapshot
4 to 5 took 169 ms to discover the changes after opening the old root.
From 1 to 5 the same process took 1.06 s. Both histories end with the same
45 uncovered files. The broad key misses one group on S4 and none on S5.
A physical rewrite can change the right answer to a group-membership test
while leaving the SQL answer identical.

Two searches were executed end to end with the snapshot 4 index against
snapshot 5, after the roots and offsets were primed. The first version
intersected old results with a full inventory. The packed version used the
changed manifests for coverage. Both returned the new snapshot's exact
answers, with identical GETs and data volumes.

| Query | Groups read | Parquet GETs | Volume | Separate ZeroDuck / DuckDB | Packed ZeroDuck / DuckDB |
|---|---:|---:|---:|---:|---:|
| 1 group | 1,439 | 498 | 3.600 GB | 146.78 / 149.11 s | 144.05 / 141.99 s |
| 60 groups | 1,449 | 508 | 3.615 GB | 147.41 / 144.58 s | 156.61 / 157.59 s |

The one-group query had to read **497 extra ranges** and 3.598 GB of
additional data. The 60-group query needed **452 extra ranges** and
3.475 GB more data. These single trials used exactly the same file
projections for both engines. The packed 60-group fallback was as slow
as its scan despite reading less, another sign of network variance.

**Effect of a small fraction of lagged queries.** For a given search, let
`p` be the fraction arriving after the new snapshot is visible and before
its index is ready. With no sharing between searches, expected Parquet bytes
per query are `current + p × (updating − current)`. The dashboard slider
applies this to bytes and requests independently. Example for the last
rewrite, with 10 early arrivals in 1,000 searches.

| Query | GETs per query, current → updating | Fully current, 1,000 queries | 1% during update | GET charges at 1% |
|---|---:|---:|---:|---:|
| 1 group | 1 → 498 | 2.52 GB | 38.50 GB | $0.00215 |
| 2 groups | 2 → 498 | 5.15 GB | 41.10 GB | $0.00251 |
| 60 groups | 56 → 508 | 139.90 GB | 174.65 GB | $0.02179 |
| All groups | 660 → 660 | 4.74 TB | 4.74 TB | $0.23760 |
| Absent ID | 0 → 498 | 0 GB | 36.00 GB | $0.00179 |

These are projections using checked range plans, excluding index, metadata,
storage and compute. The one- and 60-group update gaps also ran through
both SQL engines. For an ID that was absent, an old root has no evidence
about the 45 replacement files. This fallback does not try to prove
absence using file-level statistics. Another planner could prune more.

### Waiting for the index instead of scanning immediately

Six more notification replays started with the snapshot 4 writer
checkpoint. Each replay rediscovered the snapshot 5 change and rebuilt
all 1,439 new group masks. We withheld the root from the reader until
each output matched the published object size and digest using HEAD.
A separate client then pinned the new snapshot from the catalog, opened
its root with an empty cache and fetched only the required metadata and
data. We charged the entire rebuild and read to each engine, plus its own
SQL call. All 12 new answers matched.

| Search | Engine | Scan uncovered files now | Wait for rebuild and query cold | Parquet bytes avoided |
|---|---|---:|---:|---:|
| 1 group | ZeroDuck | 144.05 s | 15.66 s | 3.598 GB |
| 1 group | DuckDB | 141.99 s | 15.69 s | 3.598 GB |
| 60 groups | ZeroDuck | 156.61 s | 21.71 s | 3.475 GB |
| 60 groups | DuckDB | 157.59 s | 21.90 s | 3.475 GB |

The immediate route had warm metadata and ran once per key. Wait times
are medians of three trials per key. Each replay read 93.04 MB for the
writer. After that the cold readers needed 2.66 MB (13 GETs and one HEAD)
or 142.96 MB (145 GETs and 38 HEADs), including all metadata and data.
Even charging a whole writer to one query, both used under 237 MB total.

The replays measure waiting through **output checks**, not writing new
objects. The earlier run with PUTs took 28.03 s to first lookup. Adding
the independent cold checks of 0.91 s and 6.78 s gives **illustrative**
totals of 28.94 s and 34.81 s with actual publication timings. This
conservative calculation includes another lookup and both SQL calls.
It combines separate observations and assumes a writer starts promptly.

Use the projected extra bytes and the estimated remaining writer time
to decide whether to wait. At this link speed, waiting tens of seconds
could save over 100 seconds on these two filters. Waiting is wasted work
when the query already has to read everything. A production policy needs
a deadline for an unavailable or stalled writer. This experiment leaves
the decision with the caller and keeps both routes exact.

### Sharing the connection

The reader stayed on snapshot 4 throughout each burst. On the same link
a writer replayed the snapshot 5 change, checked each object using HEAD
and stopped at the would-be publication. The writer did no PUTs. With
priority enabled, requests already in flight could finish. The writer
could start another request only when fewer than two were still running
during the burst.

Each of six rounds used a different order of the three policies. Within
a round the queries and SQL orders were identical. All 78 triplets fit
entirely inside both writer intervals. We checked 474 SQL answers,
including six during startup. The table shows medians. The last column
uses paired differences relative to an unrestricted writer.

| Workload | Reader alone | Shared | Read priority | Paired change |
|---|---:|---:|---:|---:|
| 72 short searches, ZeroDuck | 291 ms | 399 ms | 305 ms | −22.3% |
| 72 short searches, DuckDB | 293 ms | 397 ms | 313 ms | −23.2% |
| Packed subset of 24, ZeroDuck | 334 ms | 399 ms | 326 ms | −21.4% |
| Packed subset of 24, DuckDB | 331 ms | 398 ms | 315 ms | −21.1% |
| 6 searches with 60 hits, ZeroDuck | 4.53 s | 5.47 s | 4.39 s | −18.9% |
| 6 searches with 60 hits, DuckDB | 4.59 s | 5.58 s | 4.32 s | −18.2% |
| 6 writer replays | — | 17.61 s | 21.66 s | +28.6% |

The priority policy lowered the short-query p95 from 790 to 578 ms
for ZeroDuck and from 776 to 594 ms for DuckDB. The corresponding
reader-alone p95s were 499 and 511 ms. The writer took longer in all
six pairs. The two writer policies had **identical traffic** over six
bursts, with 558.23 MB of writer reads and 949.76 MB of Parquet reads
plus 715 KB of index reads each. Giving reads priority shifts when
requests run. Where index freshness matters, the extra delay can make
the expensive fallback more likely.

The flat reader needed another 100 index GETs (2.38 MB) across all
three policies and the startup checks. The packed reader kept all 78
posting pages in 2.02 MB and made no further index requests. The resident
reader also needed none. An initial setup attempt stopped when the flat
reader requested five pages after three keys had been primed. The
revised harness includes these requests and their latency in every
trial. The interrupted setup is excluded from recorded totals.


## How far the directory scales

This is a metadata stress test. The jobs actually generated, published
and queried the indexes on private R2. Files, contents, keys and offsets
are synthetic. There was no Parquet upload, SQL scan or Iceberg registration
for either size. At 512,000,000 bytes per file, 1,953,125 files would
represent exactly one decimal petabyte. Each file has four row groups.
Each simulated group contains a common ID and a unique ID. Additional keys
place a fixed number of positive groups in one, eight or every partition.
These keys control spread without changing selectivity. They do not model
the cardinality or compression of a real petabyte of genomics data.

| File descriptions | Groups | Partitions | Root | Directory bytes, raw / compressed | Total written | Build |
|---:|---:|---:|---:|---:|---:|---:|
| 65,536 | 262,144 | 32 | 24 KB | 9.94 / 2.39 MB | 4.49 MB | 13.2 s |
| 1,953,125 | 7,812,500 | 512 | 578 KB | 296.52 / 71.05 MB | 134.23 MB | 343.7 s |

The input was already grouped by file partition. Generation, posting folds,
encoding and R2 publication are timed. The larger run used 131.5 MB peak
RSS in the Python process. This excludes the VM and transport.

For a separate **unordered input check** we visited every partition before
the next file from the first partition. Grouping all 1,953,125 records took
12.61 s and used 253.91 MB of temporary disk space. Rereading them and
independently regenerating and checking every descriptor took 10.19 s.
Peak process RSS was 166.5 MB. The writer held at most 32 spill files open.
It loaded at most 3,815 file entries and 15,260 groups from one partition.
An independent build from the real snapshot 1 Iceberg manifests reproduced
the original packed index byte for byte in 36.32 s with HEAD verification.
Its temporary inventory was 43,940 bytes.

The spool applies to the first build. It activates when the file count
exceeds the in-memory limit, or explicitly with `Writer.bootstrap`. The
default disk allowance is 256 MiB of serialized records. Longer object
names or more split offsets may need a larger explicit allowance. The
adapter reads one Iceberg manifest at a time. The catalog's manifest list
and individual manifest decoding still cost memory. Subsequent updates
retain changed descriptors in memory. This test does not establish that
a single update of millions of changed files fits.

| Files | Matching groups | Spread | Index GETs | Index received | Cold outcome |
|---:|---:|---:|---:|---:|---:|
| 65,536 | 32 | 1 of 32 | 5 | 132 KB | 804 ms |
| 65,536 | 32 | 8 of 32 | 14 | 762 KB | 967 ms |
| 65,536 | 32 | 32 of 32 | 11 | 2.79 MB | 1,649 ms |
| 1,953,125 | 512 | 1 of 512 | 5 | 801 KB | 1,302 ms |
| 1,953,125 | 512 | 8 of 512 | 33 | 2.16 MB | 1,644 ms |
| 1,953,125 | 512 | 512 of 512 | 17 | 612 KB | Refused in 448 ms |

Cold results are one probe per shape with fresh index caches, including the
root. Contiguous reads explain how 32 partitions took fewer GETs than
eight scattered partitions while transferring more bytes. A miss outside
the keyed ranges took one root read at either size.

**The cost limit depends on candidate files.** The larger test had 3,814
or 3,815 files per partition. Seventeen whole partitions fit the 65,536-file
limit. Eighteen exceed it. Other limits can apply earlier. The last row
read the root and routing pages, saw that the candidate set was too large
and stopped before downloading any child directories. The caller received
a capacity error. It did not receive a partial or empty answer.

Each logical directory and the root have a 16 MB serialized size limit.
Selected children together must fit 16 MB decoded, 65,536 files and
1,048,576 groups. The guest posting cache holds up to 4 MiB of decoded
payload. Directory entries, transient reads, allocated slots, parsed Python
objects, Arrow, VM memory, SQL and OS caches have separate costs. Up to
512 index requests and 32 MiB are available across routing, directory and
leaf probes. A pinned root is normally admitted separately. These scale
probes debit the root against those limits too. A query with data reads
also has a separate budget of 4,096 files, 4,096 ranges and 8 GiB.

The next design to test for the rejected shape would use a routing mask
that points to smaller file lists. With one positive file in each of 512
partitions, resolving a single 64-file list per partition would admit
32,768 descriptors, about 98% fewer than today. This is an optimistic
count bound. It only helps if those lists and the extra routing pages can
also be packed into fewer than 512 requests overall.

## Verification and scope

The independent check rebuilt group membership from the original per-file
key lists. It decoded every packed and separate posting mask, checked each
live group exactly once per layout and verified that every true partition
was a candidate. Across five snapshots and both layouts it checked
634,017,430 feature and row-group combinations with zero mismatches or
missed partitions. Those are bit comparisons, not 634 million SQL calls.
The final snapshot had 9,637 extra partition visits summed across all
22,301 possible in-range feature IDs. A query never uses a retired mask
position as a pointer into a replacement.

The [ZeroLang cache checks](CAPACITY.md) apply to the unchanged 4,752-byte
ARM64 cache program. We reran its ELF and syscall checks over all 164
instructions and the bounded I/O, truncation and invalid-frame tests. This
covers a specific executable. The directory implementation, catalog client,
compression, range planner and distribution protocol rely on tests and
runtime checks. There is no end-to-end formal proof.

These runs used an unpartitioned Iceberg v2 table with immutable files,
signed INT32 feature IDs, equality filters and known COUNT and SUM
fixtures. The adapter rejects unsupported schemas and delete manifests.
The reader and writer ran on one computer with separate caches. Distribution
through R2 was real, but these trials give no multi-host throughput bound.
The compactor had already committed the snapshots. The independent writer
never changed table data, the catalog or earlier roots. These tests do not
cover automatic recovery after snapshot expiration or distributed writer
election.

### Local read regression checks

We ran [the same frozen reader comparison](../../census/README.md#bounded-index-and-read-controls)
twice, once before the experiments and again after the R2 sessions. Each
run checked 1,920 paired plans over six keys on snapshots 1 and 5, plus
1,296 SQL answers in the 72-round comparison. The original reader ran
twice and the current resident reader once in all six possible orders.
An investigation requires a paired median slowdown above **both** 5%
and 50 microseconds for planning, or 5% and 1 millisecond for SQL.

| Median change against frozen reader | First | Repeat |
|---|---:|---:|
| Snapshot 1 planning | +1.64% (+45 µs) | +1.11% (+22 µs) |
| Snapshot 5 planning | +2.65% (+31 µs) | +1.68% (+26 µs) |
| 1 group, ZeroDuck / DuckDB | −8.0% / −5.7% | −6.8% / −6.7% |
| 2 groups, ZeroDuck / DuckDB | −12.9% / −8.1% | −9.9% / −9.3% |
| 60 groups, ZeroDuck / DuckDB | −18.9% / −22.0% | −18.0% / −12.0% |

All 16 checks passed. Negative changes mean faster in those samples. This
compares the original code to the existing resident route, including the
earlier projection changes. It does not attribute the local gains to the new
directory. The independent R2 checks compare packed with both existing
index readers. All 12 paired SQL comparisons also cleared the timing check.

The local integration and capacity suite passed 66 tests, including
the 131,072 and 131,073 key boundary, reader recovery across missed
commits, publication failure, cache eviction and the routing history
limit. A further 17 tests verify the archive and check that the audit
catches missing work, inconsistent samples and timing regressions.

## Recorded network cost

The [R2 Standard rates](https://developers.cloudflare.com/r2/pricing/)
used here are $0.36 per million GETs and HEADs, $4.50 per million PUTs
and no charge for Internet egress. These are proportional estimates
before free quotas and billing rounding. They exclude storage, compute,
relay costs, headers and transport framing. The totals cover this
directory campaign, including validation, initial setup and synthetic
metadata. They exclude earlier studies. One physical download serving
two engines counts once.

| Work | GET | HEAD | PUT | Received MB | Sent MB | Requests |
|---|---:|---:|---:|---:|---:|---:|
| Publications and first readers | 13,992 | 419 | 253 | 824.29 | 18.26 | $0.00633 |
| Rebuilds and initial build replay | 43,506 | 1,905 | 0 | 2,569.49 | 0.00 | $0.01635 |
| Cold and warm probes, cache tests | 9,393 | 0 | 0 | 223.29 | 0.00 | $0.00338 |
| Membership and lagged-plan checks | 929 | 0 | 0 | 70.95 | 0.00 | $0.00033 |
| Metadata scale probes | 191 | 0 | 137 | 9.96 | 138.73 | $0.00069 |
| Main SQL comparisons | 11,298 | 220 | 0 | 62,720.31 | 0.00 | $0.00415 |
| Matched locality searches | 3,924 | 148 | 0 | 9,671.74 | 0.00 | $0.00147 |
| Sharing the connection | 19,768 | 668 | 0 | 4,002.32 | 0.00 | $0.00736 |
| Waiting for the writer | 9,441 | 411 | 0 | 995.12 | 0.00 | $0.00355 |
| **Total** | **112,442** | **3,771** | **390** | **81,087.48** | **156.98** | **$0.04359** |

This is a count of client operations. Seven create-only PUTs found
existing objects and returned HTTP 412. Each was accepted only after
matching its size and digest with HEAD. We count both requests and the
submitted bytes. There were no transport retries in the retained traces.
Two interrupted calibration attempts described above have incomplete
counters. Reconstructing their unlogged portion from the equivalent
successful setup and projections suggests an extra 380 GETs, 80 HEADs,
42.54 MB and $0.00017 outside the table. This is an estimate, separate
from the observed ledger.

The SQL runs producing these totals checked **768 answers**. There were
250 in the main comparisons, 32 in the fixed-selectivity study, 474 in
the shared-link study and 12 after a fresh rebuild. Root-only negative
answers are checked separately and do not count as SQL executions.
