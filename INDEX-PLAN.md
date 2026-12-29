# Can a small local index make sparse Parquet reads faster?

**MovieLens 32M · [Results and decision](benchmarks/results/movielens/README.md)**

## Implementation log

The decision criteria below predate the trials. Keep the four-arm comparison on the shared file index as the primary test. Report experiments giving only ZeroDuck sub-file masks separately from the matched group control.

| Step | State | Evidence and next decision |
|---|---|---|
| 1. Freeze inputs | Complete | [CSV checks](benchmarks/results/movielens/source.json), [all layout hashes](benchmarks/results/movielens/layouts.json) and [workload hashes](benchmarks/results/movielens/workload.json). Each popularity band has 40 development and 10 reserved movie IDs. |
| 2. File index | Complete | [Exact indexes](benchmarks/results/movielens/verified.json) checked for each layout. The 32-file index occupies 675,472 bytes. [Local proofs](benchmarks/results/movielens/proofs.json) cover selected operations. |
| 3. Four-way development runs | Complete | [All summaries](benchmarks/results/movielens/summary/). Tested ordering, file counts, CPU budgets, CLI lifetimes and projections. Confirmed group routing from the SQL plan. Tested page hints, worker dispatch and the equivalent DuckDB range filters. |
| 4. Refresh and correctness | Complete | 20 cases each for the [binary](benchmarks/results/movielens/refresh-binary.json) and [text](benchmarks/results/movielens/refresh-text.json) builders, including append, replacement, removal and failures. [Regression log](benchmarks/results/movielens/verify.log). [Full and incremental costs](benchmarks/results/movielens/costs.json) for all index formats. |
| 5. Held-out decision | Complete | [Both engines passed the file-index gates](benchmarks/results/movielens/audit.json) and all 16 reserved trials are recorded. On the same file index ZeroDuck reached 1.50× geometric and 1.59× summed against DuckDB. Keep the release executable unchanged. |
| 6. Continuous updates | Load sensitive | [100/s](benchmarks/results/movielens/stream/long100.json) and [500/s](benchmarks/results/movielens/stream/long500.json) passed the two-minute checks with [pinned reads](engine/index/README.md#updating-just-one-file). At 500/s, 26 changes still took over a second. All four [busy-host repeats](benchmarks/results/movielens/README.md#how-much-does-load-on-the-host-matter) missed at least one target and every answer was correct. |
| 7. Reader and lake economics | HTTP complete | [Single-node and petabyte design](INDEX-SCALE.md). [50 cold and repeated HTTP comparisons](benchmarks/results/movielens/wire.json) with real GET counts. No cloud latency claim. |
| 8. Cost of delayed visibility | Model complete | [Fixed batch intervals](benchmarks/results/movielens/batch-cost.json) on two streams of 380 pinned reads. At 100 updates and 100 cold queries per second, delaying visibility by 100 ms saves about 90 uploads/s but adds 949 GETs/s and 19 MB/s. |
| 9. Reuse during compaction | Tested locally | [Stable group identities](benchmarks/results/movielens/group-oracle.json) and [pure 16-to-1 merges](benchmarks/results/movielens/README.md#reusing-index-entries-when-files-merge) matched the original memberships. Keeping the entries local saves a potential 261 KB reread per merge. Two loaded runs failed the lag gate. |
| 10. Cached metadata | HTTP complete | [150 paired reads](benchmarks/results/movielens/wire-metadata.json) with cold data. Caching 524 KB of file metadata reduced rare group reads from 8.1 to 2.7 GETs on average. |
| 11. Remote R2 | Public trial complete | [60 matched queries, 36 native controls and 96 index updates](benchmarks/results/movielens/R2.md). With half the index missing both engines needed about 200 ms more per query. R2 is now active. |
| 12. Replay measured lag | Private runs complete | [140 answers, 24,716 GETs and 7.95 GB](benchmarks/results/movielens/PRIVATE-R2.md) matched the local controls, including both recorded schedules. At 500 changes/s, a one-second lag cost 1.42 MB per search in the measured sample. The [population model](benchmarks/results/movielens/remote-controls/movie-population.json) shows much higher relative exposure for rare movies. |
| 13. Append-only and compaction | Private runs complete | [Matched layouts](benchmarks/results/movielens/PRIVATE-R2.md#what-compaction-changes). On the same 500,004 rows, compaction made both engines about 2.5× faster with 43% more data. Verified 176 paired answers, 768 index installations and 128 native HTTP answers. |
| 14. Index persistence | Private runs complete | [Eight recoveries and 160 SQL answers](benchmarks/results/movielens/PRIVATE-R2.md#querying-a-recovered-index) passed. Batching 16 entries cut writes from 65 to 5 per burst. At 500/s, immediate visibility while uploading saved 69% of the read bytes at the end of the burst. |
| 15. Continuous publication | Partially tested | The [large-job replay](benchmarks/results/census/README.md#rolling-12-gb-jobs) measures contention, lag and drain with up to four uploads in flight. The small-file MovieLens experiment still needs a sustained remote publication test. Its short 500/s burst suggested about 286 files/s before manifest writes. |
| 16. Gigabyte-scale changes | Complete | [CELLxGENE plan](CENSUS-PLAN.md) and [results](benchmarks/results/census/README.md). All 186 SQL answers passed. Verified 96 replacements and eight appends on private R2. 3.65 GB changes met 12/12 deadlines at twenty seconds and 8/12 at ten. |
| 17. Independent Iceberg index writer (A) | Complete | [Four real replacements on R2](benchmarks/results/census/ICEBERG.md). First reader lookup in 12.57–15.70 s after three ~1.2 GB jobs and 32.43 s after 3.60 GB. The largest update read 92.97 MB to build the new segments. |
| 18. Producer integration (B) | Replay verified, live deployment pending | [Compactor handoff](benchmarks/results/census/CAPACITY.md#compactor-handoff). The 3.60 GB rewrite avoided 1,439 dictionary GETs. One replay added 4.71 seconds to the local rewrite. The first lookup took 0.96 seconds after simulated commit with actual private index uploads. |
| 19. Capacity and read controls | Verified on one node | [Limits and timings](benchmarks/results/census/CAPACITY.md). A 4 MiB posting cache, routing masks where key ranges overlap, two pending or active jobs combined, and [repeatable read checks](benchmarks/census/README.md#bounded-index-and-read-controls). |
| 20. Partitioned metadata | Future work | [Scale plan](CENSUS-PLAN.md#reader-capacity-and-read-latency). Partition the current 16 MB directory. Measure independent readers, existing limit enforcement, cold tails and orphan cleanup. |

### Remote reads with a delayed index

Hold the data snapshot, SQL and network path fixed. Repeat each indexed
search with coverage intentionally delayed. A live version without the
matching index entry is always eligible for a scan. Check the selected
units and the final result separately. Empty candidate masks fall back
to the full scan. Index building, version admission and the one-time
cost of caching footer metadata are reported separately. Time the real
ZeroLang lookup, fetching and staging projected ranges, SQL parsing,
planning and the result. Neither engine shares downloaded column data
between timed queries. Rotate the order and record every observation.

* **Independent public control.** DuckDB's [R2-backed orders file](https://ducklake.select/docs/stable/duckdb/guides/using_a_remote_data_path)
  has 16 row groups. Test counts and order-key sums for customer IDs
  from the low, ordinary and high ends of row-group coverage. Include a
  match in the last group. Compare complete coverage with the most recent
  1, 4 and 8 groups missing. One group is a unit of work, with no claim
  about how many milliseconds a real writer would take. Keep this small
  on the public endpoint. Treat the Cloudflare cache state explicitly.
* **Private MovieLens.** Reuse the verified immutable stream inputs.
  At 100 changes per second, compare complete coverage with versions
  from 10 ms, 100 ms and one second earlier. Include a later test at
  500/s and the actual observed update schedules. Report both the age
  and the number of still-live objects without index coverage.
* **Sensitivity to the five timed keys.** Recompute cold requests and
  body bytes over every movie present at each of the twenty predetermined
  timestamps per rate. Report equal movies, equal popularity bands and
  rating-weighted draws separately. Exclude absent keys and keep the
  calculation separate from measured remote latency. Require exact
  agreement on requests and bytes for each timed key before using it.
* **Accounting.** Record GETs, HEADs, retries, response body bytes,
  time waiting for the ranges and total time. Use the same adapter
  for the four primary paths and separate native DuckDB HTTP controls.
  Report marginal Standard Class B operation rates and free egress
  separately from actual bills. There may be provider caching,
  rounding, allowances and adapter costs.
* **From missing groups to time.** Measure a commit containing all
  sixteen orders groups, with metadata already known. Time each
  installation from the same start until 8, 4, 1 and 0 groups remain.
  Compare the decoded column available at write time with reading the
  compressed key column from R2 using either one or four connections.
  Preserve group order. Repeat in the opposite order and verify all
  vectors. Keep this clock separate from timed reads at fixed coverage.

### Separate the changing files from the base

Use the first 64 disjoint small appends from the pre-existing stream
and the four files that compact precisely those rows, in their original
order. Verify equality of both projected columns. Pin the same logical
snapshot. Do not remove any rows while the index catches up. The file
count is limited to 64 by the harness, so the longest delay measured
on this partition is when all 64 files are still unknown.

* Use a fixed hash order to choose two keys in each of four file coverage
  bands across the small files. Include keys that only appear at the end.
  The exact same eight searches run in both layouts, in both engines with
  and without the shared index. Keep the primary stream results separate.
* Compare a current index with 1, 5, 10, 50 and 64 pending appends.
  The first four counts represent 10 and 100 ms at 100 or 500 arrivals/s.
  A compacted output is unknown if it covers any pending input. Measure
  each distinct compacted coverage once per key and engine. Count both
  requests and extra bytes. A 16-to-1 merge can eliminate up to 15 out
  of 16 requests yet make a single selective read substantially larger.
* Separately measure commit-to-index acknowledgement for those 64 small
  objects. Compare capture of decoded keys at the writer to one or four
  concurrent remote reads of only the compressed keys. Pace arrivals
  independently of completion, repeat in reverse order and verify all
  vectors. This short burst is a diagnostic, not a sustained ingest SLA.

### Compare immediate visibility with remote persistence

Use the same 64 append files and the same eight searches. At 100 and
500 simulated arrivals/s, emit the actual ZeroLang index bytes. Compare
one immutable object per file with one per 16 arrivals. Cap uploads
at four in flight. Reverse trial order on the second pass. Expect a
16× reduction in segment writes with the same useful bytes. There is
no tuning sweep. Count the immutable root separately.

Record three clocks. An entry can help local readers once installed.
An individual segment can be acknowledged by R2 later, potentially
out of order. An independent reader with only the immutable root can
recover the whole snapshot once that root is available. Include the
cost of opening it cold. Verify each vector against its pinned source
and probe the recovered index in a fresh guest process. Skip no file
with missing coverage. Compare both readers at the burst boundary for
all distinct observed masks against complete coverage and full scans.
Reuse equal masks and keep modeled traffic separate from timings.
Report publication as a private prototype. No live table changes, public
endpoint, shared latest-version pointer or catalog transaction is needed.

### Decision for the next experiment

Freeze lookup tuning here. In the [private bursts](benchmarks/results/movielens/PRIVATE-R2.md#can-updates-keep-up-with-arrivals)
four concurrent reads cut mean backfill time from 4.27 to 1.84 seconds at
500/s. Capturing the entries at the writer avoided 64 GETs per burst.
Use [the per-query
network budget](INDEX-SCALE.md). Count the cost of finding each key,
opening the index and fetching data, including cold starts. A 10 ms
dependency can cost as much as transferring 10 MB at 1 GB/s. A small
local CPU gain matters only if it changes end-to-end latency or capacity.

For updates, serve recent entries immediately and batch their durable
publication. Test recovery from an interrupted writer by replaying the
authoritative changes, including deletes, while readers retain their
original file versions. The current bounded window and single reader
demonstrate a local mechanism. A petabyte design needs a directory
partitioned by key, durable recovery and measured limits on file fan-out.

### What prompted the finer indexes

On the development sample the 51–500 band retained 95.9% of files, yet 42.8% of groups contained results. That triggered the row-group experiment. Each column has seven data pages per group in these layouts. Investigate deeper pruning only if the group-level profile shows enough residual work. The [offline storage model](benchmarks/results/movielens/storage.json) counts compressed candidate column chunks before engine-specific pruning. It cannot measure physical disk or object-store traffic.

### Decision rules fixed before opening the reserved results

- Use the **32-file, four-CPU, user-order, COUNT plus SUM** comparison as the primary result. Give both engines the same externally selected paths and charge for routing. Compare with SQL-bound ZeroDuck separately. Report a fresh-CLI comparison including process creation separately from the primary service setting with a persistent DuckDB CLI and a fresh ZeroDuck per request. Cache state is warm throughout.
- Judge the 1–5 stratum by paired geometric speedup versus each engine’s own full list, with 95% intervals resampling whole keys. Apply the 5% broad-query limit to the median of per-key latency ratios across the two most popular strata together. Show the two strata, the frequency-weighted workload and the unfiltered control separately. A single repeated control has no between-key interval.
- Compare systems with the geometric mean of paired ratios on five equally weighted bands. Also show total time for those statements. Count the served catalog plus manifest against the 5% size budget. Account separately for cached builder partials, retained versions and the cost to admit a manifest. Report a second size figure including the partials.
- Results on sorted data, 128 files, one file, one CPU, COUNT alone and group masks are sensitivity tests. Keep every run, including negative results. Neither a faster startup nor a different physical index demonstrates a faster scan kernel.

### Additional controls before the held-out runs

The measured input path is **local VM storage with a warm filesystem cache**. Tailscale serves the report only. The tests cannot forecast object-store latency, GET counts or physical I/O.

The mid band retained enough work after group filtering to try page hints. The reader can skip selected predicate pages using one tag byte per matching group. Compare the cost with the same reader using group masks alone. A large index with little benefit on weighted requests should stay experimental.

DuckDB can consume group masks through SQL ranges on `file_row_number`. Test this on one file and on 32 files. The 32-file variant sends files with identical masks through one scan and combines the scans with `UNION ALL`. Reapply the original predicate inside every arm and charge for constructing the SQL. Use the exact physical group width only after validating all boundaries. Compare with the simpler file list even if the finer DuckDB filtering prunes more data. Keep the original primary test and gates unchanged.

In development the 32-file control took about 25 scans to express the typical mid-band mask. The range query helped rare IN lists but lost time in the mid band. A proposed 75% cutoff experiment was withdrawn before testing. Keep the unconditional controls and focus on index maintenance.

## Original design

Start with one question. When ratings are stored in user order, can we cheaply find the files containing a given movie, then let **either DuckDB or ZeroDuck** compute the answer? A catalog shared by both engines separates the benefit of skipping files from the benefit of a faster reader.

**First decision.** Spend one iteration on exact movie-to-file membership. Keep it only if the savings survive lookup, planning, file opening and result production. Defer distributed infrastructure, Iceberg integration and new reader instructions until we have evidence.

## Why this dataset

[GroupLens MovieLens 32M](https://grouplens.org/datasets/movielens/32m/) is a stable 239 MB download. Its [README](https://files.grouplens.org/datasets/movielens/ml-32m-README.html) describes 32,000,204 ratings, 200,948 users and 87,585 movies across the release. Ratings arrive ordered by user, then movie. The ratio of ratings to the full user × movie grid is about 0.18%. Measure the actual distinct counts and occupancy of ratings.csv separately.

One dataset gives us a natural control (user lookups already benefit from ordering), an opportunity (rare movies scattered among users), a failure case (popular movies present everywhere), and a measure to sum. [LiveJournal](https://snap.stanford.edu/data/soc-LiveJournal1.html) has more edges but lacks a rating measure. MovieLens is small enough for frequent local repeats. It cannot establish S3 latency or terabyte-scale performance.

**Data terms.** Fetch from GroupLens and verify the published checksum. Keep downloads, converted data and indexes out of Git. Publish the recipe and aggregate measurements. Credit Harper and Konstan, [The MovieLens Datasets](https://doi.org/10.1145/2827872), in publications. GroupLens requires permission for commercial or revenue-bearing use. Redistribution including transformations carries its terms. The repository MIT license covers our code separately.

## First experiment

1. **Freeze the input.** Convert ratings.csv once, preserving order. Use signed INT32 user_id, movie_id and rating_x2 (parse decimal stars exactly and double to 1–10), plus INT64 rated_at (Unix seconds). Validate counts, ranges and integer sums against CSV. Use Snappy and statistics, record writer version, encoding and actual row-group sizes. Hash every artifact outside timing.
2. **Choose layouts before tuning.** Primary layout has 32 contiguous files with roughly 1M rows each and 125k rows per group. Also test one file, 128 files and a matched 32-file copy sorted by movie then user. Keep equal rows, codec and group targets. Record bytes and sort cost. The single file exposes pure routing overhead. The sorted copy tests whether changing layout alone beats maintaining an index.
3. **Build one sidecar.** Assign each immutable file an ordinal in a versioned manifest. Store sorted distinct signed movie keys and one exact file bitset per key. Repeated ratings set the same bit. The initial 87,585-title estimate was about **0.70 MB**. The [ratings CSV](benchmarks/results/movielens/source.json) contains 84,432 distinct movie IDs. At four bytes each for the key and mask across 32 files, those entries occupy **675,456 bytes** before headers and manifest. Measure actual bytes, peak RAM, build seconds and bytes read. Read only movie_id to build membership.
4. **Route a bound predicate.** Look up equality or union the masks for IN. Select files in input order, retaining duplicate occurrences. Reapply the full SQL predicate in both engines. DuckDB receives an [explicit file list](https://duckdb.org/docs/data/multiple_files/overview). ZeroDuck receives the same paths as arguments with [FROM t](engine/sql/README.md). A verified empty set must preserve SQL aggregate semantics. Initially fall back to the full scan for empty masks and report misses separately.
5. **Keep the implementation portable.** Use ZeroLang for the builder and lookup logic. A benchmark harness may prepare data, time runs and pass paths to either engine. Start from a structured query specification shared by SQL rendering and routing. Label that experiment as externally routed. No regex SQL rewriting, precomputed per-query answers or hidden preselection. Before claiming transparent SQL, bind predicates inside ZeroDuck and include that work in the clock.

### Workload to freeze before the first optimization

| Family | Predicate or operation | What it tells us |
|---|---|---|
| Movie lookup | movie_id = M, split into 1–5, 6–50, 51–500, 501+ ratings and top 1% by popularity separately | Where file coverage saturates |
| Multiple movies | movie_id IN (eight distinct IDs), rare and mixed sets | When the mask union becomes too broad |
| Residual filter | movie_id = M AND rated_at >= T | Can we prune safely while the engine checks the rest? |
| User lookup | user_id = U | Existing statistics on clustered data |
| Two dimensions | user_id = U AND movie_id = M, known hits and absent pairs | Whether a second index could help |
| Controls | Missing movie, unfiltered sum, popular movie, unsupported OR branch | Empty results, fallback cost and correctness |

Use this query shape for the first three families, substituting actual integer literals at runtime.

~~~sql
SELECT count(*), sum(rating_x2)
FROM t
WHERE movie_id = 123 AND rated_at >= 1451606400
~~~

Also run COUNT(*) alone for comparison. Keep it separate from reads that must fetch a measure. Sample 50 distinct keys per nonempty stratum where possible. Assign top 1% first to avoid overlap. Use deterministic hash splits of movie IDs, seed 42, 80% development and 20% held out. Freeze disjoint lists, IN sets and timestamp cutoffs in a manifest. Reserve held-out runs for milestone decisions. Report equal-weight strata and a separate rating-frequency-weighted simulation. Neither represents observed production traffic.

## How we will judge a win

| Same input and output | Full list | Index-selected list |
|---|---|---|
| Pinned stable DuckDB | D | D+i |
| Default ZeroDuck | Z | Z+i |

Report D / (D+i) and Z / (Z+i) for indexing, D / Z for scan speed, and (D+i) / (Z+i) for the remaining engine difference. **Track the original 2× goal against indexed DuckDB too.** D / (Z+i) describes the combined system. Credit each improvement separately. Include sorted DuckDB as a practical alternative.

- Use the same Linux ARM64 host, CPU budget, storage and files. Pin versions and hashes. Run one and four threads where supported. Match process lifetimes, separate cold process from warm repeated queries, and label cache state honestly. No VM startup in query time.
- Time from request through routing, path construction, SQL parsing, planning, execution and result consumption. Use paired randomized order, two warmups and at least seven timed passes. Report per-family median and p95 latency, summed paired times, geometric mean of paired speedups and 95% bootstrap intervals over keys. Keep raw runs. Separate profiling from timings.
- Record candidate and opened files, groups read if observable, bytes read, CPU, peak memory and index size. Record unavailable counters explicitly. Compare exact outputs with unpruned DuckDB and independent CSV-derived totals. Re-run the existing SQL regression suite before promoting any reader change.
- **Working budget, not a forecast.** If file work is 80% of latency, 2/32 files survive and routing costs 5% of original time, the model gives 1 / (0.20 + 0.80 × 2/32 + 0.05) = **3.33×**. If all survive it gives **0.95×**. Measure the inputs. Fewer files alone never establishes a speedup.
- **Proposed gate.** Zero wrong answers. Target ≥2× held-out rare-lookup speedup versus each engine’s own scan, with the lower confidence bound above 1×. Limit broad-query median regression to 5% via bypass. Target index size ≤5% of compressed data. Report failures per engine. Compute break-even queries per refresh as build or refresh seconds divided by mean seconds saved per query across the declared mix. If savings are nonpositive, there is no break-even.

## Correctness and refresh

Pin one immutable manifest per query. Publish a new index generation only after verification. Use trusted immutable object identities, never a path alone. Missing, stale, corrupt or incompatible coverage must cause a scan of affected live files. Unsupported predicates fall back. An indexed AND term can narrow candidates. OR requires safe coverage of every branch.

Simulate daily ingestion by withholding a final shard, appending it, replacing two shards with a compacted file, then removing a shard. Test queries before and after each index refresh, including keys present only in new files. Never add replacement rows to the originals. Test interrupted publication, duplicates, NULLs and empty results with separate fixtures. Measure refresh work and fresh-query overhead.

For the prototype, rebuild only changed per-file memberships and republish the merged catalog. A daily schedule is sufficient for this test. Compare daily versus per-change work on the same replay. Real Iceberg support requires snapshot-aware file membership and delete handling. Reject unsupported snapshots or use a reader that honors deletes. A raw Parquet scan alone cannot guarantee Iceberg semantics.

## What earns the next iteration?

| Observation | Next experiment | Ballpark or stop condition |
|---|---|---|
| Most files survive but few groups do | Measure exact group coverage offline, then pass candidate groups to ZeroDuck workers | 1.82× ceiling if half of remaining time is group work and 90% of it disappears. Compare against file routing separately. |
| Group reads still dominate | Test row positions and page selection for SUM | If 80% of pages still survive, page reads alone offer at most 1.25× under equal costs. Stop there unless profiling shows another benefit. |
| COUNT dominates a real workload | Test exact row bitmaps and intersections | Removing 90% of total time caps the gain at 10× before lookup. Report index-only answers separately. |
| Local file pruning pays off | Replay on object storage with matched request tracing | Measure GETs, bytes, p95 and cost. ZeroDuck needs a remote read path first. No remote forecast from local timings. |
| Sorting wins across both access patterns or maintenance never pays back | Prefer layout changes and archive a negative result | Stop adding index layers. |

**Review checkpoint.** Return a coverage-versus-latency chart, four-way table, sorted control, refresh correctness log, build amortization and a go/no-go recommendation. Keep this campaign separate from the existing ClickBench headline. No change to the default reader during the experiment.

## Continuous updates (added before the streaming trials)

Freeze the query experiments at file, group, page and matched SQL range
controls. Index every non-null key. Frequency bands describe measurements
only. Spend the next iteration on update cost and correctness under load.

* Compare one immutable file at a time with re-merging cached memberships
  for the whole snapshot. Measure extraction separately from publication.
  Use identical committed inputs. A 100 ms full refresh can sustain at most
  ten changes a second on a serial lane. A 10 ms incremental refresh would
  raise that ceiling to 100, before contention and safety margin.
* Start with 28 stable files. Keep eight completed groups and up to 16
  small arrivals. Replace each set of 16 with one compacted file and expire
  the oldest group in that same manifest change. Repeat the same trace with
  new versions. A bounded window exercises slot reuse without simulating
  unbounded catalog growth. Track logical arrivals separately from rewrites.
* Replay at fixed times independent of the writer, initially 25, 100, 250
  and 500 changes/s. Include a stationary control and overload. Repeat a
  feasible rate for at least two minutes with active SQL reads on the same
  four CPUs. Track delay from scheduled commit to searchable membership,
  backlog, catch-up after load, memory and reader p50/p95. The first target
  is 100 changes/s with p95 lag under 1 s, less than one second of work
  pending at the end, and no growing backlog. For the measured sweeps
  compare the mean number pending in the final and first thirds of 1 s
  samples, allowing the larger of two files or 50 ms worth of arrivals
  as jitter. Only a run of at least two minutes can establish sustained
  behavior here. Report failures too.
* Pin the live file versions independently of index progress for every
  four-engine comparison. Missing or replaced versions must be scanned.
  Validate every SQL answer against the source, including fresh-row probes,
  and every candidate mask against the snapshot and published versions.
  Zero stale or missing results is a hard gate. A new empty directory
  should safely serve full scans while it recovers.
* Input files are prewritten, verified, local and immutable. First measure
  an in-memory directory under a trusted version allocator. Separate setup,
  hashing and durable publication from its timings. Exclude remote I/O,
  upstream Parquet writing and Iceberg metadata ingestion. No production
  real-time or end-to-end ingest claim follows from this test.

### Transfer costs on the frozen equality sample

Count HTTP requests and payload for cold DuckDB, an immediate repeat,
and a projection cache reading exact column chunks. The cache has a
manifest with lengths and stages sparse local files for ZeroDuck. Compare
the full and file-selected lists, then group masks and a coalescing
control with a fixed 256 KiB gap. Charge headers from the start of each
Parquet file and a 16 KiB footer probe. Apply all SQL predicates again.
Keep loopback traffic counts separate from the local four-way timing
claims. A provider test needs a real immutable object store, cold and warm
metadata, and a comparable range adapter for both engines.

### Index publication and read amplification

Use the saved two-minute 100/s and 500/s arrivals. Hold the query schedule
and exact snapshots fixed. Compare immediate publication on acknowledgment
with common 10 ms, 100 ms and 1 s time boundaries. Count one hypothetical
upload per nonempty batch and measure the packed vector bytes. Also
count vectors that could be omitted once the same batch has replaced
their files. Protect outstanding reader versions and fallback coverage.

On the same five movie bands, estimate cold GETs and payload for new
files where incomplete coverage forces unnecessary work. Meter the actual
file ranges once over loopback. Keep transfer estimates separate from the
four measured SQL times. This is a replay model with no storage latency
or queueing at the remote publisher. A 100 ms batch at 100 changes/s
can reduce publication requests by roughly 10×, while leaving roughly
five files waiting on average before accounting for compaction.

### Compaction without another source read

If complete input groups are kept in order, check the same 256 group
masks against the 128-, 32- and one-file cases. Only the group-to-file map
should need changing for membership. Recompute physical offsets separately.

For the rolling trace, each compaction combines all rows from the last 16
additions with no deletions, output splits or transforms. Buffer the verified
parent summaries and use their combined keys as input to the existing
ZeroLang builder. Check byte-identical membership for every file before
running 100/s and 500/s for two minutes each with pinned readers. This
could avoid all 0.26 MB of compressed movie reads per compaction if the
parent summaries are already local. Measure how much would remain if
they have to be fetched. Avoid claims about general Iceberg rewrites.
If users also need page offsets or deletes this construction alone is
insufficient.

Both initial reuse runs missed the one-second target under heavy host
load. Keep those failures. Repeat with the same executable for both
paths, first decoded then reuse at 100/s, reversing the order at 500/s.
Record host load separately. Use the repeats to check sensitivity, with
no changes to the writer, queries, or decision rules.

### Metadata round trips

Compare each cold projected read to the same files, key and column ranges
with only the immutable header and tail resident. The adapter already knows
file lengths. For one relevant row group the measured cold sequence has
three GETs. Caching metadata should remove two of them while saving only
about 16 KB. Count the initial fill, test the same SQL on the resulting
sparse files, and keep the actual DuckDB repeat as a separate control.
