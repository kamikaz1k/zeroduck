# Stress testing a petabyte-scale index with a small sample

[Local results](benchmarks/results/tpch/README.md) · [Reproduce](benchmarks/tpch/README.md) · [Scale model](#what-the-system-has-to-move) · [SQL backlog](#m3-sql-coverage) · [Protocol checks](INDEX-VALIDATION.md)

**Scope agreed on 29 December 2026.** Use the smallest physical dataset
that exercises each risk. Keep the petabyte as a sizing scenario. No
physical petabyte, full-size R2 allocation or distributed cluster is planned.
Measure correct answers, peak resources and transfer volume first. Speed
is useful when it survives changes in layout and query selectivity.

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
- [ ] **Publish a large live inventory.** Remove the 4,096-file cap in
  the Iceberg compatibility writer without transferring it to the query
  node. Carry exact coverage through compaction and failure for INT64
  tables. The R2 model creates the complete logical index separately and
  reuses tiny physical templates. It measures file-count scaling only.
- [ ] **Extend other operators separately.** For DISTINCT deduplicate
  across batches. For joins preserve multiplicities. For grouped SUM,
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
- [ ] **S14 next · Check each managed AWS runtime.** Run the same ARM64 task on Lambda
  and in one EKS pod. Compare the binary digest, partial result and final
  answer against local evidence and the independent DuckDB reference.
  Time startup separately from the indexed query and count both directions
  of traffic. Validate direct R2 access, the signed byte interval, IAM,
  cancellation and retry without the Mac relay. Keep index publication
  separate and refuse incomplete or oversized results without a bucket write.
- [ ] **S17 · Calibrate the hosted pool.** Account for actual billing,
  throttled requests, shared network capacity, fencing across hosts
  and safe release after a caller or volume disappears. Compare fixed widths on
  unseen mixes before changing defaults.
- [ ] **S12 · Repeat across independent hosts.** Include network headers, peak
  aggregate memory, real cold starts, retained bytes, orphan cleanup and
  end-to-end recovery after a host loss or an Iceberg rewrite.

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
4. **S15 and S16 · Cloud trials.** Repeat the local smoke tests with managed
   services. Compare Lambda bursts with a warm EKS
   pool. For EKS, change worker count from one to four and back while work
   is outstanding. For Lambda, test capped concurrency, bounded replies
   and an explicit error if a result cannot be returned. Measure optional
   object storage separately. Keep index publication outside the read path.
5. **S17 and S18 · Scheduling and operators.** The Linux coordinator and
   emulated Lambda workers used 29% less mean worker time with auto than
   with four slots, but median latency rose from 49 to 80 ms. Keep auto
   opt-in until independent deployment measurements exist. Introduce partitioned
   exchanges for distinct counts, joins and sorting with shared budgets.

Keep cloud trials small and report real bytes separately from modeled
file counts. A reader benchmark in a single VM cannot qualify multi-host
recovery, autoscaling or any cloud cost claim.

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
