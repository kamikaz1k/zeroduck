# From an R2 index page to the last SQL row

**29 December 2026 · Linux ARM64 · DuckDB 2.0.1 · Private Cloudflare R2**

[Run a query](../../../README.md#stream-a-pinned-r2-snapshot) ·
[Reader protocol](../../../engine/sql/remote/README.md) ·
[Reproduce](../../remote_stream/README.md) ·
[Memory limits](../../../engine/MEMORY.md#remote-index-to-streaming-sql) ·
[Checks](../../../verification/README.md#remote-streaming-and-pin-checks) ·
[Trial data](measurements.json)

The index and SQL reader now work in one pass. A query reads a pinned
root, follows just the selected pages and delivers ranges to one running
aggregate. It needs no complete file list and no in-memory list of spill
runs. We tested the physical data volume, number of file references and
placement of matches separately.

The [trial archive](measurements.json) contains **141 verified R2
queries** across four fixtures, plus 27 local queries, separate planner
traces and eight earlier comparisons from a discarded schedule.
An independent DuckDB query or an exact reference checks every SQL
answer. The [offline checks](../../remote_stream/test_report.py) also
compare the dashboard with the records and reject corrupted results.

## What changed on real data

The physical input was a compacted CELLxGENE Iceberg v2 snapshot on R2.
Its 45 Parquet files contained 1,347,714,137 rows in 1,439 row groups
and occupied 3,603,055,378 bytes. The compatibility publisher read the
committed inventory and existing membership blocks. A separate decode
of the feature column found 21,148 keys and checked all **22,481,170
key-to-group memberships**. Two independent captures produced identical
SQLite inputs. Publication wrote 114 index objects totalling 4,018,115
bytes. The original capture took 40.8 seconds. Publishing the new view
and reading every page back took another 39.9 seconds. The source index
and a local validation copy already existed.

| Predicate and output | ZeroDuck + index | DuckDB + index | ZeroDuck scan | DuckDB scan | Indexed payload | Scan payload |
|---|---:|---:|---:|---:|---:|---:|
| Absent, count and sum | 287 ms | 320 ms | — | — | 471 B | — |
| One group, count and sum | 693 ms | 996 ms | — | — | 2.61 MB | — |
| 40 groups, top ten | 6.49 s | 6.63 s | 115.10 s | 135.86 s | 101.27 MB | 3,602.75 MB |
| All groups, top ten | 114.61 s | 139.39 s | 113.79 s | 130.86 s | 3,602.80 MB | 3,602.75 MB |

The first three indexed rows use medians of three trials per engine.
Each other cell is one run. Dashes mean no timed scan. Independent
DuckDB SQL on all original files supplies the expected result in every
case. MB and GB use decimal units. Payload includes index and Parquet
response bodies. Headers, TCP overhead and provider-internal traffic
are outside the counters.

The selective query grouped by `cell_id` with `feature_id=2085`.
It opened 23 files. Ten index requests transferred 259,075 bytes and
38 Parquet requests transferred 101,013,714 bytes. The scan made 506
requests. **The index saved 97.2% of the bytes** for either engine.
ZeroDuck kept eight keys, wrote five sorted runs and merged twice
before emitting the ten highest counts. A real query with no hits
still had to authenticate the root.

For `feature_id=1805`, both indexed and scan paths read every row
group. The index added 43,956 bytes. The 17,245 qualifying keys produced
68 runs and six merge passes with a 256-key budget, peaking at 552,456
bytes of scratch. The ability to finish under a tight budget is distinct
from being faster. A common predicate can make a scan the better choice.

The follow-up returned all **17,245 counts** in rank order. All three
runs produced the same 155,067 CSV bytes and read 3,602,797,686 bytes
through 508 requests, including the index. Each row is one run with
concurrent index and Parquet reads.

| Reader | Total | Last file ready | Time left | Guest CPU | Peak staged files | Peak staged MB |
|---|---:|---:|---:|---:|---:|---:|
| ZeroDuck | 132.64 s | 132.28 s | 0.36 s | 8.87 s | 2 | 172.83 |
| Batched DuckDB | 146.52 s | 146.29 s | 0.23 s | 7.37 s | 2 | 172.83 |
| Direct DuckDB | 177.78 s | 157.23 s | 20.55 s | 6.94 s | 45 | 3,603.06 |

Both streaming readers did most of the SQL work during transfer.
Direct DuckDB used the least guest CPU and started SQL only after all
files arrived. The last interval includes CSV and cleanup. Network
variation also affected when the last file arrived, so the total time
difference cannot be attributed to the SQL engines alone.

ZeroDuck's transfer queue peaked at 49,800,463 payload bytes. The driver
reached its 109.09 MiB peak by the tenth file and stayed there through
the 45th. SQL peaked at 30.35 MiB. The sample including the proxy
peaked at 590.41 MiB outside the VM.

The first four-way measurements used the original serial directory reader.
We repeated the three selective lookups with the new six-page queue,
then allowed those workers to fetch ranges across files.
Each entry below is a median of three fresh processes. Both schedules
selected identical file and group sequences, made the same requests
and transferred the same bytes. The queue helps when independent
pages are available. A missing key only needs the root, so changes
in its timing also show how much network and startup times fluctuate.

| Scheduling | Absent | One group | 40 groups |
|---|---:|---:|---:|
| ZeroDuck, concurrent index pages | 224 ms | 588 ms | 6.13 s |
| DuckDB, concurrent index pages | 422 ms | 718 ms | 7.10 s |
| ZeroDuck, pages and ranges | 269 ms | 801 ms | 4.38 s |
| DuckDB, pages and ranges | 294 ms | 990 ms | 5.04 s |

The launcher uses the last schedule. For 40 selected groups the
six-worker queue peaked at 17,992,039 bytes of Parquet payload.
ZeroDuck driver RSS rose from about 51 to 62 MiB. This schedule can
use more of the fixed worker budget. The one-group lookup still has
only a single data GET and a miss still has none. Neither can benefit
from overlapping the data reads.

We repeated both scans with the current schedule. ZeroDuck took
**148.78 s** and direct DuckDB took **157.04 s**, one run each.
Both still transferred 3,602.75 MB in 506 requests. These scans
took longer than the earlier pair, even with identical traffic.
The consistent advantage here was avoiding 97.2% of those bytes
when the index narrowed the query to 40 groups.

The [public CLI](../../../README.md#stream-a-pinned-r2-snapshot) matched
the selective reference with exactly 38 data ranges and ten index
pages allowed. The `--plan-only` preview used 259,075 index bytes
and predicted all 101,013,714 data bytes without any Parquet reads.
With 37 ranges allowed, both commands stopped after 28.
It rejected the entire next frame of ten ranges before downloading any
of them. The command exited with status 2 and zero CSV bytes.

## A logical petabyte with 80 MB files

The first file-count model below used 512 MB to size the directory.
The current research adapter accepts at most 98 MB per physical object.
This [second model](../../remote_stream/capacity.py) uses three
**80,705,847-byte Parquet objects** and repeats them across **12,500,000
file positions**. Their logical lengths add up to 1,008,823,087,500,000
bytes. They contain 84 trillion logical rows and 175 million logical
row groups. Only **242,117,541 bytes of physical Parquet** were stored.

Every ordinal and every key membership was indexed on R2. The resulting
3,156 pages occupy 254,254,404 bytes. The build took 208.2 seconds
including the sample upload, readback and DuckDB reference. Auditing the
complete directory and postings took another 126.6 seconds. The builder
derives placement from arithmetic and indexes just three feature values.
Those times exclude scanning or indexing a petabyte of unique rows.
The size of this synthetic index cannot predict a production index size.

One query matches the first 64 files. The other matches 64 evenly
spaced positions including the last. Both read 64 entire row groups of
480,000 rows each, then reapply the filter to find 1,024 hits per file.
Both return exactly 1,024 counts in rank order. Each target group must
be downloaded from R2 on every occurrence. The application holds no
reusable data cache in these trials. Repeated objects can still benefit
from provider caches.

| Matches | ZeroDuck | Direct DuckDB | Batched DuckDB | Index GETs | Parquet GETs |
|---|---:|---:|---:|---:|---:|
| Neighboring | 13.87 s | 14.30 s | 13.20 s | 10 | 64 |
| Scattered | 18.15 s | 19.81 s | 18.50 s | 121 | 64 |
| Missing key inside the directory bounds | 413 ms | 773 ms | 493 ms | 5 | 0 |

These are medians of three runs per reader for each positive query and
one run per reader for the miss. The order rotated. There were no HTTP
retries. A separate DuckDB scan weighted the original files by their
exact occurrence counts. A closed-form calculation checked every CSV row.
The highest observed ZeroDuck driver RSS was 64.9 MiB. Its guest SQL
reader peaked at 6.3 MiB. The [preview](../../remote_stream/README.md#run-a-private-query)
for the scattered case predicted all 64 data GETs and their bytes.

The clustered lookup needed 10 index GETs and 178,114 bytes. The
scattered one needed 121 GETs and 9,719,275 bytes. Both fetched the
same **368,921,088 Parquet bytes**. Scattering the hits increased total
payload by 2.6% and the ZeroDuck median by 31%. Placement mattered
more than the reader choice in these runs. The difference includes
network variance and the extra round trips to reach separate index pages.
The missing key required 21,727 bytes to rule out, all from the index.

ZeroDuck used 128 live keys, 512 runs and four merge passes. Both
streaming readers held at most two staged files (161.40 MB combined
logical length). The direct DuckDB control held 64 (5,164.92 MB).
Sparse projected files contain holes, so logical staging size exceeds
the bytes written.

### Cost of planning every group

In a separate metadata-only run, the common key reached **12,500,000
positions and 175,000,000 groups**. The planner produced one range
per group, totalling 1,008,768,600,000,000 bytes. Its ordered digest
of file identity, ordinal and group mask matched the publication audit.
The byte total matched a separate sum of the file extents weighted by
the number of occurrences. The R2 transport refused data access by
construction. The observed totals were **3,156 index GETs, 254,254,404
index bytes, zero retries and zero Parquet GETs**.

Planning took **28 min 16 s** (1,695.67 seconds). From the first file
through the last the driver high-water mark was 33,616 KiB (32.83 MiB).
The guest planner peaked at 316 KiB. The sampled host process tree,
including the R2 proxy, peaked at 652 MiB outside the VM. The traversal
used the same live buffers throughout. It took time proportional to
the number of selected positions. This duration excludes SQL execution
and the hypothetical petabyte transfer. No query result was produced.

## What a petabyte file count exercises

One decimal PB divided into 512 MB objects gives **1,953,125 files**.
The experiment materialized every ordinal and its postings. It used
four real row groups per occurrence, with each occurrence referencing
one of **39 small Parquet objects totalling 74,744 bytes**. The 1,215
index objects on R2 occupied 43,318,792 bytes. Building the fixture took
225.8 seconds and verifying the complete tree took 147.1 seconds.

The virtual table contains 7,952,792 rows. For a feature present once
in each row group, every file must reach SQL. ZeroDuck processed all
7,812,500 groups in **463.72 seconds**. The result was 7,812,500 and
23,437,500 for count and sum. A separate DuckDB reference scanned the
actual template rows with each template's exact multiplicity. We also
checked the digest of the entire ordered sequence of ordinal, object
identity and row-group mask against a fresh reconstruction.

A second streaming runner fed **all** of the same file occurrences to
DuckDB in 30,518 batches of up to 64 paths. DuckDB combined the partial
counts and sums itself. That took 3,481.52 seconds (58.03 minutes),
with 33.16 MiB driver RSS and 61.13 MiB SQL RSS. The same 1,246 GETs
transferred 43,211,250 bytes in each scalar run. The two measurements
include different costs for opening tiny files and issuing SQL batches.
Using this 7.51× time ratio to predict an engine speedup on a real
petabyte dataset would be misleading.

| ZeroDuck scalar run | Measurement |
|---|---:|
| Index GETs / bytes | 1,207 / 43,182,054 |
| Parquet GETs / bytes | 39 / 29,196 |
| Immutable projection cache used on disk | 74,744 B |
| Driver peak at file 4,096 and at completion | 33.36 MiB both times |
| SQL reader / planner peak RSS in guest | 416 / 388 KiB |
| Sampled peak for host test process tree including Wrangler | 685.16 MiB |

For a second test we grouped by a signed column with five distinct
keys and allowed **one key** in the hash table. This forced 1,953,125
sorted runs. They occupied two temporary files. Eight merge passes
reduced them to five exact counts matching the DuckDB reference.
Peak scratch was 68,359,408 bytes. This took 969.99 seconds, with
33.20 MiB peak driver RSS and 416 KiB peak SQL RSS. Both dense tests
read exactly the same sequence and transferred the same bytes.

The 1 MiB optional disk cache keeps repeated, identical projections.
The reader still opens every occurrence, evaluates the predicate and
acknowledges each file. This test stresses address traversal, handoff,
termination and aggregation. It cannot predict the time, requests or
memory needed to transfer a physical PB. It also omits the cost of
constructing a production catalog of that size. The 512 MB object size
is arithmetic only. The study adapter accepts physical files up to 98 MB.

## A million result rows from distinct R2 objects

The file-count model can reuse data. To remove that advantage, we
generated **4,097 different Parquet objects** totalling 7,679,656 bytes.
Each had 256 unique cells, one shared cell and a row with a different
feature. A correct result has one winner with 4,097 votes followed by
1,048,832 singleton keys in order. The writer verified all uploaded
objects and 70 index pages. It built this fixture directly so the test
could exceed the older Iceberg publisher's 4,096-file limit.

The 128-key reader wrote 8,227 sorted runs and made ten merge passes.
It used at most 33,718,688 bytes of scratch. The CSV contained
**1,048,833 rows and 9,377,218 bytes**, larger than the source Parquet.
We checked the streamed digest against both a full DuckDB scan of
the original files and the exact expected sequence, then read the
disk spool back and checked the digest again.

In a [local replay](../../remote_stream/check_limits.py), the direct
control reached its 4,096-file staging limit. ZeroDuck finished with
1 MiB of staging, 33 MiB of scratch and 9 MiB of output allowance.
Reducing scratch to 32 MiB stopped the merge after all 4,097 files had
been acknowledged. Separately, reducing output to 8 MiB stopped the CSV
write. All three refusals exited with status 2 and zero bytes on stdout.

Each engine used at most two temporary projections, with 3,750 bytes
of combined logical file length at the peak on this tiny-file fixture.
The 4,097 Parquet GETs transferred 5,956,884 bytes. Index pages
transferred another 493,697 bytes. The 479.03 second duration on
R2 compared with 7.18 seconds locally. Only one data request per file
meant the six range workers spent much of the time waiting. The
second schedule lets workers request approved ranges in other files
of the same frame. All six share one queue. Files are still hashed,
handed off and released in order.

| Schedule | Local | R2 | Driver RSS on R2 | SQL RSS on R2 |
|---|---:|---:|---:|---:|
| ZeroDuck, one file at a time | 7.18 s | 479.03 s | 33.06 MiB | 764 KiB |
| Batched DuckDB, one file at a time | 15.76 s | 423.06 s | 30.72 MiB | 130.48 MiB |
| Batched DuckDB, queued | 14.56 s | 85.69 s | 34.06 MiB | 130.61 MiB |
| ZeroDuck, queued | 7.17 s | 77.10 s | 33.02 MiB | 640 KiB |

Each cell represents one run. All four R2 trials made the same 4,167
GETs with no retries. Both queued trials held at most 8,725 bytes of
outstanding Parquet payload. All eight results and the complete sequence
of object identities and masks matched. In the first DuckDB R2 run the
first 2,048 files took 247.8 seconds and the next 2,049 took 175.2.
Network variability alone is large compared with the difference between
the local engine times. The ratio between two trials mixes this variation
with the effect of the queue.

## When the index itself is expensive

All of these queries used the same R2 model. Each cell below is the
median of three cold runs per engine. We alternated the order of the
settings and the engines. Both settings in each row selected exactly
the same groups and transferred exactly the same payload. The only
execution change was scheduling up to six independent inventory
leaves together. The frame here held 64 files.

| Matches | Index GETs | Index MB | ZeroDuck serial → concurrent | DuckDB serial → concurrent |
|---|---:|---:|---:|---:|
| 2,048 nearby | 8 | 0.089 | 2.44 → 2.25 s | 7.71 → 8.15 s |
| 512 scattered | 526 | 21.12 | 33.55 → 10.17 s | 35.04 → 11.99 s |
| 2,048 scattered | 968 | 39.25 | 68.12 → 18.38 s | 80.31 → 24.82 s |

The nearby and scattered queries used different fixed keys with the
same number of matching file occurrences. Both used immutable projection
reuse. In a separate **no-reuse** check every one of the 512 hits caused
a real Parquet GET. The two schedules each made 1,038 GETs for 21,323,625
bytes. Times fell from 70.66 to 42.34 seconds on ZeroDuck and from 66.85
to 45.15 seconds on DuckDB, one run each. ZeroDuck held only two transient
files, compared with 512 staged files for the direct control.

With the cross-file schedule enabled, the same 512 scattered reads
finished in **16.66 seconds on ZeroDuck and 17.40 on DuckDB**. Index and
Parquet GETs and bytes matched exactly. Each engine ran once on this
schedule. A fast index lookup by itself cannot hide hundreds of
sequential round trips for the matching data.

An early concurrent implementation cached consumed leaves twice. That
evicted active directory nodes, taking the 512-hit case from 526 to
540 requests and the 2,048-hit case from 968 to 1,030. Keeping only the
current inventory leaf outside the shared cache removed the extra traffic.
The original observations remain in `superseded`. The regression test
also completes downloads out of order and corrupts a late leaf.

For 65,537 nearby matches, both direct queries verified the same 131,074
selected groups. ZeroDuck wrote 32,769 runs with four live keys, seven
merge passes and 3,047,504 bytes of peak scratch. It took 38.71 seconds
against 229.83 for direct DuckDB on this one test. The direct control
constructs a DuckDB list of filenames and peaked at about 319 MiB of
SQL RSS. Repeated tiny files, guest filesystem overhead and the cost of
building that list make this an unsuitable general engine speed claim.

## Larger directory, local storage

A separate four-level model held 7,812,500 logical files and 31,250,000
row groups. The planner visited every ordinal in order in 267.29 seconds
and matched the reference digest with 33.95 MiB peak driver RSS. That
one test stops at the range plan and does no SQL scan. Separate local
end-to-end runs checked the first and last files, an absent key, 512
and 2,048 scattered hits, 2,048 nearby hits and 65,537 nearby hits on
both engines. The [old directory](../census/PROTOCOL.md#what-fits-at-781-million-files)
could reject a 512-hit query when it needed headers from every region.

## Reading the controls

* The shared external index and range planner are ZeroDuck's. DuckDB
  2.0.1 reads verified local projections inside the same offline Linux
  ARM64 guest. These timings do not measure native DuckDB HTTP access.
* The direct control stages the selected files and then runs the
  original SQL once. It has a 4,096-transient-file guard. With projection
  reuse, a disk list preserves repeated file occurrences. The additional
  batched control uses one DuckDB process, inserts unranked partials for
  each batch and merges them in SQL. It is restricted to benchmark
  statements. No Python code combines SQL answers.
* Each query starts a fresh driver, index cache and guest reader. Each
  SQL process uses one CPU. Timings start before the root read and include
  guest startup, parsing, planning, downloads, aggregation, CSV and
  cleanup. Starting Wrangler, acquiring the receipt, publication and
  generating references are outside that clock. The long DuckDB
  control shared the computer and network with some shorter trials.
  These are engineering measurements on a single host.
* Driver RSS is the host process high-water mark. Linux `wait4` measures
  each guest process. The separate host tree samples sum resident
  memory across the host harness, transfer process and local bridge.
  Shared pages can be counted more than once and short peaks can be
  missed. These figures exclude the VM itself and are not additive.
  Guest scratch was on ext4. The VM's memory limit was 5 GiB. Linux
  page cache, guest overhead and the host's local Wrangler proxy have
  separate costs from the query's bounded working state.
* [Safety boundaries](../../remote_stream/README.md#what-a-reader-receives)
  include trusted receipts, file layout, request and disk limits.
  No live petabyte Iceberg writer, multi-host validation, arbitrary SQL
  spill, or full end-to-end formal proof is implied.
