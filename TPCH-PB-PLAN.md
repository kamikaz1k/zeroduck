# Stress testing a petabyte-scale index with a small sample

[Local results](benchmarks/results/tpch/README.md) · [Reproduce](benchmarks/tpch/README.md) · [Scale model](#what-the-system-has-to-move) · [SQL backlog](#m3-sql-coverage) · [Protocol checks](INDEX-VALIDATION.md)

**Scope agreed on 29 December 2026.** Use the smallest physical dataset
that exercises each risk. Keep the petabyte as a sizing scenario. No
physical petabyte, full-size R2 allocation or distributed cluster is planned.
Measure correct answers, peak resources and transfer volume first. Speed
is useful when it survives changes in layout and query selectivity.

## Two goals

1. **Keep each machine’s working set bounded as data grows.** A reader
   can already stream a prepared index and spill grouped counts. The
   [12.5 million entry test](#remote-follow-up) exercised planning. The
   [streaming Iceberg writer](benchmarks/results/platforms/iceberg.md)
   grew from 4,095 to 409,700 physical files in separate initializations
   with bounded host memory and growing local disk. The dedicated worker
   pool can share aggregation across two or four of its readers. A single
   coordinator still checks and combines the final output. Its
   [staged reader](benchmarks/results/platforms/rounds.md) holds at most
   256 tasks by default, discards their records after merging and charges
   later rounds to the same budgets. Broader work needs spillable
   summaries, larger output streams and independent-host measurements.
2. **Execute the range of analytical reads supported by DuckDB.** All
   [18 selected local queries](engine/sql/CAPABILITIES.md) pass. ZeroDuck
   has verified zero of the 22 complete TPC-H queries. The distributed
   path supports [integer distinct counts, ordered keys, matching keys
   and ranked join counts](engine/sql/exchange/README.md). Wider
   keys, arbitrary row payloads, expressions and operator composition
   remain open.
   TPC-H is an intermediate test of coverage.

## Remote follow-up

The [connected streaming study](benchmarks/remote_stream/README.md)
tracks the remote handoff and correctness checks. Its
[supported-size model](benchmarks/results/remote_stream/README.md#a-logical-petabyte-with-80-mb-files)
uses three real 80.71 MB files to represent 1.009 PB. Each of
12.5 million logical positions has an index entry on R2. Selective
queries run through SQL. The separate broad traversal stops after
range planning. The 175 million ranges matched the audit in 28 min 16 s
with a 32.8 MiB driver peak and zero Parquet reads. The test uses a
synthetic INT32 schema with three key
values. Its index size does not estimate an INT64 TPC-H index.

## Where we stand

| Component | Evidence on the small sample | What this leaves open |
|---|---|---|
| Reference | Eight SF1 Parquet tables, 323 MB. DuckDB 2.0.1 matched all 22 reference answers. | ZeroDuck has no verified complete TPC-H query yet. |
| Key extraction | Two ZeroLang paths checked against every key in real and modified samples. Replayed 1.15 GB of decoded keys per burst. | Durable publication, backpressure, sustained new data. |
| Lookup depth | Four directory depths, 14,356 probes and addresses past 59 TB. A separate ID reader exercised a domain of 133,027,248 groups. | Unmaterialized paths, live catalog fanout and cold storage latency. |
| SQL | Two runs, 1,920 timed answers. A 1,024-file window returned part 15 from 38 files. | Discovering the window without first listing a whole lake. |
| [Streaming and spill](benchmarks/results/stream/README.md) | Exact counts from 65,537 distinct files and all 1.5 million SF1 order groups. One million repeated paths tested separately. | Bounded parallel SQL execution and spill for other operators. |
| [Remote handoff](benchmarks/results/remote_stream/README.md) | One actual 3.60 GB Iceberg snapshot, a 1,953,125-file R2 model and a 4,097-object physical fixture. Each streams into SQL. The last fixture returns over a million groups. | Large-scale Iceberg publication and TPC-H's INT64 schema. The R2 adapter binds a signed INT32 feature. |
| Changes | 57 local versions with 56 replacements. Current and lagging reads agreed with the oracle under the tested coverage rules. | Iceberg deletes, concurrent commits, crashes and long-lived readers for these formats. |
| Storage | Lance held both external maps with the original Parquet in place. It used 23% and 66% fewer bytes in the two layouts. | Comparable remote reads and cost per committed change. |

The [earlier CELLxGENE work](CENSUS-PLAN.md#next-goals) exercised real R2
reads, Iceberg rewrites and separate large-directory simulations. It used
a different INT32 adapter. Keep those results separate from this local
INT64 trial.

## What the system has to move

The [assumptions and arithmetic](benchmarks/tpch/README.md#how-to-read-the-larger-estimates)
turn a hypothetical 10¹⁵ bytes of compressed Parquet into roughly 16.35
trillion LINEITEM rows. That suggests 133 million groups and around eight
billion compressed posting pages. At 512 directory entries per page, a
lookup needs four directory levels. The **59 TB** figure is a synthetic
estimate for one compact index. The two real file layouts give very
different bytes per membership. Do not extrapolate either as a constant.

| Isolated risk | Physically exercised | Interpretation |
|---|---|---|
| High addresses | Selected paths in a 76.74 MB sparse directory, logical tag 59,513,068,624,704 and a real sparse seek beyond 4 GiB | Verifies width, branching and read counts on the selected paths. |
| Long lists | A 99.77 MB test pack with 68,608 lists. Largest lookup returns 131,072 IDs or 1 MiB. | Exercises bounded reads and rejection of overlong lists. |
| Full small SQL index | A complete 65.82 MB index on 1,024 files. Four directory levels forced with reduced fanout. | Emulation traced 148,144 index bytes for part 15, including the ID map. |
| Broad scans | All 49 original groups have Q6 matches although 1.9% of rows qualify. | No whole-group saving. The estimated 131 TB of four-column data at scale needs a scan strategy. |
| Updates | A 0.1% hypothetical refresh adds roughly 16 billion lines. The small replay stresses extraction only. | The actual rewrite volume depends on layout, retention, deletes and compaction policy. |

A complete synthetic directory path requested 139,584 bytes. Storing
its first two levels would take 2,002,752 bytes in that model and could
reduce the directory-plus-leaf portion to 73,920 bytes. The measured SQL
example includes additional map and list reads. Every remote estimate must
add catalog requests, retries, footer and data ranges, deletes and execution.
Application reads can be coalesced, cached or split. A local time multiplied
by the number of files is a poor estimate of remote latency.

## Delivery order

### M0. Freeze the test

- [x] Compare all 22 DuckDB queries against stored answers. Verify the eight
  foreign-key relationships, including composite part/supplier membership.
  Keep the real reference separate from modified IDs and artificial files.
- [x] Keep [the generator anomaly](BUGS.md#observation--large-scale-tpc-h-generator-keys)
  reproducible. Require domain and referential-integrity checks on every
  future generated shard. The [TPC-H scale factors](https://www.tpc.org/TPC_Documents_Current_Versions/pdf/TPC-H_v3.0.1.pdf#page=80)
  end at 100,000. Larger modeled scenarios are TPC-H-derived.
- [ ] Add a second parameter stream before using query timing to make a
  general performance claim. Keep all unsuccessful cases in the report.

### M1. Extract and validate keys

- [x] Check writer capture and Parquet backfill against full independent
  decoding. Include negative keys, NULLs, mixed plain and dictionary pages,
  equal low 32 bits, signed extremes, invalid frames and cardinality limits.
- [x] Verify every real mask and every global-ID list. Refuse unsupported
  physical encodings. Keep unsupported data visible to a compatible scan,
  or report an error. Never treat missing coverage as proof of absence.
- [ ] Exercise a real incremental writer under a memory limit. Freeze a
  complete reference manifest first. Feed repeated small appends and
  gigabyte-sized changes from a bounded local ring of files. Measure
  unique bytes, rereads, temporary space, publish latency and pending work.
  Decoded-key throughput is only one stage of that path.

### M2. Connect the bounded reader

- [x] Test directory growth, sorted IDs, signed search, missing keys, skew,
  offsets, damaged pages, a sparse seek and forced short reads. Prove local
  arithmetic contracts and keep a solver control that must fail.
- [x] Connect the ID lists to the SQL binder in an opt-in ZeroLang build.
  Verify original predicates, correct results, actual exclusion of a file,
  and fallback when a map is missing, damaged, stale or over the bound.
- [ ] Replace the pre-supplied path list with a paged locator. Resolve a
  key to immutable file and group identities, then fetch only relevant
  paths and ranges. Hold the selected set constant while increasing the
  logical catalog by 10× and 100×. Require peak resident data to depend
  on the window and request budget. Record all bytes needed before the
  first Parquet read. Avoid reading every manifest or invoking one lookup
  per partition. When a plan is too broad, stream it in bounded windows
  or decline it explicitly.

### Streaming and spilling

**29 December · Local acceptance passed.** The [original limits](benchmarks/results/tpch/EXECUTION.md)
remain in the argument-based reader. A [separate SQL path](engine/sql/stream/README.md)
can cross both of them in one query. It accepts a counted, immutable
local list. The caller supplies the snapshot. [Results and raw timings](benchmarks/results/stream/README.md)
include all errors and the DuckDB controls.

- [x] **Stream a pinned input.** Bind SQL once. Read arbitrary-length lists
  in 64 KiB blocks with one path slot. Verify the declared count, last
  newline and EOF. Count each explicit occurrence, preserve NULLs and
  empty sums, retry short transfers and reject a failed scan. Crossed
  65,535 files and processed a million logical entries without constructing
  a million-argument command.
- [x] **Spill one integer GROUP BY with COUNT(*).** Sort compact partial
  counts in bounded batches instead of recursively partitioning by hash.
  Eight-way merges bound cursor memory even if a hot key occurs in every
  batch. Check both scratch lengths together. Finish all keys before
  ranking with NULLs and ties. A small query needs zero scratch writes.
  Compare all groups with DuckDB, including 200,000 part IDs and 1.5
  million orders. Rerun in reverse file order under a smaller key cap.
  Nearby order IDs used 46 MiB of peak scratch for the top ten. Repeated
  part IDs used 69 MiB. Budget for how often keys recur across batches.
- [x] **Validate failure behavior.** Cover the old 131,072-key boundary,
  repeated paths, 16 available descriptors, short transfers, failed
  syncs, cancellation including KILL and a fresh retry. Verify local
  arithmetic contracts and the static layout. The receiver commits an
  answer only on a successful exit. There is no whole-reader proof.
- [x] **Connect a pinned index to the range reader.** In the INT32 R2
  experiment, resolve bounded file windows by sorted ordinal, merge
  mandatory groups and recheck SQL on every candidate. Acknowledge
  each file before releasing it. Verify cumulative transfers, checksums,
  termination, spill and full output. A failure discards the result.
  A retry starts over. [Read protocol and checks](benchmarks/remote_stream/README.md).
- [x] **Publish a large local inventory.** S01 and S02 supersede the
  4,096-file compatibility capture for the supported INT32 tables. Read
  the committed Iceberg manifests in bounded blocks, update changed
  row-group locations and publish immutable pins. Validate old and new
  answers through the same reader.
- [ ] **Widen and deploy the writer.** Carry exact coverage through
  compaction and failure for INT64 tables, row deletes and changing
  schemas. The R2 file-count model uses tiny physical templates. Live
  publication of a comparable inventory remains untested.
- [ ] **Extend other operators separately.** Preserve multiplicities
  across batches and carry joined payloads. For grouped SUM,
  MIN and MAX preserve widths and NULL state. Before parallelizing, bound
  combined worker memory, scratch and open files under cancellation.
  Keep the in-memory controls and compare full answers and peak resources
  with DuckDB at multiple budgets.

### M3. SQL coverage

The selective query is outside the TPC-H suite. In the local experiment,
ZeroDuck and DuckDB each ran with and without the same external index.
Keep original SQL, full result checking and ordinary Parquet pruning in
every baseline. Compare candidate coverage, misses and full scans separately.

The wider SQL goal is a separate backlog. Work through the
[reference inventory](benchmarks/results/tpch/sf1-reference.json) with
general operators. No query-number dispatch or precomputed answers.

| Batch | Queries | Capabilities to add and test |
| --- | --- | --- |
| A | 6, 1 | Dates, intervals, exact decimal expressions, grouped multi-measure sums, averages and ordering |
| B | 3, 10, 12, 14, 19 | Named joins and aliases, arbitrary predicates, CASE, LIKE, grouped revenue, ratios, ordered top-k |
| C | 5, 7, 8, 9 | Multiway and composite joins, repeated dimensions, derived relations, year extraction, expressions across tables |
| D | 4, 13, 16, 22 | Semi, anti and left joins, NULL-aware NOT IN, EXISTS, grouped distinct, substring and scalar subqueries |
| E | 11, 15, 18 | HAVING, scalar thresholds, CTE reuse, grouped IN, joins back to aggregates and exact top-k |
| F | 2, 17, 20, 21 | Correlated MIN, AVG and SUM, decorrelation, inequality filters, nested existence and anti-joins with duplicate preservation |

Validate against full results, alternate parameters and input orders. Force
spill with small memory limits. Include ties, NULLs, empty results, overflow,
interrupted execution and disk exhaustion. Q6 is the first broad-scan
control. Q17 and Q19 could exercise filters derived from a join. Check
the data distribution before budgeting any skip benefit.

### M4. Check changing snapshots

- [x] Keep old, current and lagging queries correct during 56 replacements
  with a fixed file count. An old index can have matching rows and still
  miss a new one. Include this negative control permanently.
- [x] Compare Lance as a side table and as a full copy. An external file
  can become live before its first entry exists in Lance. Verify this
  separately from a row already in Lance awaiting B-tree maintenance.
- [ ] **Next, derive coverage from Iceberg for both backends.** Start with
  the existing [Iceberg study](benchmarks/census/STUDY.md#read-a-pinned-version-with-sql).
  Replay a small sequence of appends, removals, compactions, skipped events
  and interrupted publishers. Use a pinned table identity, snapshot, field
  IDs and immutable data/delete-file identities. A notification prompts
  reconciliation. The [Iceberg metadata](https://iceberg.apache.org/spec/)
  determines the actual visible set. For multi-table queries pin a verified
  set of versions. Per-table atomic commits alone do not bind that set.
- [ ] For a snapshot, take the covered matching groups still live, union
  every live group with uncertain coverage, then apply deletes and the SQL
  predicate. If eligibility cannot be resolved, use a correct scan or
  reject the query. Treat file positions after compaction as new locations.
  Keep retired files available to earlier readers. Delay deletion until
  the [retirement protocol](verification/retirement/README.md) is verified.
- [ ] Run the [distributed validation phases](INDEX-VALIDATION.md) with
  independent answers, trace replay, multiple writers and crash recovery.
  Keep the system usable during lag. Measure the oldest uncovered change,
  time to recovery, duplicate work, bytes retained and queries affected.

### S12. Scatter/gather queries across readers

- [x] **S13 on one machine.** Split one pinned query across bounded workers. Start with COUNT, SUM
  and grouped counts. Preserve the identity of each file occurrence, including
  mandatory scan groups. Bound queued work and completed results at both ends.
- [x] **S13 within one coordinator lifetime.** Commit each logical batch once. Handle duplicate attempts, reordered
  replies, late failures, skew and a concurrent snapshot replacement. Reject
  missing work or mixed pins. Merge complete counts before global ranking.
  Exact distinct counts need global deduplication before this path can use them.
- [x] Compare one, two and four local readers with a separately enumerated DuckDB
  reference over the same small data. [Results and scope](benchmarks/results/scatter/README.md).
- [x] **Earlier R2 checkpoint experiment.** Measure assignments, range reads,
  both trips for each partial result, checkpoint requests and final SQL
  time. Compare isolated local VMs with the existing direct reader.
  [Timings and limits](benchmarks/results/elastic/README.md).
- [x] **S14 and S12 read-only queries.** Return partials directly to the
  coordinator. Separate Parquet and index bytes, reply bytes and optional
  local recovery writes. Check both engines with a GET-only adapter.
- [x] **S12 process restart.** Opt in to an attached disk. Keep a single
  owner, validate retained results, rerun unconfirmed work and stop without
  a CSV on an invalid checkpoint. Never fall back to remote writes.
- [x] **S12 takeover on one host.** Conditional progress records fence an
  old writer. Replace a coordinator with results in flight and again just
  before publication. Reuse confirmed batches on the original snapshot.
  Check a changed pointer, damaged state and repeated attempts.
- [x] **S14 · Remove the Mac relay in the local lab.** The [standalone
  runtime package](benchmarks/platforms/README.md) receives signed,
  versioned range GETs and returns bounded partials without shared mounts.
  The [local measurements](benchmarks/results/platforms/README.md) cover
  2,702 timed reads on emulated storage and separate fault controls.
- [x] **S12 · Change worker runtimes after a coordinator crash.** In each
  direction the replacement reused four committed batches, launched two
  and reread 1,440 Parquet bytes. Retain the same attached disk and pin.
- [x] **S15 · Local bursts.** Compare first calls and warm medians at
  1, 4 and 16 Lambda emulator slots. Time local provisioning separately.
- [x] **S16 · Local Kubernetes.** Grow from one to four pods, delete
  a reader after computation and return to one pod. Switch a synthetic
  pointer and check both snapshots. In a second EKS Distro cluster,
  stop one of two worker nodes and check bounded retry on the survivor.
- [x] **S17 · Scheduling in one coordinator.** Compare fixed and
  automatic caps on seven held-out queries and four policies on two
  overlapping mixes. Include queue age, tail latency, aggregate worker
  time, shared read limits and missed deadlines. Check the
  [timeout model](verification/scatter/README.md#shared-capacity).
- [x] **S17 · One retained volume.** The optional
  [pool ledger](benchmarks/platforms/README.md#keep-a-read-budget-across-process-restarts)
  preserves GET, byte and worker call charges across process replacement.
  Verify reply loss, held slots and a second restart. Compare warm
  reads and four overlapping queries with both engines. Keep normal
  execution in memory. The [model](verification/scatter/README.md#retained-read-budgets)
  assumes one owner and an intact disk.

### Compute priorities

**Goal.** Keep indexed reads correct and bounded as Kubernetes adds or
retires workers. A query should still read one snapshot, respect a shared
budget and finish without uploading objects. ZeroDuck exposes the work
waiting and safely uses ready workers. Kubernetes chooses the replica count.

The [staged queries](benchmarks/results/platforms/rounds.md) and
[local spill experiment](benchmarks/results/platforms/spill.md) finished
the planned S18 tests with fixed pools. S18 remains partial for wider
SQL and production sizing. The [worker protocol](benchmarks/platforms/MEMBERSHIP.md)
now accepts changes during a query. Its scope is one dedicated pool with
four stable endpoints, one or two pinned merger processes for scale-down,
and an operator responsible for waiting for permission to stop each reader.
Use the [local HTTPS mirror](benchmarks/platforms/README.md#lightweight-local-comparisons-on-a-mac)
and a local controller first. Keep real Lambda and EKS deployment deferred.

### Local acceptance tests after removing the task ceiling

The [matched study](benchmarks/results/platforms/capacity.md) covers
one dedicated pool with four addresses on one host. Keep S20, S17 and
S12 partial for independent machines and production workloads. The
original local targets follow so the results can be judged against them.

1. **S20 · Add and retire workers without losing work.** Report queue age,
   runnable work, ready slots and storage saturation. Give every process
   a fresh identity and reject replies from previous occupants. Let a
   ready pod take new work. Stop assignments during drain, retaining
   each accepted task and reducer's disk until the result is consumed.
   Start with stable reducer owners for in-flight queries. Simulate
   one worker → four → one on a burst, including slow startup, a late
   reply and retirement during a merge. Require complete answers,
   zero extra storage GETs due to graceful drain and zero object writes.
   Compare fixed one and four with the changing pool for both engines.
   Count startup, idle and drain time. Aim for burst p95 within 10% of
   four fixed workers. At ten quiet and ten busy minutes, the ideal
   worker cost falls from 80 to 50 worker-minutes (37.5%) before transition
   overhead. Allowing a minute each for startup and drain adds six
   worker-minutes, leaving 30% savings. The coordinator is constant and
   counted separately. [Vary both assumptions in the model](http://127.0.0.1:8798/movielens/plan#S20).
2. **S17 · Give useful work to ready slots.** Size tasks by request count
   and bytes. Share one bandwidth allowance as the pool changes.
   [Four to eight tiny files per task](benchmarks/results/platforms/rounds.md)
   saved 30% of measured Linux traffic. On CELLxGENE, two to eight saved
   under 1%. Test unseen layouts against fixed sizes. Aim for 20% less
   small-file traffic and large-read p95 within 5% of the fixed baseline.
   Report time in queue separately from useful work and storage waits.
3. **S12 · Bound recovery after abrupt loss.** Killing a worker after
   it accumulated counts forced replay from 4,365 to 8,730 GETs in a
   fault test. The real failure rate is unknown. With an optional
   surviving local disk, aim to redo at most 256 of 1,025 tasks, about
   75% less repeated work on this failure. Compare healthy-query local
   disk writes and latency with recovery disabled. Fence stale replies
   and count every retry against the same query budget. If neither the
   state nor a retry allowance remains, fail the query explicitly.

### What the local tests established

* **S20 met its local targets.** Sixteen physical startup trials
  exercised withdrawals during active reads and merges, including
  arrivals in a later round. All 120 warm comparisons used the same
  265 GETs. ZeroDuck's changing p95 was 9.0% above four ready readers,
  DuckDB's was 3.1% higher. Neither saved deployed worker time in the
  warm pool. [TLC checked 266 states](verification/scatter/README.md#reader-retirement)
  and found all eight deliberately broken retirement rules.
* **S17 met the traffic target.** The automatic rule saved 29.9% of
  Linux traffic on short files for ZeroDuck and 29.4% for DuckDB,
  without changing GET counts. Both passed the larger 80-file latency
  check. On CELLxGENE, automatic p95 cost 4.1% versus the best fixed
  batch size for ZeroDuck and 6.3% for DuckDB. Record the DuckDB miss.
  Leave the four-file default alone.
* **S12 covers one fault.** Six injected reader losses cost 256 extra
  GETs and 62,976 extra bytes each. Healthy checks used 4,365 GETs
  with or without retry enabled. Keep optional replacement of a single
  confirmed non-owner at a quiet boundary. Budget for its rereads.
  The surviving owners keep their ordinary temporary runs. Retain the
  unmerged task descriptions in memory without writing a recovery
  journal. Defer broader recovery until long queries or observed loss
  rates justify it.

### Next compute priorities

The first two items need independent hosts. While one host is available,
use the [indexed SQL plan](benchmarks/analytics/PLAN.md) for A01, A03,
A05 and A06. The fixed pool uses the same compute limits for both engines.
Its [SQL measurements](benchmarks/results/analytics/README.md) do not
establish multi-host scaling or validate any complete TPC-H query.

1. **S20 · Deployment lifecycle.** Test repeated bursts and quiet
   periods across two independent Linux hosts, including old control
   messages after an address is reused. Require the original pins,
   complete answers, zero extra GETs on a clean drain and no uploads.
   Count real deployment time from process creation to exit. The
   illustrative 30% worker saving above becomes 24% including a
   constant coordinator at the same per-slot price.
2. **S14 · Independent links.** Compare the same total CPU, memory,
   swap, disk and concurrency with one or two network paths. At
   64 MiB/s the 84 MB projection costs about 1.25 s just to transfer.
   Two equally utilized independent links could halve that component,
   while a shared bottleneck could leave it unchanged. Keep direct
   R2 testing separate and read-only.
3. **S17 · Overlapping queries.** Before raising the four-address
   ceiling, see if a spare slot can safely serve a second job. In the
   three-task CELLxGENE case one of four readers never took a task.
   That leaves up to 25% of reader slots available if the jobs have
   compatible CPU, memory and storage demand. Separate session
   lifetimes and merger state, enforce one shared capacity limit and
   repeat the latency and network comparisons with both engines.

**Before recommending a deployment.** Repeat S18 on dedicated ARM64 Linux
at 256 and 384 MiB per slot. The higher setting costs 640 MiB across
five slots. Earlier attempts hit the memory limit. Require 100 consecutive
correct completions without a kill, with and without cgroup sampling,
including skew and a tight disk. Reading worker replies directly could
save a 219 MB local copy for the full ordered result. Use independent
hosts for contention and failure checks, then [S14 direct R2 reads](benchmarks/platforms/README.md#reproduce-the-direct-worker-tests)
with a scoped read-only key to measure real transfer times. Those results
are still open. See the [roadmap](benchmarks/movielens/README.md#review-gaps-and-next-steps).

### Earlier compute work and deployment checks

Use local containers, emulators and small indexed R2 reads. Keep the
query path read-only. Run both engines with the same CPU, RAM, swap,
spill, concurrency and transfer limits at each worker count. Validate
answers against independent source data. Keep full scans offline or
use archived results unless a specific anomaly needs a live control.

1. **S14 · Connect local workers directly to R2.** The coordinator reads
   the index and signs the selected byte ranges. Each worker fetches its
   own ranges and sends results directly back. Compare one, two and four
   workers on a pinned CELLxGENE miss, rare hit and top ten. Confirm the
   requested ranges and result hashes. Separate startup, reads, worker
   replies and merge time. Record GETs, bytes per hop, latency, throughput
   and worker time. Use local replay for longer sweeps and label small R2
   samples separately. Find the point where the network stops scaling.
   The [direct HTTPS study](benchmarks/results/platforms/compute.md)
   matched 540 local answers on the physical capture. The next live
   check uses a read-only R2 signing key to compare 54 indexed requests
   with the archived oracle. Keep the earlier relay numbers separate.
2. **S12, V01 and V02 · Check recovery during a rewrite.** Inject lost,
   delayed and duplicate replies. Interrupt spill and restart the
   coordinator on its optional retained volume while a new Iceberg
   snapshot commits. Verify row identity, charges and snapshot retention
   under replay. A successful result must contain each contribution
   exactly once. Keep remote deletion disabled. Independent machine loss
   remains a separate test under V03.
   [Local rewrites](benchmarks/platforms/rewrite_trials.py) passed at
   one, two and four slots for both engines. The new Linux supervisor
   supports up to three automatic child replacements with an intact disk.
   Another 34 interruptions covered eight stages through staging the
   verified CSV, including repeated kills. All 20 recoverable jobs
   delivered once and six failed safely. The accounting checks compare
   actual and reserved traffic separately. Loss of the host, disk rollback
   and failure of the client during delivery remain outside this guarantee.
3. **S17 · Share a fixed pool.** Compare automatic scheduling with fixed
   widths on unseen mixes of short and long queries. Count time in the
   queue, p95 latency, deadline misses, completed queries per second and
   worker-seconds per correct answer. Keep timed-out work charged until
   it is known to have stopped. Test budget ownership across restarts.
   [The controlled workloads](benchmarks/platforms/mix_design.py) use
   the S14 calibration and fifteen additional lookups. Four slots gave
   the highest throughput in the seven-query burst. Earlier deadlines
   can now move ahead of waiting work with at most two passes per
   request. Keep arrival order as the default. The [queue study](benchmarks/results/platforms/compute.md#queue-ordering)
   shows the delay and throughput trade-offs. Before changing defaults,
   repeat with sustained traffic and independent hardware.
   [Exact completion checks](verification/scatter/README.md#confirming-completion-after-a-lost-reply)
   can recover occupied capacity. They never refund a spent attempt.
4. **S20 · Help Kubernetes adjust capacity.** Report queue age, ready
   slots and bandwidth saturation. Let Kubernetes start or stop pods.
   Replay quiet periods, bursts and sustained load. Demonstrate an
   externally managed 1 → 4 → 1 cycle,
   including a slow startup and a scale-down mid-query. Compare against
   fixed pools of one and four, including idle and startup time. Prefer
   fewer worker-seconds at comparable p95 or more correct queries per
   second at the same budget. Report any losses. Local worker time
   cannot establish a cloud bill.

   For example, a fixed pool of four uses 80 worker-minutes in 20 minutes.
   Ten minutes at one worker and ten at four use 50, a theoretical 37.5%
   reduction before startup and draining. Record the actual time from
   starting each worker until it exits, including any overlap during
   replacement. Count the coordinator separately. Inspect short and large
   query latency separately. Use the same maximum resource budget and
   workload for DuckDB. Exercise cold starts, a saturated link, late
   replies and a busy worker asked to drain. A draining worker takes no
   new work. Its accepted tasks still count exactly once.
5. **S19 · Distributed merge, checked on one host.** One, two and four
   mergers shared the same total resource limits. Keep the direct path
   for small answers. See [S19 below](#s19-distributed-merging-for-grouped-counts).
6. **S18 · Distributed SQL, partial.** One signed integer key now works
   across the dedicated pool. [The measured cases](benchmarks/results/platforms/relations.md)
   include skew, NULLs, ties, retries and spill. [Staged queries](benchmarks/results/platforms/rounds.md)
   can rank matching keys and recover from reported loss of cached state.
   Carrying extra fields through a join, streaming large reducer states
   and recovery after losing a host are separate work.

**Storage work.** S01 streamed the Iceberg inventory past 4,096 files.
S02 reused unchanged index pages for a one-file addition and a partial
rewrite. Replacing every file required reading the replacement data.
S03, S04 and S06 cover deletes, 64-bit remote keys and larger files.

**Deferred.** S15 and S16 retain the real Lambda and EKS trials. When
revisited, check worker identity, IAM, signed range access, cancellation,
throttling, cold starts and billing on the hosted services. A local
controller test cannot establish independent host recovery or cloud costs.

#### When to use a second machine

First separate CPU from link contention on one host. Hold the four
worker slots, coordinator, engine settings, pin and requested bytes
fixed. Move two workers to a second **modeled** 32 MiB/s connection.
Use ten alternating pairs per engine. A median wall-time reduction
of at least 20% with wins in eight or more pairs for both engines is
enough to justify measuring real independent links. This is an
experiment selection rule. It is not a deployment requirement.

[All ten pairs per engine](benchmarks/results/platforms/compute.md#is-a-second-machine-worth-testing)
favored the split, with 29.3% less wall time for ZeroDuck and 28.6%
for DuckDB. A dedicated host is also useful for controlling unrelated
work during latency measurements. The local tests meet the threshold
to plan the physical comparison. They establish no cloud speedup.
Adding a hypothetical 300 ms of non-overlapping work per two-link
query still clears the threshold for both engines. An added 500 ms
would put both below it. Measure the whole critical path.

For the next physical comparison, use two comparable Linux ARM64 hosts,
with two workers on each and the same single coordinator. Check actual
read throughput from both simultaneously. A common NAT or upstream quota
could erase the gain. Compare the same four slots packed onto one host
and split across two, and hold **total** CPU, RAM, swap and spill budgets
constant. Separate worker-to-store reads from worker-to-driver replies.
Measure added round trips, p95, billed network traffic and restart with
the retained disk available and unavailable. Keep both input and index
read-only. A separate machine is useful for real failure isolation
regardless of the speed result. Managed Lambda and EKS stay deferred.

#### Evidence behind the priorities

The earlier scattered R2 tests varied match locations for a single reader.
Keep the following experiments separate from those results.

1. **S13 · Local workers passed.** All 185 generated comparisons and
   [86 completed timings](benchmarks/results/scatter/README.md) matched
   DuckDB. One direct single-thread trial stopped for host disk space.
   The initial 87 timings are tracked separately. A [small delivery model](verification/scatter/README.md)
   checked retries, a moving head and complete publication. The logical PB
   fixture reused three Parquet files. The separate 4,097-file test returned
   16.8 MB of state from 5.96 MB of compressed input ranges. This cost matters
   for cloud placement even when the input is small.
2. **S14 · Portable worker, in progress.** The [same package](benchmarks/scatter/README.md)
   passed 26 isolated invocations on Linux ARM64. It cancels between
   reads, during native output waits and before result publication. Separate
   VMs on one Mac now read real R2 ranges through a host relay. A lost reply,
   a killed guest and a withheld range each triggered a retry. Compression
   helped high cardinality. The single reader and four workers with direct
   replies each used 48 GETs and zero PUTs on the indexed top ten. Only
   the earlier remote checkpoint experiment needed 57 extra requests.
   Charge startup, network, scratch and cleanup to each deployment test.
3. **S12 · Independent hosts.** The [recovery model](verification/scatter/README.md#recovery-model)
   explores two leaders and four tasks. Private R2 tests reused four of six
   batches after SIGKILL. A caller still has to resume. The next gate is
   automatic recovery after machine loss plus pin retention and safe
   retirement with V01. No real catalog commit ran during this drill.
4. **S15 and S16 · Local runtime checks.** The local Lambda emulators
   exercised 1, 4 and 16 slots. The local EKS Distro tests changed
   replica counts and stopped a worker node during a query. The test
   harness chose the changes in advance. S20 will expose demand to
   Kubernetes and let workers finish accepted tasks during scale-down.
5. **S17 and S18 · Scheduling and operators.** The Linux coordinator and
   emulated Lambda workers used 29% less mean worker time with auto than
   with four slots, but median latency rose from 49 to 80 ms. Keep auto
   opt-in until independent deployment measurements exist. S18 uses the
   dedicated workers and shared budgets for a subset of indexed SQL.
6. **S19 · Distributed merging.** Grouped counts established the
   crossover independently of the additional SQL features.

Keep real bytes separate from modeled file counts.

### S19. Distributed merging for grouped counts

**Question.** When do several mergers finish a large indexed query faster
than one, including the cost of returning the answer? The [local comparison](benchmarks/results/platforms/README.md#how-the-million-group-query-ran)
used a single merger for both engines. S20 tests draining when Kubernetes
changes the ready pool. S19 tests moving merge work off the coordinator.

**Example.** For a million uniformly distributed keys, four reducers
would own about 250,000 keys each. Route all partial counts for a given
key to the same owner, including contributions from different workers.
After combining complete totals, each owner can send its top ten to the
coordinator. With the same deterministic order everywhere, a key ranked
eleventh by its owner already has ten keys ahead of it globally. At most
40 candidates reach the final ranking. The reader-to-reducer transfers
still happen. A query returning every group must still deliver one
million rows. Skew can also concentrate most of the work on one owner.

- [x] **Establish the single-process baseline.** The [matched experiments](benchmarks/results/platforms/README.md#s19-equal-resource-limits)
  varied the group limit, container memory, CPU allocation and worker
  compression. Linux and Mac runs used the original input and output hashes.
  Linux comparisons require matching hard limits. The Mac serves as a
  diagnostic because its host process has no matching container cap.
- [ ] **If the handoff delay recurs**, separate time waiting on the input
  pipe from integrity checks, sorting, spill and output on that same run.
  The byte-only replay did not reproduce the delay.
- [x] **Route by key.** Compare one, two and four mergers for a fixed set
  of readers. Every reader can send to every merger. All counts for a key,
  including NULL, must have one owner. Bound buffers and scratch, throttle
  senders when a receiver is full and allow no object-store writes.
  Each owner emits totals ordered by count and key. Stream the sorted
  outputs together for the final order. Test full output and global top-N.
- [x] **Check exact coverage.** Bind each contribution to the pinned query,
  task and destination. Accept one complete contribution per pair of task
  and destination, including empty partitions. Retry across a failed
  merger without mixing attempts. Reject incomplete output. Test duplicate
  and late replies, skew, ties across owners, shared keys and forced spill.
  Compare the complete ordered answer with DuckDB on the original files.
- [x] **Find the local crossover.** Repeat small indexed lookups, heavily
  overlapping groups and nearly unique groups at equal total CPU,
  memory and spill budgets. Report p50 and p95, peak memory, spill, retries and
  bytes on each hop including final delivery. Recheck on separate hosts
  before making scale claims. Keep one merger for short queries and
  workloads where distributing the merge adds cost without saving time.

[S19 results](benchmarks/results/platforms/reducers.md) cover the fixed pool
on one Mac. Four mergers helped both million-group queries and slowed the
selective CELLxGENE lookup. The experimental exchange has bounded buffers
and refuses excess work. It still requires a dedicated pool and does not
support resuming after the loss of the host storing a needed partition.

### S01 and S02. Publish changes independently of reads

The [single-writer study](benchmarks/results/platforms/iceberg.md) used
real Iceberg v2 snapshots. A local checkpoint holds reverse postings.
Immutable pins enable old and new versions to coexist. File 409,701
required reading 674 bytes of Parquet and writing 12 index pages. Two
short streams committed 192 files with 38 missed notifications. Both
drained. A full 3.60 GB replacement took 42.65 seconds after commit.
Catalog metadata still has to fit in memory. Failover and pruning
objects after all readers release their pins remain separate tasks.

### S18. Reuse the exchange for signed integer keys

- [x] Bind indexed predicates on one or two pins. Partition each key
  consistently across both sides, including negative keys and NULLs.
  Compare every result to a separate DuckDB query on the originals.
- [x] Count matches by multiplying the two multiplicities. A single key
  represented 134,217,728 pairs without constructing those rows. Deduplicate
  before counting, and merge ordered keys before enforcing the final limit.
  Track object reads, traffic between workers, replies and output separately.
- [x] Run beyond 1,024 tasks using bounded batches. Check both sides and
  retain complete counts before joining, deduplicating or ranking. The
  dedicated workers accept either signed key column and return repeated
  keys, unique keys, counts of unique matches and ranked pair counts.
- [x] Model lost intermediate state, duplicate acknowledgements, pin changes
  and replay under the original budgets. Check the implementation using
  [staged reads](benchmarks/results/platforms/rounds.md) and the
  [TLA+ model](verification/scatter/README.md#staged-merges).
- [ ] Stream high-cardinality state and results larger than current byte
  limits. Carry non-key columns through joins and support other key types.
  Test replacing an unavailable host separately from losing cached state.
  Each pin names one snapshot. Two pins alone give no transaction across
  two tables. See [the SQL and limits](engine/sql/exchange/README.md).

### M5. Choose the storage backend

**First decision point, estimated 1–2 engineer-weeks for a small replay**
using the existing adapter and a bounded local table. Run the same snapshot
sequence against a Lance side table and the raw pages. Keep a full scan as
the oracle and both engines as controls. Include the cost of maintaining
the external bridge for each. Measure lookup tail latency, reader memory,
requests, bytes read and written per change and time from commit to verified
coverage. Test both clustered and scattered keys, plus ordinary misses.
Measure warm and cold behavior separately. Use a small scratch bucket only
if a later remote experiment calls for one.

Our current estimate of the opportunity is **72% fewer candidate files**
during the deliberately difficult one-file lag replay compared with scanning
all files. There is no evidence yet for an advantage over Lance on this
metric. For immutable maps Lance already saved **23–66% of space** here.
Keep the custom store only if it demonstrates a repeatable benefit in
traffic, update lag, simplicity of operation or the ZeroLang-only runtime.
For the latter, Lance remains a separate reference until a native read
path exists. No extension to DuckDB is required.

**Exit criteria.** A component passes only when the oracle and fault tests
pass, physical input size and simulated dimensions are recorded separately,
and work per query and change stays bounded across the size sweep. Keep
measured and projected costs separate. A physical petabyte deployment and
a full distributed TPC-H result are outside this experiment.
