# When a job adds gigabytes of sparse counts

**Follow-up.** A [separate streaming study](benchmarks/results/remote_stream/README.md)
uses one verified, compacted snapshot from these experiments. The query
node follows page references directly from R2 and keeps two temporary
files while grouped counts can spill to disk. The original update and
lag measurements still describe the earlier adapter.

**Scope of this study.** The five goals below are the completed CELLxGENE
experiments. The [next program](TPCH-PB-PLAN.md) stresses key components
on small local samples using the projected directory depth of a petabyte.

**Goal.** Measure how soon exact searches can use a multi-gigabyte change, how quickly the index falls behind, and what that costs in reads on private R2.

The [distributed validation plan](INDEX-VALIDATION.md) picks up after
the five experiments below. The [retirement pilot](verification/retirement/README.md)
covers a separate safety question that must be resolved before remote
cleanup.

## Next goals

**Priority on 29 December.** Measure the largest table, change rate and
search that keep results complete within fixed memory and network budgets.
The earlier 2× speed target is a reference point. Report the amount of
work admitted, the work left behind and the reason for any refusal.
Stop tuning single-host timing ratios once those limits are understood.

[Protocol, correctness evidence and limitations](INDEX-PROTOCOL.md) · [Experiment sources](benchmarks/census/) · [Results](benchmarks/results/census/)

| Goal | Evidence from this round | Decision or remaining check |
| --- | --- | --- |
| 1 · Publish | [Passed](benchmarks/results/census/live-pilot.json) on private R2, four snapshots, 24 reader checks and 84 SQL executions. Both [compactor and catalog races](benchmarks/results/census/PROTOCOL.md#when-a-writer-cannot-tell-if-it-committed) passed locally and on R2. | Keep snapshot roots immutable. An uncertain catalog write requires reconciliation before replay. Missing notifications never authorize skipping. |
| 2 · Stage | [Fresh 3.60 GB rewrite](benchmarks/results/census/live-stage-large.json) reached both readers in 1.997 s. [29 of 30](benchmarks/results/census/PROTOCOL.md#the-original-30-commits) met the target. [Six additional jobs](benchmarks/results/census/producer-recheck.json) all met it. Zero post-commit dictionary GETs. | [Producer time](benchmarks/results/census/PROTOCOL.md#producer-follow-up-on-the-same-files) missed the <5% goal in both comparisons, +5.08% over five pairs and +5.15% over six. Host load and encoding time varied widely. Keep both samples. |
| 3 · SQL | [55 R2 comparisons](benchmarks/results/census/native-r2.json), [prepared reads](benchmarks/results/census/prepared-large.json), [10 local reader proofs](benchmarks/results/census/index_protocol.json) and [262,144 bounded cases](benchmarks/results/census/lineage.json) passed. | [80 of 80 early statements](benchmarks/results/census/PROTOCOL.md#eight-bursts-on-private-r2) passed. Sharing metadata cut requests by 70%. At 10 early queries in 1,000 the modeled data transfer was 2.52 GB. |
| 4 · Workers | [Isolated](benchmarks/results/census/worker-fixed.json) four-worker builds reached 2.10× one worker. Continuous fixed queues reached [1.41×](benchmarks/results/census/worker-continuous-r2.json) and [2.17×](benchmarks/results/census/worker-blocks-r2.json) in separate runs. Sharing reached 2.33× in the latter. [17/20 jobs](benchmarks/results/census/worker-arrivals-r2.json) were admitted and verified. | Sharing saved [30.49% in rotated trials](benchmarks/results/census/worker-slots-r2.json) but only 6.83% under continuous load and won just one of two orders. Keep fixed queues as the default. Sustained 2× depends on conditions. |
| 5 · Scale | [Three cold R2 tests](benchmarks/results/census/lists-embedded.json) found 512 hits in 32,693 of 1,953,125 file descriptions. 512 requests, 5.79 MB, no extra warm GETs. [MovieLens](benchmarks/results/census/lists-movielens.json) passed five local cases. | [Wider data ranges](benchmarks/results/census/lists-sweep.json) cut request count by 25% but used 4.27× the bytes. Keep the smaller ranges. This scale test uses synthetic index metadata. |

Checked boxes mean the work and validation ran. The table records performance
targets separately, including misses. See the [67 checked inputs](benchmarks/results/census/protocol-checks.json)
and [largest local experiment](benchmarks/results/census/PROTOCOL.md#what-fits-at-781-million-files).
The dashboard keeps the history and removes estimates at completion.
Original results below remain as controls.

**First demo.** After a live 3.60 GB Iceberg compaction on private R2, two
warm ZeroDuck readers should both use the replacement files' index within
**3 seconds of commit** in at least 95% of trials. Keep the old snapshot
readable throughout. The actual readers have separate kernels and caches
on one Mac and share a network. The [28.03 s
independent build](benchmarks/results/census/PARTITIONS.md#update-lag-and-missed-notifications)
and [0.96 s staged handoff](benchmarks/results/census/CAPACITY.md#compactor-handoff)
used different replays, each with one reader on the writer's machine.

```text
Parquet writers or compactors ──► optional draft index per output file
                                              │
Iceberg commit ──► reconcile live files ──► verify drafts or build missing pieces
                                              │
                              one publisher writes the snapshot root last
                                              │
                                      shared private R2
                                    ↙                   ↘
                        ZeroDuck reader A         ZeroDuck reader B
                        independent cache         independent cache
```

### Capacity follow-up

- [x] Run full input and protocol tests, including two simultaneous
  compactions, uncertain commits, stale drafts and an old read in flight.
  Check physical membership even if a count and sum would still agree.
  [All 214 tests across 29 suites](benchmarks/results/census/PROTOCOL.md)
  passed without skips. This includes corrupting saved observations in
  memory to check the audit rejects partial answers and wrong charges.
- [x] Measure the cost of old Iceberg history independently of SQL.
  On version 160, [cold inventory reads fell from 163 to five](benchmarks/results/census/PROTOCOL.md#does-a-long-history-slow-down-cold-starts-or-warm-sql).
  Every skipped entry was a past retirement. Both warm hits and misses still
  required zero fresh index GETs.
- [x] Change the same eight files together and spread across eight regions.
  Test 65,536, 1,953,125 and 3,906,250 synthetic file descriptions using
  the [local scale harness](benchmarks/census/scale_change.py). Charge all
  index reads and writes, plus the cost of opening the parent root. Verify
  all moved row groups, lagged scans, unaffected partitions and old readers.
  At [3.91 million descriptions](benchmarks/results/census/PROTOCOL.md#scaling-the-same-change)
  the two layouts wrote 5.59 and 13.98 MB. The two selectors agreed on
  32 completed queries and six explicit refusals.
- [x] Locate the first capacity limits. Try the normal 256 MiB temporary
  inventory first. Where it refuses, retry with exactly the additional
  scratch space required. Keep the reader budgets fixed. A capacity error
  is distinct from an empty result. Test the next doubling if the writer
  and metadata checks still fit.
  The [7,812,500-file run](benchmarks/results/census/regional-quad.json)
  needed 1,015,625,000 bytes of temporary space. The flat control exceeded
  16 MB. The split index admitted 2,048 hits in eight partitions and
  refused 512 scattered hits. All 33 complete plans and ten refusals
  agreed between the shared selector and native SQL planner.
- [x] Test a split directory for the optional file lists. A projection from
  the actual compacted files puts the fully indexed directory above
  137 MB at a petabyte, against a 16 MB limit. Keep the flat format as a
  control. Reuse the existing packed ranges and replace only changed
  regions. At 1.95 million synthetic descriptions, updating one region
  could avoid most of a 1.61 MB manifest write. Check for higher cost on a
  cold scattered read, missing regions, interrupted publication, lag and
  old versions. The same request and byte limits apply. Stop at the first
  clear scaling boundary and document it.
  The [two R2 comparisons](benchmarks/results/census/PROTOCOL.md#do-independent-headers-save-traffic)
  found 49% and 11% lower update traffic but 6% and 15% more cold bytes.
  Retain opt-in use. The [model](verification/README.md#reusing-subdirectories)
  and a 16-version test cover region reuse and missing pieces.
- [x] Preserve the default local read checks and reproduce the proof
  evidence. The [first](benchmarks/results/census/read-protocol.json)
  and [repeat](benchmarks/results/census/read-final.json) checks each
  passed eight timing comparisons and 1,296 SQL answers. Eight verification
  scripts reproduced the saved proof results byte for byte.
  [Update amplification](benchmarks/results/census/PROTOCOL.md#what-fits-at-781-million-files)
  reached 4.65× for eight scattered changes compared with eight together.
  Keep local logical bytes distinct from billed requests.

**Stopping point.** The 128-hit query needed 333 cold requests at first
and 512 after one replacement per region. A broader query hit the separate
decoded header limit. Before changing either budget, measure the spread
of hits and updates on real data, including how many cold readers start
after publication. On private R2 five cold searches after a scattered
eight-file change consumed the byte savings from splitting the directory.
The study leaves production multi-host deployment, large live payloads,
remote object retirement and unsupported Iceberg delete files open.

### In priority order

1. [x] **Make updates live.** Run one independent writer from actual commits.
   Append a key that previously had no matches, then compact new and old files
   together. Drop, duplicate and reorder notifications, restart the writer
   mid-publication and restart one reader with an empty cache. Recover from
   committed manifests. Check each reader against a full scan of its pinned
   snapshot. Published indexes must work with the publisher offline.
2. [x] **Build alongside the producer.** Stage index entries as Parquet files
   close. Publish only after verifying the committed file identities and
   coverage. Rebuild missing or mismatched pieces independently. Target zero
   post-commit dictionary GETs for fully staged jobs, saving about 1,439 GETs
   and 90 MB on the large rewrite. Keep median producer overhead below 5%
   against matched jobs. Report total job time as well as visibility.
3. [x] **Let ZeroDuck choose what to read.** Start with integer equality,
   COUNT and SUM. Move index selection, snapshot checks, range planning and
   the wait-or-scan decision into the ZeroLang query path. Keep catalog and
   transport calls explicit. Test with no Python query planner. Under lag,
   allow a short wait within the query deadline, then scan uncovered groups
   if affordable. Broad queries should scan immediately when waiting saves
   no bytes. Unsupported deletes or exhausted budgets must fail explicitly.
4. [x] **Scale creation and catch-up.** Split new files across 1, 2 and 4
   workers, with one publisher verifying complete coverage. Test first builds,
   bursts and steady arrivals separately. Try 3.60 GB every 60, 30 and 10 s
   from prepared inputs, recording live producer throughput separately.
   The original trial tracked 2× groups/s on four workers. The current
   criterion is sustainable arrivals with bounded backlog. Stop
   adding workers if the shared connection saturates. Retry failed tasks,
   fence competing publishers and test cleanup with old readers still pinned.
5. [x] **Keep scattered lookups affordable.** Repeat the [synthetic scale
   test](benchmarks/results/census/PARTITIONS.md#how-far-the-directory-scales)
   with 512 matches spread across 1, 8 and 512 partitions. Try packed lists
   of 64 files. The best case cuts candidate descriptors from 1,953,125 to
   32,768. Pass the scattered case within 512 index requests and 32 MiB,
   preserving localized reads. Validate on a second real distribution.
   Report petabyte throughput only for a run on that much actual data.

### How we decide

- **Freshness.** Measure from commit until both readers verify an indexed
  lookup using one observer's clock. Include notification delay. Report cold
  starts and SQL completion separately. Count failed or skipped versions as
  misses. For an initial check, require 29 of 30 live large rewrites to meet
  the warm target and report the worst time. Start with a small pilot to price
  the run. Thirty fresh 3.60 GB outputs alone would upload 108 GB.
- **Network.** With 10 early arrivals per 1,000 one-group queries, [immediate
  fallback projects 38.50 GB versus 2.52 GB fully covered](benchmarks/results/census/PARTITIONS.md#reads-while-waiting).
  Aim to avoid 90% of the excess, about **6.12 GB total** of Parquet reads.
  Report wait times for those ten queries and charge index, writer and retry
  traffic separately. Any wrong or incomplete answer fails the experiment.
- **Fast paths.** Compare ZeroDuck and DuckDB with and without the index on
  the same snapshots. Keep the shared adapter as a control for native ZeroDuck.
  Include misses, localized, scattered and broad keys. Preserve zero extra
  index GETs on a warm repeat and the [existing local regression limits](#reader-capacity-and-read-latency).
  Report p50, p95, R2 requests and bytes in the dashboard. Separate modeled
  traffic, same-host replays and live multi-host results.

### Follow-up tests chosen during the original 30 trials

These explain two early findings, a late confirmation and duplicate metadata
GETs. Keep the original results and measure each change separately. Use the
existing 45 content-addressed outputs for subsequent commits. Repeat the
independent input and row checks for the producer study. Leave the first
fresh rewrite as the only fresh 3.60 GB upload in this series.

| Experiment | Comparison fixed before the R2 follow-up | What counts |
| --- | --- | --- |
| Ten searches at commit | Four pairs of live bursts. A = ordinary reads, B = sharing identical in-flight metadata within one reader. Run ABBA twice. Each burst starts fresh actors, warms the parent, then sends five statements to each reader before publication. | All 80 plans must cover the same verified group and return the full-scan answer. Report actual data bytes and operations per burst, including retries, plus the 990+10 projection. Cap a single plan at 8 MiB to prevent accidental simultaneous full scans. Any rejection is a failed search and must remain visible. |
| Remote backlog | Four workers, up to 16 simultaneous reads. Five arrivals per interval of 60, 30, 10 and 0 seconds. Hold the file set constant. | Count accepted, queued and rejected jobs. Include queue time in lag. Charge the full remote read cost per accepted job. Fold, publish and probe in memory for this workload. |
| Parallel publication | Twelve adjacent pairs, six ABBA blocks. A = original serial discovery. B = overlap digest-bound draft GET and catalog reads with verification. Use preclosed files. | Same post-commit clock and final checks in both arms. Compare paired median, tail, missed deadlines and traffic. Prefer parallel work only if the median improves without worse coverage or more logical reads. Never pool with the original 30. |
| Producer cost | Six additional pairs, alternating which runs first. Use one computed name for both tasks, keep independent content checks, full re-encoding and the control. | Median paired overhead <5%. Report each pair, host and name computation time, time the upload or staging pipeline waits and all publication latencies. Include the original five pairs even if the new test improves. |

For the producer follow-up, show how much the median depends on any one
pair by dropping each pair in turn. The original five pairs give a range
from −11.05% to +16.29%, which straddles the 5% goal. Time the disjoint
intervals on the thread that produces the files. They include the input,
encoding and checks, reference pass, any wait for uploads or capture,
preparing a draft and committing metadata. The background capture duration
and name CPU time can overlap those phases. Keep both separate. Report
what we measured on this host even if the result is inconclusive.

### Sustained throughput check

The rotated worker comparison measures a typical isolated build. The
2× throughput goal also needs a loaded comparison. After the planned
arrivals, run four uninterrupted blocks in the order 1, 4, 4, 1 workers,
three jobs per block, with the same limit of 16 dictionary reads in
flight. Divide all 8,634 groups per worker setting by total block time
including verification, in-memory publication and both probes. Report
both pairs, even when the speedup is below 2×. This short load test
does not establish long-term capacity. At 92.91 MB per job the added
test should read about 1.11 GB and use 18,348 requests before retries.

### Follow-up on network time

In the first two four-worker blocks, workers had assigned files for 98–99%
of the worker clock. That includes network wait. The serial part took only
8–9% of the total. Four separate queues currently allow four requests each.
When one worker is checking bytes, the other three cannot use its idle slots.

Test a common pool of 16 requests, also counting HEADs and footer reads.
For both layouts a worker still owns a whole file, the builder still checks
every dictionary, and the publisher still checks all tasks. Compare three
schedules on the original 45 files. A is one worker at 16 requests, B four
workers at four each, C four workers sharing 16. Run ABC, BCA, CAB, CBA,
ACB, BAC. Alternate the six orders once each, without pacing. Verify identical
outputs and logical requests, bound peak in-flight work, count retries, and
time the serial work separately. Report the median paired change B to C
and overall throughput for all modes. A 5–20% reduction in four-worker
time is plausible if empty request slots dominate. This is an estimate
before measurement. Keep this trial separate from the sustained comparison.
A faster run with extra downloads or incomplete checks fails the experiment.

Before starting the slot comparison, estimate the most that better
scheduling alone could save. Add up the time spent **inside** each
request, divide by 16 and replace the measured worker phase with that
value. Keep all other elapsed time. This is optimistic. It assumes
unchanged request durations, no dependencies between files, and that
all parsing work fits underneath the downloads. Compare actual time per
request as well. If shared slots save less than 5% by paired median or
win fewer than four rounds, retain the fixed layout. A promising result
still needs a separate back-to-back confirmation before changing defaults.

Apply this decision to private R2. Local file replay is a correctness
control and exposes CPU and scheduling differences. Its latencies do not
predict a remote win. If R2 meets the threshold, confirm on three-job
blocks in the order A, B, C, C, B, A. Keep the block clock running through
verification and both probes. Compare total time for six builds per mode,
require both C blocks to beat the adjacent B blocks, at least 5% combined
time saved and the same logical work before preferring C. Evaluate the
separate 2× throughput target against A. The confirmation costs about
1.67 GB and 27,522 operations before setup and retries.

If the uninterrupted comparison confirms the saving, make the common pool
the preferred multiworker schedule for the research builder. Preserve the
fixed schedule and run the same four arrival schedules again on the shared
pool. Expect about 1.77 GB for 18 accepted jobs and a calibration build
before retries. Report verified jobs, refusals, maximum lag and actual R2
operations. A new series is a capacity check in current conditions.
The earlier fixed-queue measurements
are a historical reference, so use the matched block experiment to assess
relative speed.

**Decision.** The shared schedule won all six rotations. In the subsequent
blocks it took 5.48% longer in one order and saved 18.19% in the reverse
order. Because it missed the consistency requirement, the default and
arrival comparison both remain fixed. [All blocks and an explanation of
the different results](benchmarks/results/census/PROTOCOL.md#did-the-shared-queue-win-under-continuous-load)
are available in the report.

### Two compactors starting from one parent

Keep both eight-row rewrites logically identical and reverse their physical
order. Both producers must stage a valid draft before either changes the
catalog. Force both conditional writes to use the same parent. Exactly one
commit can succeed. Suppress the two replies and resolve the outcome
through the catalog. Check that both drafts are well formed but only the
winner matches. Offer the losing draft to the publication path as its only
input. Check that the publisher rebuilds the winner's file, keeps
the old pin intact, and never publishes the loser's root. Compare three
queries while waiting, immediately after publication, on the old pin and
again on warm data. Use both engines with and without a shared index plus
the independent ZeroLang planner. Repeat on private R2 after local validation.

### Lost replies inside a conditional catalog update

The first compactor race hid replies after the store call. Inside that
call the client could retry an uncertain write, then mistake a conflict
on the retry for evidence that the first write lost. Test the earlier
boundary too. For this single pointer, a conditional update may be sent
once. A missing reply costs one extra read in the ordinary recovery case.
A confirmed write costs no extra operation.

- Verify 34 combinations of initial creation or update, successful reply,
  conflict, timeout, temporary error and invalid acknowledgement. Include
  missing, stale, unreadable and later catalog pointers.
- Hide the actual storage reply in three small append races. In one the
  pointer stays on the proposed version. In another a second writer commits
  **after** the first one. In the third a second writer commits **before**
  the first one. Both races end at another location but only one includes
  the first append. Confirm only an exact location match. Otherwise surface
  an unknown outcome. Never replay the append based on that indication.
- Check the five retained versions and catch up across all four changes.
  Compare SQL on two keys during lag, after publication, on a warm repeat
  and back on the first pin. Both scans, both shared paths and native
  ZeroDuck must agree with the inserted values. Start on the local
  binding and repeat on private R2.

### Additional check after observing metadata growth

The 28th repeated rewrite needed 137 producer metadata GETs compared
with 13 on the first. Both needed four metadata GETs on the publisher.
Keep the original workload unchanged. After the scheduled tests, isolate
the cause with [twelve pairs of small Iceberg commits](benchmarks/census/manifest_study.py)
on two fresh tables. Alternate the order. Use new object names each time,
keep one unmodified file and move the same 64 rows to a new file.

Compare the existing compactor with one that omits only previous data
manifests containing exclusively retired entries from *future* versions.
Keep the current change, unknown counts, any live entry and any delete
file manifest. Never change or delete an existing object. Expect roughly
two fewer producer requests per older retirement manifest once the shorter
list has been committed. Measure the real numbers and bytes, then reload
every version, compare the complete file sets and verify the incremental
difference from every old pin to the latest. Treat this as a separate
compactor experiment. The index reader must accept both layouts.

After the metadata clocks stop, rebuild an index for the first pin on
each table. Advance it across all 12 rewrites and construct another index
from scratch using a different partition count. Compare both full scans,
both shared paths and native ZeroDuck for a hit and a miss during lag, on
the published version, warm, on the old pin and after the fresh build.
Check the physical locations against the rotated rows. The correct sums
alone would not reveal an obsolete file containing the same values.

The initial producer comparison has an unmodified real table with over
100 versions. Separately check whether a **cold reader** can avoid obsolete
manifests on that table without another write. Alternate four pairs of full
inventory loads in ABBA order twice. Only skip previous data manifests
with known zero additions and zero existing entries. Verify every skipped
object independently, compare all surviving file identities and offsets
against full enumeration and PyIceberg, then check incremental retirement
handling. Expect roughly one fewer GET per such manifest on this cold path.
The exact-root fast path already avoids full enumeration. Keep per-query,
publisher and producer results separate. At the same latest pin, open one
native and one shared directory using only the catalog pointer, table metadata
and two root reads. Repeat the pinned one-group hit and miss 12 times. As
in the [original prepared comparison](benchmarks/results/census/prepared-large.json),
require zero extra index GETs, exactly 2,517,820 data bytes on each hit and
zero on a miss. A full scan on this input was measured separately. This
late comparison should use about 65.46 MB of Parquet across both physical
read paths including preparation.

No arrival replay establishes sustained write throughput on its own. A timing
miss is different from a wrong answer. A faster but unsafe result fails
the study. The service boundary ends at both verified indexed lookups.
SQL completion, client-visible exceptions and uploader work are separate.

## Partitioning the index directory

**Goal.** Open only the directory pieces a query needs while keeping the small
resident and flat paged readers available. The table is unpartitioned. Route
by indexed key into 32 stable logical buckets of immutable Parquet files.
A search never specifies the bucket. The upper level may overselect
candidates, but every result must agree with the independent full inventory.

- [x] Bind a small root to a committed snapshot. Put immutable child
  directories on R2, alongside the existing flat controls. Avoid a full
  manifest walk for reads. Charge for directory lookups, posting pages,
  file offsets and Parquet separately. Bound the total work per request.
- [x] Index new files only, retire old positions and reuse unchanged
  directories. Check dropped files, missing updates, cold recovery, stale
  roots, failed writes, independent readers and budget rejection.
- [x] Stress beyond the old 16 MB directory and 65,536-file boundary with
  synthetic keys. Label this separately from actual private R2 SQL.
- [x] Replay the five real snapshots and four replacements. Measure from
  the notification through discovery, publication and the first checked
  lookup. Track the extra transfer while a new snapshot is uncovered.
- [x] On R2 measure the original IDs for one, two, 60 and widespread
  matches plus an absent ID. Compare ZeroDuck and DuckDB with and
  without the index, sharing a fresh data fetch per engine pair. Include
  the original resident and flat paged paths. Retain cold and warm reads,
  timed repeats, p95, bytes and request estimates.
- [x] Repeat the frozen local read controls and investigate changes over the
  established floors. Leave partitioning off the small-table path unless
  the evidence supports a change. Update the live report.
- [x] Hold selectivity fixed for real keys. Use the largest match count with
  at least three localized and three maximally scattered features. Select
  the SQL pair by equal GET count and closest data size before timing.
- [x] Repeat mixed-key reads with 64 slots, 256 slots and a split compressed
  and decoded cache, all under the same 4 MiB cap. Check reader priority
  during a snapshot 4 to 5 replay and count all network operations.
- [x] Compare an immediate read during the largest gap with waiting for a
  checked rebuild and querying from cold. Distinguish replay checks from
  actual publication and include both engines in the comparison.

**Expectation.** With 32 equally sized buckets a localized search could
avoid about 97% of the child metadata before routing overhead. The top
level and extra request latency can erase that gain. A scattered search
could open every bucket. Use a large directory test and real query
controls to measure both effects.

**Results.** The [full report](benchmarks/results/census/PARTITIONS.md)
compares both engines on a private R2 Iceberg table and tests larger
synthetic indexes. One localized lookup used 85% fewer cold index bytes
than flat. The 60-group search used 13% more. Packing brought its cold
index requests down from 70 to 11. Equal four-group searches needed 8
and 16 index GETs for localized and unclustered matches. Their warm SQL
medians ranged from 686 to 699 ms. No extra index requests in 54 warm
trials with the packed, flat and resident readers.

**Validation.** All 768 remote SQL answers matched. The resident path
passed both eight-case checks, including 3,840 paired plans and 2,592
SQL answers in the repeated local comparison. The recorded remote runs
received 81.09 GB and submitted 156.98 MB. Estimated R2 Standard request
charges were $0.04359 before free quotas and billing rounding. See the
[operation ledger](benchmarks/results/census/PARTITIONS.md#recorded-network-cost)
for the two interrupted calibration attempts and the full breakdown.

**During a gap.** The 3.60 GB rewrite took 28.03 s from notification to a
usable packed lookup. Immediate exact fallback took 142–158 s. Waiting for
the independent rebuild, checking its outputs with HEAD and issuing a cold
SQL query took 15.7–21.9 s in the repeated trials. This leaves substantial
room to wait when a selective query would otherwise read gigabytes.
A broad query saved no data. Keep this decision explicit until a deadline
and a reliable estimate of the remaining update time are available.

**Decision.** Keep the resident reader for tables that fit. A packed
directory is useful when a query node cannot hold the complete file list.
The same 512 matching groups were affordable in eight partitions of the
1.95-million-file stress test and exceeded the file limit when scattered
over 512. The reader rejected the latter before loading any children.
Smaller file lists inside a partition could reduce that candidate set
from 1,953,125 to 32,768 descriptors in the best case with lists of 64.
An experiment should also check the request ceiling and whether these
extra lookups slow down localized searches.


## Reader capacity and read latency

**Goal.** Keep common lookups fast while the index grows beyond a single reader's memory. Keep the resident path available for small tables. Price each additional remote request and include the time until the SQL answer passes verification.

1. [x] Freeze the resident reader. The initial sample covers 384 lookups and range plans on two layouts plus 30 local SQL answers. Alternate old and new on the same inputs when testing changes. Report medians and tails, network counts, bytes and exact comparisons separately. Include absent IDs, cold pages, warm pages and uncovered files.
2. [x] Reject incompatible snapshots before publishing an unusable manifest. Apply query limits before opening projections or downloading ranges. Test 107/108 files, 128/129 files, 32/33 groups, size limits and invalidation under replacement.
3. [x] Decouple SQL input numbering from the original fixture. Partition signed keys into bounded pages of inverted group masks. Keep index data in immutable storage and load only relevant pages, with a budget for resident pages and an explicit limit on metadata.
4. [x] Preserve immutable blocks for unchanged files, admit changes through a bounded queue and publish by snapshot. Test missed commits, superseded work, failed uploads, small caches, concurrent readers and update bursts. Keep snapshots pinned.
5. [x] Compare both SQL engines with and without indexing. Check that the resident path adds zero new storage requests. Investigate paired median planning regressions above 5% and 50 µs, or end-to-end regressions above 5% and 1 ms. A noisy result needs a longer comparison. Avoid promoting a slower default.
6. [x] Revisit Option B after the read gates. Compare work placed in the compactor with actual post-commit savings. Preserve Option A when staged data cannot be reused.
7. [x] Compare actual R2 SQL with an idle link and a background indexer. Rotate all three conditions. Check a per-process reader-priority limit on the same searches. Report both the SQL latency and the extra writer delay.

**Outcome.** See [capacity, timing controls and failures](benchmarks/results/census/CAPACITY.md).
The repeatable SQL checks caught both a local regression and a virtual filesystem
that reported an old length after a directory rename. The accepted path uses a
fresh directory per request. Keep the old path in every comparison.
All 16 local median checks passed. In two [priority trials](benchmarks/results/census/CAPACITY.md#giving-sql-priority)
with 204 matched searches on private R2, short reads were 27.4% quicker
for ZeroDuck and 26.4% quicker for DuckDB than alongside the unrestricted
writer. They were about 2% slower than when alone. The writer paid about
3.5 seconds extra per 3.60 GB rewrite. Keep the limit opt-in and track
the slowest larger queries separately.

**Follow-up.** See [directory partitions](benchmarks/results/census/PARTITIONS.md)
for the one-partition and scattered R2 cases. The new directory is optional.
A live producer has since been tested in the [five goals](#next-goals).
Independent physical hosts and automatic reclamation of abandoned drafts
after old reader pins expire remain open.

## Earlier local and R2 study

**Completed 28 December 2026.** See [measurements and limits](benchmarks/results/census/README.md) and the [reproduction guide](benchmarks/census/README.md). The sections below record the planned comparisons and decision rules. Observed outcomes follow.

- [x] Verify a 1.78-billion-entry sparse matrix and a single append of 1.35 billion entries, 3.65 GB in Parquet.
- [x] Run all four SQL configurations and restore all 96 replacements and eight disjoint append versions. All 186 recorded SQL results matched including queries with incomplete coverage.
- [x] Stress smooth arrivals and whole jobs. The prepared-dictionary path met all twelve five-second windows for 1.2 GB replacements. Its 2.023 s median did not trigger the two-second branch.
- [x] Include actual local file reads, hashing and dictionary processing. The resident ZeroLang workers published 8/12 of the 3.65 GB jobs on time at ten seconds, triggering the twenty-second control. It passed 12/12.
- [x] Compare dictionary and full-column rebuilds on R2. Worker reuse gave 3.24× median speedup locally and 1.24× on remote file pairs. Publish the actual network and modeled visibility numbers separately.

## Iceberg compaction on private R2

**Option A · complete.** [Four physical compactions on private R2](benchmarks/results/census/ICEBERG.md) changed row-group boundaries on 1.78 billion CELLxGENE entries. Three disjoint 1.16–1.24 GB rewrites reached a warm reader in 12.57–15.70 s after commit. Recompacting their outputs into 3.60 GB took 32.43 s from commit to the first lookup. The indexer identified the changes in 0.52 s and downloaded 92.97 MB. All four commits preserved the row count. The writer learned the changed files from Iceberg alone. The reader kept verified unchanged segments, replaced outdated entries and checked every active group. Snapshot catch-up, partial coverage and conflicting schema IDs have separate checks.

**Option B · earlier handoff replay.** In a [paired replay](benchmarks/results/census/CAPACITY.md#compactor-handoff)
the compactor handed closed dictionaries to ZeroLang before releasing each
file. All 3,167 changed group memberships matched the independent build.
On the 3.60 GB rewrite this avoided 1,439 dictionary GETs and 89.96 MB.
The extra work in one pair was 4.71 s before commit. A real upload and
replayed commit took 0.96 s to the first lookup. The matched follow-up
used HEAD checks in place of duplicate uploads. It measured 0.51 s
versus 14.73 s after commit. The private table was unchanged. A separate
local commit tested draft rejection and rebuilding from the actual snapshot.
The later [live rewrite](benchmarks/results/census/PROTOCOL.md#2-stage-during-compaction)
tested the writer on R2. Automatic cleanup and multiple physical machines
remain open.

This is a storage and query experiment. [MovieLens](INDEX-PLAN.md) used small files of about 70 KB. The next input is the [CZ CELLxGENE Census](https://chanzuckerberg.github.io/cellxgene-census/) mouse motor cortex matrix, pinned to 2025-11-08. Source study by [Yao et al., Nature 2021](https://doi.org/10.1038/s41586-021-03500-8), [CZ CELLxGENE Discover collection](https://cellxgene.cziscience.com/collections/ae1420fe-6630-46ed-8b3d-cc6056a66467), [dataset](https://cellxgene-census-public-us-west-2.s3.us-west-2.amazonaws.com/cell-census/2025-11-08/h5ads/35081d47-99bf-4507-9541-735428df9a9f.h5ad). Use only the positive entries of the count matrix. Retain integer cell and feature offsets and counts in source order. No sample labels, sequences or clinical attributes are needed. Record the source and derived hashes locally. Keep bulk files outside Git.

## Fixed comparisons

1. **Size the job using stored bytes.** Check shape, nonzero count, sum, per-feature totals, row-group coverage and Parquet round trips. Preserve the original row order. Target 524,288 entries per group, 32 groups per Snappy Parquet file. Use the same data for every engine. Compare one file, about 256 MB, about 1 GB, and the final three quarters of the table as single arrivals. Round to whole files, recording actual bytes. The largest job must add at least 2 GB of real, disjoint compressed data in one atomic change.
2. **Separate creation and visibility.** For the same immutable files, time extracting memberships from decoded columns using ZeroLang, installing verified vectors, uploading complete segments, and recovery from a versioned index. Compare immediate local coverage with waiting for publication. Keep data commit time, index lag and query time separate. Missing or stale coverage always requires reading the affected groups. Include an interrupted publication and a query whose only result is new.
3. **Stress volume and rate independently.** Replay 100, 500, 1,000 and 2,000 row-group updates/s, plus an unpaced batch. Keep source timestamps independent of completion. Use repeated independent versions for longer stress, count the unique source volume separately, and never double count rows. Record offered and achieved rates in groups, nonzeros and compressed bytes/s. Report queue growth, p50/p95 and tail drain. Total elapsed time includes the work after arrivals stop. The unit here is a complete row group, not a MovieLens file. A rate is supported only if the queue stays bounded across successive windows.
4. **Four-way correctness and read cost.** Compare DuckDB and ZeroDuck at equal CPU budgets, each with and without the same external index. Charge for lookup, SQL, planning and execution. Use count and sum, with deterministic low, intermediate and broad coverage and a new-only hit when available. Validate independently against the original matrix. Compare appends against the identical final snapshot, including partial coverage. Preserve DuckDB native pruning in local controls. Keep bare SQL results separate from remote measurements using a common adapter.
5. **Bound remote traffic.** Upload a single private copy of the numeric Parquet data and the index. Reuse immutable objects across all conditions. Test actual cold range reads for both engines. Separate metadata and restoration from data GETs. Count attempts, body bytes, request time, staging, SQL and wall time. Limit redundant multi-gigabyte scans. Model other query mixes from the checked compressed offsets, label estimates explicitly and avoid latency extrapolation.
6. **Interpretation.** Show where throughput first breaks down. Check for high key coverage, write amplification, large unsupported vectors, command length, memory pressure, transfer limits and stale version errors. Treat this single matrix as a systems workload. A sorted or denser matrix need not exhibit the same selectivity as a sparse variant table. A single burst does not establish a sustained service rate.

The headline speed comparison remains the existing analytical suite. Changes here are confined to optional index utilities, benchmark harnesses, measurements and reporting. See [the design at larger scale](INDEX-SCALE.md).

## Remote budget and verification

Use the preselected 10th-percentile feature for the cold comparison. It appears in 60 groups across 46 files. Test no index, full coverage, the 3.65 GB change uncovered and the final 1.04 GB uncovered. Test both engines on the new-only feature with a current index. That separates late coverage from data selectivity and keeps measured downloads around 20 GB. Merge consecutive ranges only when the gap is at most 8 KiB and the result is at most 8 MiB. Pin file identities and verify every range. Keep setup reads and failed attempts visible.

Use one index object per physical data file plus one ordered manifest. Compare the same exact vectors with and without ordinary Zstandard level 1 transport compression. Preserve the ZeroLang index bytes through full recovery. This comparison follows a 2 MB sample of the reference vectors that compressed to 256 KB. Report time, request count and bytes separately.

## Follow-up tests

The first two publication runs used 108 requests each. Compression cut the payload by 87% and elapsed time by 36%. Next, test grouping the same compressed per-file segments in batches of up to 16 files, keeping the initial 26 files separate from the 81 arrivals. This should take eight data requests and two root writes. If per-request overhead accounts for the residual time, expect roughly 2–4× faster publication. Measure recovery and withhold the new root to test interrupted publication.

The host was swapping during part of the first rate sweep. Repeat the 1 GB and 3.65 GB runs and test the range between 100 and 500 arrivals/s with longer traces. Record all repeats and report variability. Separate the rate of the producer, the index writer, and R2 publication.

Also measure both paths from an atomic 81-file change through publication. Compare a producer with decoded keys already on local storage against a background worker which must re-read each of 2,584 compressed key chunks from R2. The latter requires 2,518,663,245 extra payload bytes plus setup. Use four requests in flight and the same file order. Compare each emitted vector with the independent reference, publish small immutable batches with the same compression and recover them. Exclude original Parquet creation and the data upload in both cases. Account for setup, local availability, time under the last committed root, and the work remaining after the last local install. These runs add about 2.52 GB of data reads and 41 MB of index writes in total. This uses a simulated commit boundary and real operations on both sides of it.

**Repeated whole-job stress.** The smooth queue tests do not reproduce an entire job landing at once. Submit eight independent versions of the 1.04 GB job every 2 and 5 seconds, matched to 380 and 152 groups/s smooth, plus a 10-second interval. Submit four versions of the 3.65 GB job every 10 and 30 seconds from local disk. No per-group pacing inside a job. Charge every version and keep arrivals independent of completion. For each window record how soon the last group was locally covered and whether the rest of the job still needed a fallback read at the next arrival. Logical volume counts every generation, unique data is unchanged. This is a queue stress test and does not mutate a live table.

**Dictionary check, added after inspecting the column offsets.** The 2,584 dictionary page spans total 153,418,439 bytes. This is 94% less traffic than fetching all key chunks. Expect about 1.5–3× faster rebuilding if the same request count still dominates. Only use dictionaries when the pinned footer reports exclusively dictionary-coded data pages. Require safe fallback for mixed pages, incomplete statistics, other physical types and codecs. Keep page bodies compressed and use the existing ZeroLang reader and membership builder. Check every resulting vector against independent source keys and the full-column rebuild. Record request count, wall time, compressed payload and publication lag separately. No substitution for executing the original SQL.

**Separate append test with real publication.** To check the replay assumptions, divide all 107 files into four disjoint jobs of 26, 27, 27 and 27 files. Each adds 1.14–1.25 GB of different data. Start jobs five seconds apart, then repeat the same schedule at fifteen-second intervals. Start each schedule with no coverage and keep original arrival deadlines. Use a four-worker producer reading decoded keys on guest disk. Verify eligibility during the run. Batch the updated file vectors into two R2 objects for each job and acknowledge only after its new manifest has arrived. Serialize commits to bound the upload queue. Check every persisted prefix independently. This adds approximately 54 MB of immutable test versions, with the original Parquet objects reused. A short four-job train cannot establish a long-term SLA.

**Network variability check.** The two large remote rebuilds ran at different times. Take the midpoint file in each of eight equal-width slices of the 81 new files. Alternate the order of full keys and dictionary reads, then reverse both the file order and the within-file order. Measure through verified installation. No repeat publication is needed. This adds about 0.53 GB of R2 data reads.

**Longer rolling updates with reads.** Four append jobs made the five-second deadline, but one of eight in-memory bursts did not. Check how this holds up over 48 replacements at one job every five seconds. Keep the first 26 files fixed and rotate three disjoint 27-file regions from the same matrix. Change the requested version for only that region. Deliberately rebuild every generation. Schedule four blocks of 12 jobs in no-reads, reads, reads, no-reads order. During the read blocks submit one local SQL request against each job halfway through installing its files. Cycle the four arms so every arm sees all three slices twice. Keep the producer and reader on the same four CPUs. Count all input and publication backlogs, verify each snapshot and restore every root. This is reused public data, about 330 MB of additional private index versions and about 600 MB of verification reads. If a quarter of deadlines are missed or a publication takes more than two intervals, check the loaded path again at a ten-second interval before suggesting a capacity target.

**Try the encoder's own dictionary as input.** In the first 12 rolling changes, the guest builder took a median 4.25 s of 5.78 s of service per job. The producer may already have a complete dictionary before page compression. Simulate this contract with original unsorted dictionary values from the pinned Parquet files. Verify eligibility and measure preparation separately. Feed the same ZeroLang ingestion image and repeat publication of one 3.65 GB change. If keys account for most of the guest cost, reducing the frame volume by about 35× could improve total time by roughly 2–4×. Repeat the 12 loaded jobs at five seconds with this input. If their median is under two seconds, test two-second arrivals too. Use a paired local check to guard against host load. This is an encoder integration experiment, not a claim that every writer exports complete dictionaries.

**Time the handoff from actual files.** The 2.28 s prepared-input result leaves a practical question. How soon can the job publish if the writer only offers its closed local Parquet files? Start the clock before the first file read, include hashing every byte of the change, check each footer and feed eligible dictionary bodies to ZeroLang. Keep the full-column fallback and the independent oracle. Exclude the original data upload, just as in the earlier comparisons. The remote dictionary trial spent 13.83 seconds returning keys from the guest. Budget roughly 12–20 s for a local version with the same process per group. If the repeated reader launch dominates, test the same raw Snappy blocks through long-lived ZeroLang builders. Allow about 3–7 s for local verification, processing and publication in that case. Run repeated full-size 3.65 GB changes with queries at a ten-second interval if the long-lived path is faster. Halve the interval if all the jobs meet that deadline. Treat these as repeated logical replacements, keep the private Parquet objects fixed and restore every published root.

The long-lived path took 10.39 seconds in the isolated run. Schedule 12 jobs in each full-size block. If any of the ten-second windows miss, follow with a 20-second control. Issue one local SQL read per job at the 40th installed file. Rotate the four arms, charge query queuing and validate against the full committed table. Measure end-of-window backlog, the remaining drain and how much data a uniformly timed selective lookup would have to read using the latest due snapshot. Any new generation invalidates previous coverage of the replaced files. The faster and slower branches are mutually exclusive. Up to 495.3 MB of index writes and 646 MB of recovery bodies are expected across both blocks.

**Check how much of the worker gain survives a network read.** The isolated local file runs differed by about 2× on a host with variable load. Repeat the same 16 matched file pairs used for the remote key experiment, first from local Parquet and then from R2 dictionary ranges. Alternate both worker methods and verify the same lists. Time one complete file at a time with no new uploads. Expect roughly 1.5–3× locally and much less remotely (perhaps 1.1–1.4×), because request count and bytes stay fixed. The remote repeat should use 1,024 payload GETs and about 61 MB. Treat this as a check on the mechanism rather than a bulk throughput measurement.
