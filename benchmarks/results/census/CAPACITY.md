# Can the index grow without slowing reads?

28 December 2026 · [Plan](../../../CENSUS-PLAN.md) · [Repeat the checks](../../census/README.md#bounded-index-and-read-controls) · [Summary](capacity.json) · [Compressed traces](capacity.json.gz)

**Keep the small reader.** Across two local repetitions, all 16 median-time
checks passed. A 60-match query took 22.6–31.2% less time in ZeroDuck and
14.4–18.5% less in DuckDB relative to each engine’s original adapter.
The largest change was how the host handed temporary files to the VM.
Tail times varied in both directions. There is no general p95 guarantee.

**On private R2, read volume matters most.** For the same selective query on
the final Iceberg snapshot, either index reduced a two-column scan from
4.74 GB to 139.90 MB. A reader with incomplete coverage would need 3.61 GB.
A prepared index cut the median wait after a replayed 3.60 GB compaction from
14.73 seconds to 0.51 seconds. That moves work into the compactor.

**The writer can slow reads even with a warm index.** An optional
[reader priority setting](#giving-sql-priority) saved 27.4% for ZeroDuck
and 26.4% for DuckDB on short searches during a rebuild. The two readers
remained about 2% slower than when alone. The 3.60 GB rebuild took about
3.5 seconds longer. Larger queries had less predictable tails.

These are results from the optional single-node experiment. The catalog,
transport, admission and comparison logic run on the host. The index uses
ZeroLang for extraction, folding and probing. The query engines are the
same four-thread Linux ARM64 ZeroDuck and DuckDB 2.0.1 readers used in the
[Iceberg study](ICEBERG.md). No change to the release SQL CLI.

## Read controls

For each local layout, 160 rounds of six IDs compare a resident lookup
and byte-range plan against the original. A separate test runs SQL
on the original 107 Parquet files. Every round uses the original twice
and the current implementation once. Each of the six possible orders
occurs equally with ZeroDuck or DuckDB first. A full run has 72 rounds
per ID and 1,296 checked SQL answers. We repeated it independently, with
another 1,296 answers. Every matched pair fetched the same ranges.

| Time to checked answer | First run, ZeroDuck | Repeat, ZeroDuck | First run, DuckDB | Repeat, DuckDB |
|---|---:|---:|---:|---:|
| 1 match | −9.5% | −14.2% | −6.0% | −12.1% |
| 2 matches | −6.3% | −8.3% | −9.5% | −13.3% |
| 60 matches | −22.6% | −31.2% | −14.4% | −18.5% |
| All three, pooled pairs | −10.8% | −14.5% | −9.2% | −14.4% |

A negative percentage means less time. Each change is the median of
within-round percentage changes against both original runs. Individual
medians can move differently. The check flags a slowdown above **both**
5% and 1 ms per answer, or 5% and 50 µs per plan. The two plan comparisons
changed by −0.61% and +0.89% in the first run, then −1.01% and +0.06%.
On 107 files, preparing the offsets once cost 1.44 ms in a separate
control. A checked range plan for the 60-match ID then took 0.134 ms
instead of 0.999 ms, excluding the index probe, network, VM and SQL.

**Watch the tails.** The machine was shared and latency was noisy even
when comparing the original with itself. The table shows 95th percentiles
in ms for the largest local projection. No samples were trimmed.

| Run | ZeroDuck, old → current | DuckDB, old → current |
|---|---:|---:|
| First | 549 → 444 | 477 → 611 |
| Repeat | 565 → 740 | 732 → 655 |

### A fast version that failed

The Apple VM retained open handles to unlinked files on its shared filesystem.
The free-space check stopped an earlier trial twice. Emptying only the
adapter’s own exclusive projections after both replies prevented their
contents from accumulating. A guest restart released old handles. The
original 7,127,562,836-byte disposable ingestion cache was reconstructed
from retained Parquet and matched its recorded SHA-256.

1. Fresh temporary files passed the median checks, with a 3.9–4.4% penalty
   on the 60-match query. Attaching a hard link for every SQL input raised
   DuckDB’s time 5.035% and 5.15 ms on that case. We rejected it.
2. Renaming the entire directory looked fast on repeated queries. Two
   snapshot tests failed when input sizes changed. In a diagnostic, the
   guest reported stale lengths **82 of 96** times, even though a separate
   read returned the current bytes. The repeat saw 83 stale lengths.
   This version was removed. Its historical timings are excluded.
3. The accepted approach creates a fresh directory per request and moves
   individual empty files into it. The input is regenerated each time.
   One file served 96 distinct payloads with every length and digest
   correct in both runs. The index writer uses a separate one-file link
   per guest. Its checks also passed. The slot count is bounded by the
   SQL batch width for each active server. Repeated server launches can
   still leave empty handles with the VM.

## Private R2 reads

The [original Iceberg experiment](ICEBERG.md) issued four real replacement
commits on 1,781,883,877 sparse CELLxGENE entries. This comparison used
snapshot 5 with 71 live files and 2,271 row groups. It used the same
logical query for both engines.

```sql
SELECT count(*), sum(value_count)
FROM t
WHERE feature_id = 10001;
```

The expected answer is `60,149`. The benchmark charges every configuration
for its complete fresh Parquet transfer, staging and its own SQL round trip,
including parsing, planning and checking the output. Both engines consume
one transfer per pair. The timer excludes the other engine, initial catalog
discovery, opening the index and preparing file offsets. This compares
a shared external index and relay. It cannot establish native HTTP engine
speedups. Warm means index pages or lists are ready. No Parquet projection
or SQL result is cached across timed queries.

| ID 10001 on snapshot 5 | Parquet bytes | Data GETs | Extra index GETs | ZeroDuck | DuckDB |
|---|---:|---:|---:|---:|---:|
| Scan | 4,737,193,797 | 660 | 0 | 138.16 s | 137.68 s |
| Resident, warm | 139,902,697 | 56 | 0 | 4.28 s | 4.34 s |
| Paged, first lookup | 139,902,697 | 56 | 20 | 4.53 s | 4.68 s |
| Paged, warm | 139,902,697 | 56 | 0 | 4.28 s | 4.29 s |

One scan, one first paged query, six warm repetitions per index. The
paired difference between engines is small compared to the effect of
skipping data. Both avoided 97.05% of the projected bytes. The time
spent fetching the scan alone was 128.21 s. The first page lookup
fetched 449,364 index bytes. Opening the paged directory separately
cost 49 ms and 50,016 bytes in one request, versus 1.45 s and 17.77 MB
in 72 requests for the resident index. Rendering a fresh answer still
requires the same SQL predicate on each candidate group.

| Warm median | Data read | ZeroDuck resident → paged | DuckDB resident → paged |
|---|---:|---:|---:|
| 1 match | 2.52 MB | 189 → 194 ms | 196 → 200 ms |
| 2 matches | 5.15 MB | 236 → 222 ms | 242 → 242 ms |
| 60 matches | 139.90 MB | 4,281 → 4,281 ms | 4,335 → 4,289 ms |

The last run checked 90 SQL answers and two metadata-only misses. It
made 2,032 GETs and 150 HEADs, with 7.053 GB received, zero retries and
no writes. All 36 warm indexed pairs made zero extra index requests.
Only 71 empty projection handles remained in the VM after the entire
run. None held file contents. Reusing empty storage has a visible
effect locally. The network dominates here.

**Request costs.** At [R2 Standard list prices](https://developers.cloudflare.com/r2/pricing/)
of $0.36 per million GET or HEAD operations and $4.50 per million PUTs,
1,000 scans would use $0.2376 in requests. The same 1,000 warm indexed
searches would use $0.0202. A fresh directory and first page reads
each time would bring that to $0.0277. For comparison, the previously
measured lagged search needed 508 GETs, about $0.1829 per 1,000.
Discovering the 38 selected files’ offsets from scratch added 38 HEADs,
76 GETs and 2.49 MB per query, about $0.0410 per 1,000 on top. Metadata
can therefore cost twice the warm data requests alone.

For the largest rewrite, 1,000 copies of the independent paged build
would cost about $0.582 in requests given the already discovered change.
The staged writer would use about $0.0333 including its five catalog and
metadata GETs. These are marginal estimates before allowances and billing
rounding. They exclude storage, reader initialization unless specified,
compute, relay costs and the underlying data rewrite.

A covered miss for ID 22301 returns `0,NULL` without Parquet or SQL.
Withholding the only matching file for ID 6975 forced the reader to
search all 32 groups in that file. Both engines found the row. This cost
82.66 MB compared with 2.52 MB with coverage. The six IDs also include
one present in 3,393 of the original 3,416 groups and one present in every
group. Broad searches cannot expect the selective result. This adapter
does not answer arbitrary aggregates from negative masks.

## Update costs

The index stores which groups might contain each key. It stores no
aggregate answers. During a rewrite, surviving files keep their physical
mask positions. Removed positions stop resolving to live files. A changed
file needs fresh evidence for its groups. Every snapshot gets a new
directory only after all of its immutable pieces are ready.

| Snapshot | Files | New groups | Resident written | Paged written | Paged writer |
|---|---:|---:|---:|---:|---:|
| 1 | 107 | 3,416 | 26.97 MB | 3.25 MB | 79.67 s |
| 2 | 98 | 576 | 4.62 MB | 0.60 MB | 10.48 s |
| 3 | 89 | 576 | 4.64 MB | 0.59 MB | 9.11 s |
| 4 | 80 | 576 | 4.66 MB | 0.60 MB | 13.39 s |
| 5 | 71 | 1,439 | 11.49 MB | 1.33 MB | 45.94 s |

The byte counts include each new directory. On the last job, 14 old
blocks survived and six were built. The smaller upload saved 88.4%.
The times are independent R2 runs on a busy host. They include writing
the index from the supplied Iceberg file set. Comparing them with the
original 32.43 s from actual commit to first lookup would mix clocks.

### While writes are active

Four updates offered together occupied at most one running job and one
pending job. The worker finished snapshot 2, then applied the changes
through snapshot 5. This rebuilt 2,015 groups in place of 3,167, saving
36.4%. It finished in 28.92 s and verified 99 probes pinned to the old
snapshot without another index download. Nine conditional writes met
existing identical objects. Each conflict was verified and no job failed.
Old snapshot readers remain correct. A request for a newer snapshot
must include every uncovered file or explicitly fail its budget check.

A separate paced comparison ran three readers in rotating order at
150 ms intervals. It replayed the 3.60 GB replacement while reading
snapshot 1. It verified existing objects instead of uploading them.
All six IDs stayed warm. These are lookup-only times in ms on one host.

| Reader | Idle median / p95 | During rebuild | After |
|---|---:|---:|---:|
| Resident | 6.69 / 22.91 | 5.94 / 17.38 | 6.45 / 15.90 |
| One process per page | 1.48 / 5.11 | 1.16 / 5.35 | 1.20 / 4.52 |
| One ZeroLang page process | 0.93 / 3.14 | 0.70 / 5.56 | 0.92 / 3.34 |

The last row shows why the dashboard reports p95 alongside median.
The 78 in-progress probes of that reader had a lower median and a
2.42 ms higher p95. The guest, network and other workloads were shared.
There is no multi-node throughput claim here.

## Concurrent Parquet reads

**A warm index does not protect the data connection.** We added a second
test because the preceding timing loop stops once it has the matching
groups. Here every search also fetches real Parquet ranges from private R2,
runs both SQL engines and checks their answers. Both indexes and the file
offsets are warm. The reader is pinned to snapshot 1. It is never allowed
to serve that snapshot as a newer version.

Each round runs SQL alone, a writer alone and both together. Six rounds
cover all six orders. Each SQL burst has 16 short searches (one or two
matches) and one 60-match query. Both index types and both SQL orders
are represented. The control repeats each search in the same position
and order. The writer reconstructs the same 1,439 groups from R2 with
ten dictionary requests in flight, checking six previously uploaded
objects by HEAD. All 102 concurrent queries finished within the writer’s
active interval.

| Median time | SQL alone | With writer | Paired change |
|---|---:|---:|---:|
| 1–2 matches, ZeroDuck | 199 ms | 349 ms | +62.7% |
| 1–2 matches, DuckDB | 197 ms | 341 ms | +57.7% |
| 60 matches, ZeroDuck | 2.67 s | 3.61 s | +35.4% |
| 60 matches, DuckDB | 2.83 s | 3.49 s | +25.4% |
| Index rebuild | 16.45 s | 18.10 s | +5.8% |

The paired median increase per short search was about 118 ms for each
engine. Fetching and staging increased by 113 ms, while the lookup
itself increased by 0.31 ms. These are separate medians. The short
search p95 moved from 353 to 1,031 ms in ZeroDuck and 366 to 1,114 ms
in DuckDB. Other host work was especially heavy in the first round.
All six rounds showed slower short searches. The figures measure the
shared host, relay and network together. They do not isolate a limit
inside R2. With only six large-query pairs, treat their tails as samples.

The [first replay](shared10.json) checked 412 SQL answers including
priming, transferred 2.594 GB and used 19,219 GETs and 719 HEADs with no
PUTs or retries. The request estimate is $0.0072 before allowances.
There were no warm index transfers. These experiments are separate
from the earlier scan comparison on the final snapshot.

### Giving SQL priority

In a [priority trial](priority.json) and a [repeat](priorityRepeat.json),
we kept the same queries and changed just when the background writer could
start its next request. Each trial included all six orders of SQL alone,
SQL alongside the normal writer and SQL with reader priority. In both
overlap conditions the first query started once the writer had requested
its tenth dictionary. For the figures below, we used only searches that
finished inside both rebuilds. The writer timing includes the full job.
These are independent repetitions of a 3.60 GB replacement on private R2.
Each writer checks existing outputs by HEAD. No Iceberg commit was made.

[ReadPriority](../../census/ice_traffic.py) is optional. One gate wraps
the writer's object client and the reader signals the start and end of
a burst. While a reader is active, new writer requests can start only if
doing so keeps the total at two or fewer. Existing transfers drain. For
example, the first run had eleven requests already in flight when each
burst began. Releasing the last reader restores normal concurrency.
No lock is held across I/O. The policy coordinates one process. Readers
on another machine cannot signal this gate.

**Short searches stayed within 2.1% of the idle baseline on paired
medians.** Across all 12 rounds, all 204 searches finished during
the corresponding rebuild in both conditions. Each cell gives the
median and p95 time to a checked answer in milliseconds. The last two
columns show the median percentage change for the same query, in the
same position, with the same SQL order. Percentages calculated from
the overall medians can differ from those paired changes.

| Matches and engine | Alone | Shared | Priority | Priority vs shared | Priority vs alone |
|---|---:|---:|---:|---:|---:|
| 1–2, ZeroDuck | 207 / 390 | 293 / 556 | 212 / 415 | −27.4% | +1.9% |
| 1–2, DuckDB | 207 / 406 | 296 / 584 | 208 / 422 | −26.4% | +2.0% |
| 60, ZeroDuck | 2,697 / 3,628 | 3,326 / 3,791 | 2,832 / 4,612 | −18.3% | +4.1% |
| 60, DuckDB | 2,732 / 3,753 | 3,383 / 3,981 | 2,953 / 4,909 | −13.6% | +4.2% |

The first trial showed +5.01% and +5.02% against idle for short searches,
just over the 5% investigation threshold. Repeating the same limit with
a different order gave +1.22% and +1.71%. Against an unrestricted writer,
both trials showed a benefit for short queries. For ZeroDuck it was 28.5%
and 25.3%, for DuckDB 27.6% and 23.7%. We retained all observations and
pooled raw timings. These 192 short searches per condition came in
12 bursts on a shared host. They are correlated. The twelve 60-match
observations per condition have especially uncertain tails. Here p95
is the maximum, and it got worse for both engines.

The median paired saving on short searches was 75.6 ms for ZeroDuck and
72.7 ms for DuckDB. Fetching and staging saved 69.5 ms and the index
lookup saved 0.21 ms, calculated separately. The writer lost time in
10 of 12 rounds. Median rebuild time rose from **17.55 s to 21.23 s**,
a paired increase of 3.48 s or 20.1%. Favoring interactive traffic on a
shared connection bought these readers about 70–76 ms. On a separate
connection there is no measured gain, so the default stays unchanged.
A sustained read stream could delay publication further and make a
newer query pay to search uncovered data.

**Snapshot choice matters.** Our contention tests kept readers pinned to
snapshot 1. In the separate snapshot 5 test, searching for ID 10001
before the replacement files had index coverage took 508 GETs and
3.615 GB. Waiting for coverage brought that to 56 GETs and 139.90 MB.
Even one such search during an extra 3.5 seconds of lag could add
452 GETs and 3.47 GB. No extra transfer is incurred if no such query
arrives. Keep measuring time to coverage alongside read latency.

**Network cost stayed constant.** Each foreground condition transferred
1,440,753,372 bytes in 996 GETs. Each writer condition received
1,114,936,452 bytes in 17,808 GETs and 612 HEADs. There were no warm
index requests. Including setup and priming, the two priority tests
checked 1,232 answers, downloaded 6.629 GB and used 39,434 GETs plus
1,438 HEADs, with zero PUTs or retries. The marginal request estimate
is $0.0147. The [offline audit](../../census/shared_audit.py) rebuilds
the comparisons from the saved timings and checks their network counters.

## Compactor handoff

Option A follows a committed Iceberg change and reads the new Parquet
dictionaries from R2. Option B extracts them from each closed output
before commit, uploads immutable postings, then verifies the committed
change before publishing the directory. A wrong draft falls back to A.
A separate local Iceberg commit tested both paths, including a deliberately
invalidated draft. Publication after a commit still has a crash window.
Live compactor deployment and garbage collection of unreferenced drafts
remain future work.

We replayed all four rewrites with unchanged local inputs. Every output
file matched the original committed bytes. The staged and independent
lists agreed for all 3,167 changed groups. The replay made real private
index uploads and reloaded the real committed metadata. It neither wrote
another table version nor measured a production notification service.

| Output | Local rewrite | Including staging | Extra before commit | Publish after event | First lookup including publish |
|---|---:|---:|---:|---:|---:|
| 1.22 GB | 49.87 s | 48.75 s | −1.12 s | 0.60 s | 0.83 s |
| 1.24 GB | 36.20 s | 47.83 s | +11.63 s | 0.60 s | 0.97 s |
| 1.16 GB | 31.55 s | 33.44 s | +1.88 s | 0.55 s | 0.90 s |
| 3.60 GB | 107.94 s | 112.65 s | +4.71 s | 0.53 s | 0.96 s |

One pair per rewrite, alternating order. The negative difference is noise.
The largest job actually spent 7.24 s capturing lists and 1.26 s folding
and uploading them. Background variation in the full rewrite explains
why that sum differs from the paired 4.71 s. The peak stored draft lists
used 89.94 MB. Both variants exclude remote data upload and the catalog
commit itself.

To isolate post-commit latency, we repeated each change four times in
balanced order. Each side warmed ID 10001 on the prior snapshot and
checked every would-be upload against R2 with a HEAD. The second side
reconstructed the draft from its previously published bytes without
the target identity. It had to match the newly discovered commit again.

| Rewrite | A, independent | B, staged | First B lookup requests |
|---|---:|---:|---:|
| 1 | 7.94 s | 0.63 s | 4 |
| 2 | 7.29 s | 0.74 s | 4 |
| 3 | 6.85 s | 0.72 s | 4 |
| 4 | 14.73 s | 0.51 s | 7 |

The largest staged update avoided 1,439 dictionary GETs for 89.96 MB,
plus 45 footer GETs and 45 file checks. Its actual writer used five
GETs for 55,131 metadata bytes and seven PUTs totaling 1,300,818 bytes.
With just one key primed, the first reader fetched seven objects or
ranges totaling 174,932 bytes. Cycling all six IDs between the original
replays forced eviction and required 21 reads totaling 496,265 bytes.
Cache history is part of a defensible freshness measurement.

## Where the reader stops

These are defaults of the [experimental adapter](../../census/ice_limits.py).
The tightest applicable bound wins. They are not a global memory limit or
a promise that any Parquet data fitting those counts can be handled.

| Resource | Admission rule |
|---|---|
| Resident | 128 files, up to 32 groups each, 256 MiB of decoded key lists |
| Paged | 65,536 files, 1,048,576 groups total, 4,096 groups per file |
| Directory | 16,000,000 serialized bytes, including live file and group mapping |
| Dictionary | Signed INT32, up to 131,072 entries per group, supported complete dictionary encoding only |
| Posting blocks | Up to 256 groups, 4,194,304 key/group pairs, 2,048 keys per page |
| Page cache | 64 slots, 4 MiB decoded postings per reader, up to eight concurrent page reads |
| Cold lookup | 512 index requests and 32 MiB across routing and leaf pages together |
| SQL | 4,096 selected files, 4,096 data ranges, 8 GiB projected bytes, 64 MiB admitted serialized footers |
| Staging | Largest SQL batch plus 256 MiB free disk reserve, up to 256 MiB of compactor key lists |
| Queue | One active target plus one pending target per writer instance |

The small format is selected once when it fits. Crossing its limits
activates the paged representation. It can reuse prior verified lists.
Stored pages are independently compressed, hashed and range-addressed.
The host checks the active snapshot, file identities, sizes and coverage.
Admission failures never become negative answers. A failed guest exchange
invalidates the reader session. The budgets cover separate structures.
Transient traffic, decompression, Arrow, decoded metadata, guest memory,
filesystem blocks and SQL workspaces incur additional costs. In particular
a small search can still pay to open a large snapshot.

The SQL batch width is 107 in this fixture. A test used 130 files and
4,287 groups, including a hit beyond the first batch. Disjoint partial
counts and sums are combined by the adapter and checked against the
expected answer, preserving an empty sum as NULL. This scope assumes
the pinned Iceberg v2 schema, immutable names and no delete files.

### How far the scale test went

These synthetic tests use **eight keys per group** and a local object
store with the real ZeroLang folder and probe. They isolate layout from
Parquet and network costs. Each lookup has exactly one matching group.

| Files | Groups | Key order | Directory | Page reads |
|---:|---:|---|---:|---:|
| 8,192 | 1,048,576 | Clustered | 3.24 MB | 1 |
| 32,768 | 524,288 | Clustered | 8.53 MB | 1 |
| 8,208 | 131,328 | Interleaved, direct | 2.14 MB | Rejected before 513 reads |
| 8,208 | 131,328 | Interleaved, routed | 2.23 MB | 4 |
| 32,768 | 524,288 | Interleaved, routed | 8.90 MB | 9 |

A key can be rare while its value lies inside almost every block’s range.
The optional upper level maps a key to candidate blocks. It cut the
8,208-file case to 19,473 bytes in four reads. Compressed postings grew
from 2.70 to 5.06 MB. The 32,768-file mixed case took 33,107 bytes.
Disjoint ranges keep the direct path. Very common keys or wide leaves
can still exceed the lookup limit. The cache test cycled six real IDs
three times. The 100 KB and 1 MiB settings each read 70 pages per pass.
At 4 MiB the three counts were 57, 0 and 0.

This is **one node** opening the full directory. A table of a million
files cannot fit. A petabyte at 512 MB per object has about 1.95 million
files. Partitioning the inventory and bounding the total work across
partitions is still necessary. See the [scale plan](../../../INDEX-SCALE.md).

### What was verified

The [hand-written page reader](../../../engine/index/cache.hex) is a
4,752-byte Linux AArch64 ELF. ZeroLang 0.17 verified coverage of the
656 executable bytes (164 instructions) and the allowed Linux calls
`read`, `write`, `mmap`, `munmap` and `exit`. Headers and code have separate
permissions. Tests covered 17,634 independently calculated masks over
all 256 widths and slots, signed extrema, five short-I/O cases, 39
truncations and 13 invalid frames. The checks do not establish a proof
of SQL correctness, the complete parser, corrupt input handling or
the distributed protocol. Use trusted, immutable study files.
