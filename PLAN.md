# Replacing DuckDB for filtered Parquet reads

**Current priorities** · [Interactive roadmap](benchmarks/movielens/README.md#review-gaps-and-next-steps) · [Task data and decisions](ROADMAP.json) · [Working area and evidence](workspace/README.md)

Use the roadmap for open work and this log for experiment history. A checked
experiment covers its stated input and reader. For example, completing the
lookup study below left all 22 full TPC-H queries open. When priorities or
evidence change, update the same task IDs and record the reason in the
roadmap decision log. Keep file-count models separate from physical reads.

2 January 2027 UTC · **A16, A18 and A15.** [Incremental spill and wider
plans](benchmarks/results/partitioned/README.md). Partitioned integer
distinct counts now append only excess blocks to a private local file.
After the scan, workers claim partitions independently. The serial sorted
replay remains available for oversized partitions or output. A 68M-key
ordered run fell from 10,478 to 676 ms on four ARM64 CPUs, with 8.73 MiB
of local output versus 520.75 MiB. DuckDB took 1,143 ms and Iceblood
451 ms. Excess duplicates can raise writes. No object storage involved.
The original 36-query sum rose 5.9%. None of the six flagged queries
repeated a 5% slowdown in 16 additional rounds.

The direct and counted readers budget list and plan space from the
statement ceiling. Indexed SQL separates active fields, names and SQL,
packs long labels and trades merge fan-in for wide rows. The matched
[capacity matrix](benchmarks/analytics/CAPACITY.md) now passes 613 of
624 on indexed ZeroDuck, 608 on DuckDB and 579 on Iceblood. Six
ZeroDuck cases hit byte or depth limits and five need new semantics.
Next, move long SQL beyond the single argument and handle skewed
partitions independently. Preserve the checks for exhaustion and exact
results under permutation. [Instruction proofs](verification/README.md)
cover local operations. Concurrency and complete queries remain open.

2 January 2027 UTC · **Local SQL entry point.** Standardize on
[`bin/zeroduck`](engine/sql/native/README.md) for Linux ARM64 and both
primary benchmark runners. The 85,976-byte executable adds 920 bytes of
argument handling and help. The SQL engine is byte-identical to the
external control. The adapter retains the prompt, samples, container
transport, other modes and historical reader selection. No new shell
timings. Preserve historical comparisons with their original image hashes.
All 36 archive statements and 30 joins agreed across direct invocation,
adapter and prompt. The first archive attempt exposed a path spelling
difference. The taxi test now binds the same absolute file paths in SQL
and argv. Prefer `FROM t` when the argument list defines the input.

2 January 2027 UTC · **A07, A14 and A16 · High-cardinality spill.**
The [85,056-byte SQL core](engine/sql/external/README.md) keeps
the in-memory path and can replay a capacity failure into private local
runs. Exact signed and byte-key distinct counts, grouped distinct, text
and composite frequencies merge complete values before ranking. Selected
groups with only NULL measures survive at zero. `--spill-rows` can bypass
the initial attempt. The two scratch extents share one quota. No remote
writes or R2 reads. The indexed pool and positional readers are separate.

The [native comparison](benchmarks/results/external/README.md) found a
failure mode even at 4,097 colliding keys and recovered an overflowing
union of separately fitting workers. The new reader passes 54 of 61
queries compared to the previous 49, DuckDB 61 and Iceblood 61. Seven
unsupported cases remain. [Six added instruction proofs](benchmarks/results/external/proof.json)
and [20 model checks](benchmarks/results/external/model.json) cover local
invariants. The whole-image decoder still stops at byte 976.

On four CPUs the original 36 summed medians moved from 6.196 to 6.202 s,
against 18.720 s for DuckDB and 8.580 s for Iceblood. Five noisy cases got
32 more rounds. The largest remaining increase was 2.85% elapsed. The
initial rerun and [all individual timings](benchmarks/results/external/timings.md)
remain visible. New startup trials cover native executables only.

The current limitation is serial work on spill. A single physical check
with 68,000,123 distinct signed keys and 250,003 repeats finished in
10.23 s, using about 521 MiB of filesystem output. DuckDB took 1.54 s and
Iceblood 0.61 s under the same machine budget. Forcing runs used 0.95 CPU
on average. Next, test bounded partitioned reduction with one shared
memory and scratch budget and retain the external path for large or
skewed partitions. An [ideal excess-only payload model](benchmarks/results/external/README.md#how-much-data-could-stay-resident)
leaves 8.71 MiB out of 520.71 MiB for the 68M check at a 512 MiB resident
log budget. That grows to 250.94 MiB at 100M balanced values. Keep these
estimates separate from observed filesystem output. A18 remains next
for extended IN lists and plan limits.
The general SELECT DISTINCT and worker-pool grouped DISTINCT remain open.

2 January 2027 UTC · **A08, A09 and A16 · Make the general path executable.**
The [79,216-byte direct reader](engine/sql/adaptive/README.md) spills
one-key integer counts, retries large dimension builds in disjoint
windows and spills complete join groups. Zero scratch and zero additional
scans are separate caller policies. The ordinary in-memory path still
avoids temporary files. Both radix pointer arrays now include a possible
NULL at exactly 131,072 non-NULL groups. The old overlap could crash
the reader. The [bounds and merge proofs](benchmarks/results/adaptive/proof.json)
and [window model](benchmarks/results/adaptive/model.json) cover local
obligations only. Whole-reader verification remains blocked at byte 976.

All 335 cases matched independent expected answers on the default and
forced-general paths, DuckDB and Iceblood. In the [four-CPU comparison](benchmarks/results/adaptive/README.md)
the sum of the 36 original query medians moved from 5.61 to 5.41 s.
DuckDB took 16.19 s and Iceblood 7.77 s. The 131,073-key join completed
in 14.92 ms against 37.24 and 9.04 ms. A separate test with 131,073
non-NULL output groups plus NULL cost 93.86 ms against 42.47 and 5.91 ms.
Keep the original and [repeat measurements](benchmarks/results/adaptive/timings.md)
separate. Timings in this VM vary substantially by run.
The only case flagged on both elapsed and CPU time in both cycles was
`join-miss-groups`. A separate 96-round run with duplicate copies of
each build measured +0.18% elapsed and +0.04% CPU. Keep the original
and follow-up observations together.

At this checkpoint, open work included grouped DISTINCT, text and compound-key state,
independent sort orders and reducing repeated fact scans with a
partitioned join. These paths require their own correctness and capacity
checks. A larger hash table alone would just move the failure.

2 January 2027 UTC · **A04 and V04 · Separate lookup from aggregation.**
The [new local SQL reader](benchmarks/results/sparse/README.md) reuses
the selected dimension table for widely spaced keys. Workers can reduce
directly to one scalar or the returned groups. Unequal weights and
grouped duplicates keep exact per-key reduction. Mixing the upper bits
also reduces clustering for regular strides. The default is now
`sparse` (74,672 bytes). Select `text` to rerun the previous reader.

Across 14 wide-key controls the sum of query medians fell from 943.54
to 118.21 ms. DuckDB took 579.44 ms and Iceblood 193.40 ms under the same
four-CPU, 5 GiB budget. The 18 original joins moved from 1,070.63 to
1,063.03 ms versus 3,265.74 and 1,505.85 ms respectively. The
[transformation suite](tests/sql/join_transforms.py) adds 180 equivalent
SQL cases and four boundary checks. The 131,072-key cap, generalization
to unseen workloads and the whole-reader proof remain open.

2 January 2027 UTC · **A04 and V04 · Native cloud baseline and workload review.**
The [public comparison](https://kamikaz1k.github.io/zeroduck/benchmarks.html)
separates the Apple guest from [GitHub ARM64](benchmarks/results/hosted/README.md).
The 36 primary SQL statements took 4.804 s for native ZeroDuck, 10.924 s
for DuckDB and 4.886 s for Iceblood by summed medians in fresh processes.
On the fourth request they took 4.916 s, 9.301 s and 3.364 s respectively.
Preserve all four requests. The fourth measures identical query reuse.
The default shell carries a separate per-file cost.

The [adversarial review](benchmarks/single_node/GENERALIZATION.md)
identified a bias toward contiguous joins and ClickBench scans.
[Independent controls](benchmarks/results/holdout/README.md) exposed a
sharp join slowdown when keys exceed the direct lookup range and again
when regular spacing causes hash collisions. The [Iceblood review](benchmarks/single_node/ICEBLOOD.md)
also identified an encoding-sensitive DISTINCT gap. V04 stays open.
No reader change or production traffic was part of this study.

1 January 2027 · **A04 and V04 · Single-node baseline.**
The [matched history](benchmarks/results/single_node/README.md) tracks
Linux executable sizes, cold startup, first answers, one and eight CPUs,
open sessions and the shell command. Add a point with the
[reproduction procedure](benchmarks/single_node/README.md).
The 18 primary queries in open sessions took 2.77 s for ZeroDuck, 3.98 s
for Iceblood and 6.69 s for DuckDB by summed medians. ZeroDuck led 14
and Iceblood four. ZeroDuck led all 18 open-session joins. The profiles
are for the direct reader on physical local inputs. V04 remains open
for representative independent workloads.

The public shell command resolves each input path with separate programs.
On a 100-file grouped count the measured gap to native was 117.5 ms, an
upper bound on savings from simplifying the launcher. Iceblood took
15.0 ms and DuckDB 103.6 ms on that control. Keep the launcher control
in every new recording and check relative paths, symlinks and diagnostics
before changing path handling.

1 January 2027 · **V06, A06 and the capacity audit.**
The [register](benchmarks/analytics/CAPACITY.md) links 75 boundaries to
readers, fallbacks, evidence and remaining work. On 624 local checks
indexed ZeroDuck returned 603 matching answers, DuckDB 608 and Iceblood
579. Excluding 96 nesting cases gives 511, 528 and 528 out of 528.
No completed answer differed. The original 58 rose from 36 to 58 for
ZeroDuck. Added bounded worker replies, additional merge passes, result
staging, long keys, pre-probe join replay and verified Parquet rewriting
and segmentation. Earlier read paths retain independent limits.

With three more keys than slots, one 559 KiB input needed 1.5 GiB of
worker scratch on local disk. At 256 slots the worker spilled nothing.
No object-store requests were made. Follow A18, A15 and S06 for the 16
capacity refusals. Five other refusals need new SQL semantics. The
[dashboard](benchmarks/movielens/README.md#review-gaps-and-next-steps)
keeps guard tests and unmeasured limits separate from matched queries.

1 January 2027 · **A03, short string membership.**
The first release with local IDs increased the weighted cost of comparing
an SF1 shipping mode against two literals from 57 to 65 instructions.
Length rejection and exact comparisons at both ends for 4–8 bytes cut it
to 27. The [two four-way runs](benchmarks/results/analytics/strings.md#checking-text-membership)
checked 384 more timed answers. Q12 improved in 13 of 16 paired rounds
and the alternate filter in 14. In the confirmation, Q12 took 475 ms
vs 490 for the first dictionary build and 194 in DuckDB. The unfiltered
join showed no consistent change. Keep the 112-byte addition and the
tests for NULL, embedded zeros, and all 16 literal positions. A06 still
needs a way to stream results larger than the worker reply limit.

1 January 2027 · **A03 and A06, Zstandard and repeated strings.**
[Indexed SQL](engine/sql/analytics/README.md#compression-and-text-keys)
can publish and read V1 Zstandard pages. A worker can map repeated labels
to local numbers, then recover their names before spilling or replying.
The merger compares the names and can make an independent dictionary.
The tests include swapped file dictionaries, mixed PLAIN pages, forced
spills, 32,771 groups and a private tag rejected at the wire boundary.
The four MiB limit per worker result remains. Streaming those results
is the next A06 boundary.

In [seven single-CPU studies](benchmarks/results/analytics/strings.md),
3,204 timed answers matched. The 74,204-byte `text` reader keeps the
earlier `shared` build available. On two million matched ClickBench
rows, Zstandard URL search took 347 ms vs 408 ms before and 384 ms in
DuckDB. On three million original rows, Q15 took 40.4 vs 49.4 and
85.5 ms in the 24-round comparison. Q6 was 0.5 ms slower. The apparent
Q38 slowdown did not persist. Keep paired launch orders in short VM
experiments. All 18 primary queries on the original layouts also passed
the independent CLI and prompt checks.

The separate indexed command still trails DuckDB on the synthetic
grouping cases and SF1 Q1, Q6 and Q12. With 1,024 repeated labels, worker
time dropped from 59.4 to 40.5 ms, while reply size stayed at 393,216
bytes across four files. Ordinary PLAIN labels initially got slower
when interned indiscriminately. Keep them inline when the first long
label lacks a reusable dictionary. All timing inputs were local. These
measurements cannot establish remote speedups or a full ClickBench score.

31 December · **A09, A12 and the first two-table TPC-H statement.**
The [local reader](engine/sql/analytics/README.md#local-inner-join)
joined two separate pins on an integer equality and reproduced the
original Q12 answer. This brings complete local SF1 coverage to **3 of
22**. Only Q1 and Q6 have also passed on the analytical worker pool.
The 90 small comparisons include mixed integer widths, repeated and NULL
keys, reversed inputs, byte budgets, bypassed pruning and forced group
spill. Empty inputs send no partial. The merger returns the scalar
count of zero. Verify that last step, including after a join.

The [single-CPU comparison](benchmarks/results/analytics/local.md)
uses the same 512 MiB and read-only local files for each engine. Q12
requires 36.33 MiB of saved order rows plus 4 MiB of lookup heads.
The 36 MiB row allowance failed without a partial answer. 37 MiB worked.
Every shipping filter touched all the groups in this layout. Nine
smaller fixture comparisons did save Parquet bytes with the index.

All 50 timed answers matched. Local Q12 took 543 ms vs DuckDB's 289 ms.
The unfiltered join was close at 483 vs 482 ms. A [work estimate](benchmarks/results/analytics/local.md#why-filtering-before-the-join-is-promising)
from the real key distribution suggests the planner could avoid 99.48%
of Q12 order lookups by checking shipment predicates before joining.
Actual elapsed savings are unknown. The unfiltered control should
continue to perform all lookups. Test both with the same caps.

Keep the [excluded timing attempts](benchmarks/results/analytics/local.md#excluded-attempts)
out of the medians. The small join fixture initially expected only one
mandatory group. Three more contained only NULLs and also required
fallback. The answers matched. Fix the expectation and retain the
coverage check. The first proof run under host pressure timed out on
the decimal product scale. The same unmodified condition passed with a
quiet host. An empty join test initially read the worker partial as a
final count. It now runs the actual merger.

Next for A06, send bounded batches when a task has more than 4 MiB
of partial results. A09 still needs partitioning for large lookups.
Keep A03's smaller-range experiment separate and measure how many
additional requests it costs. Live R2 and independent hosts remain open.

31 December · **A02 and the first two complete TPC-H statements.**
The [analytical pool](benchmarks/results/analytics/lineitem.md) matched
DuckDB on the original Q1 and Q6 over 6,001,215 rows, plus three variants.
All 40 timed answers passed and both engines issued zero object writes.
The medians add to 4.54 s vs 5.42 s. A single leap day reached all
96 groups. Check request cost and layout before adding a finer index.
The first sparse CLI control accidentally left out external Bloom filters.
Restoring 49,344 bytes fixed a one-file reproduction. Use the same files
without those optional filters for both arms. Keep that guard in setup.

We picked a bounded two-input inner join for Q12 as the next
[SQL experiment](benchmarks/analytics/PLAN.md). Test duplicates and NULLs independently.
Keep the partial reply cap, larger-than-memory joins, two-host behavior
and live storage validation visible until each has separate evidence.

31 December · **A01, A03, A05 and A06 on the indexed worker pool.**
No second independent host was configured for S20. Keep that deployment
test open. The [single-table plan](benchmarks/analytics/PLAN.md) now
binds a pinned schema, projects expressions and merges several measures
per group. Workers union index hits and always include groups with
uncertain coverage. The merger applies HAVING and ranking after all
partials arrive. The older SQL readers keep their own interfaces.

The [paired study](benchmarks/results/analytics/README.md) ran on
524,288 synthetic sales rows and 14,998,952 physical CELLxGENE rows.
The final round had 80 timed answers, two separate profiles and four
unpruned controls. All matched a whole-file DuckDB reference. Neither
engine wrote any objects. The eight main queries took 1.56 s and 2.32 s
by summed medians. The smaller advantage on CELLxGENE reflects shared
reads. Its two queries accounted for 92% of the Parquet bytes. Estimated
page reads reduce bytes but increase requests.

The [instruction checks](verification/README.md#analytical-sql-on-pinned-columns)
cover selected masks, hashing, arithmetic and file progress. A worker
fault test also found a broken connection when one peer failed as
another finished. The responding endpoint now handles the disconnect.
This first round left live R2, large partials, Q1 and Q6 open.

The first full-suite attempt stopped after `scatter-report` and
`scatter-controls` rejected a changed S13 package digest. Moving the
two format checks into the common page reader changed the packaged
source even though the earlier queries used the same behavior. The
ZQA1 reader now validates its own root. The original ZDR1 package,
digest and archived trial inputs remain byte-identical. Both S13 checks
passed after the correction. Keep the analytical runs before and after
this change separate.

31 December · **S20, S17 and S12 on one Linux bridge.**
The [membership protocol](benchmarks/platforms/MEMBERSHIP.md) now admits
readers to a running job and separates stopping assignments from stopping
the process. The operator waits for a release receipt. Keep sorted runs
on their original owners. Compare projected-byte and GET targets against
fixed file counts. Restrict optional recovery to one confirmed loss of a
non-owner between waves. No additional recovery log or object upload is
part of this path.

The first final-merge check returned the expected 257 but failed its
precondition. A boundary at 64 tasks had already consumed all counts on
the retiring readers. Keep the failed experiment visible and require
all three readers to hold counts at withdrawal. Compare physical process
changes with a separate warm admission test. Use the independent HTTPS
range meter and both engines under identical limits. The [acceptance
criteria](TPCH-PB-PLAN.md#compute-priorities) include outstanding work
outside this local test.

The [six local experiments](benchmarks/results/platforms/capacity.md)
returned 634 correct answers. There were no object writes.

1. **S20** added no GETs on a clean withdrawal. With warm processes,
   changing readers cost 9.0% at p95 in ZeroDuck and 3.1% in DuckDB.
   Count actual time until exit before claiming a deployment saving.
2. **S17** cut traffic by about 30% for 641 short files and 0.15% for
   the 84 MB projection. Automatic packing stays optional after DuckDB
   missed the CELLxGENE latency target. Keep four files as the default.
3. **S12** repeated 64 of 1,025 tasks per loss in all six fault trials.
   Each used 256 extra GETs and 62,976 extra storage bytes. The surviving
   workers kept their temporary merge files. Add no broader recovery
   work until long queries or actual loss rates justify it.

31 December · **S18 checkpoint and the next elastic compute test.**
The [same pinned query](benchmarks/results/platforms/mirror.md) ran from
a single read-only Linux volume and the original Mac directory. Both
engines returned 4,097 distinct IDs with 4,365 GETs and zero object
writes. The Linux setup verified and reused all 4,367 objects on a
repeat. New two-row fixtures can go directly into the Linux volume.
Only the HTTPS mirror mounts it during reads. Worker spill remains
private. Keep the Apple guest for regular reader checks. Both engines
finished sooner on the volume in two pairs of local timings. Mac
[file notification delays](benchmarks/results/platforms/mirror.md#mac-file-notifications)
were already present during controls before the storage change.

At 409,700 files a single 128 MiB loader hit its Linux memory limit.
The replacement handles at most 16,384 references before exiting.
Both cold and interrupted imports produced the same 416,257-object
snapshot in 26 sequential sessions. Cold peak memory was 113.6 MiB
per loader. File blocks occupied 1.73 GB for 323 MB of content.
The [receipts](benchmarks/results/platforms/mirror.md#why-setup-needs-a-separate-limit)
separate local setup from SQL and include the host pressure pauses.

[S20 comes first](TPCH-PB-PLAN.md#compute-priorities). Observe changing
demand and drain safely as an external controller changes the worker
count. Then use ready capacity better under shared bandwidth (S17) and
limit replay after abnormal worker loss (S12). Production memory sizing,
direct R2 and multi-host validation stay open.

31 December · **S18 on private local disk.** [92 complete answers](benchmarks/results/platforms/spill.md)
matched across 16 cases. Two of four workers handled more than ten
million distinct keys each. A fifth slot coordinated the query. Each
slot had one CPU and 256 MiB. Delivering all 20,971,522 ordered rows to
a local client took 7.18 s for ZeroDuck and 19.61 s for the DuckDB
control. Both wrote zero objects, made no index changes and saved no
recovery checkpoints. Temporary local block writes were 2.38 GB and
3.41 GB. The 256-task default avoided nine early merges for the count
and cut local block writes 81% versus eight tasks. A smaller ranked
join still wrote 41% more in ZeroDuck than DuckDB.

Earlier attempts hit Linux memory limits. An interruption during Mac
memory pressure led to a second, lighter lab mode with no idle cloud
emulator and checks between timed queries. Keep the Apple guest for
native regressions. [Batch interactive commands](workspace/README.md#reproduce-a-run)
in the offline tests because the Apple VM helper retained a pipe after
an interactive command. The five groups used 25 connections for 601 commands. The idle Mac
helper held 25 additional pipe descriptors afterward. Testing the memory
floor on dedicated Linux remains a [deployment check](TPCH-PB-PLAN.md#proposed-order-after-removing-the-task-ceiling).

31 December · **S18 large repeat and network tests.** All
[344 indexed answers across 92 cases](benchmarks/results/platforms/rounds.md)
matched. The updated 102,425-task exact distinct query completed in
12m 28s for ZeroDuck and 26m 43s for DuckDB on the same four workers
and coordinator. Both returned 409,700 distinct IDs. A separate verifier
matched all 819,400 original rows. Linux measured 2.02 and 2.04 GB of
network traffic on 152.6 MB of storage reads. There were zero object
writes. This is one local run per engine, with no claim about cloud
latency. The million-key ranked join medians were 235 and 401 ms.
On CELLxGENE, the selective distinct count medians were 320 and 531 ms.

Merging runs of similar sizes reduced ZeroDuck's early scratch writes
to 26.2 MB. Reusing a connection per task cut Linux traffic on 4,097
tiny files by 34% without saving a single GET. A lost worker's data
still triggered a full optional replay. The [proposed order](TPCH-PB-PLAN.md#proposed-order-after-removing-the-task-ceiling)
is larger reducer state (S18), bounded recovery (S12) and grouping
files by bytes and requests (S17). Kubernetes keeps control of capacity.

30 December · **S18 staging and key projection.** The
[first staged pool](benchmarks/results/platforms/rounds.md) completed 102,425
tasks on 409,700 physical two-row files with at most 256 active task
records. ZeroDuck took 20m 48s and DuckDB took 37m 41s on the same four
workers and coordinator. Both returned 409,700 distinct keys. Despite
only 152.6 MB of storage reads, ZeroDuck processed 626.8 MB of application
messages and wrote 3.39 GB of temporary data across the early merges.
Measure connection costs and repeated local work separately. Kubernetes
owns replica counts. S20 will expose demand and support draining.

30 December · **Earlier S18 on four existing workers.** The
[indexed SQL runs](benchmarks/results/platforms/relations.md) matched
DuckDB for 880 timings and 128 controls. A separate 100 timings and 28
checks on a constrained storage link matched too. For the compacted
CELLxGENE lookup the simulated shared link brought the four-reducer
medians to 3.72 s and 3.78 s. The pool handles exact distinct counts, unique
or repeated ordered keys and integer inner-join counts. Each side can
pin its own table. Full output, retries, skew, ties, NULLs and spill
are covered. Returning payload columns, additional types, queries over
more than 1,024 tasks and recovery from the loss of a peer were open
at this point. No managed AWS run was planned.

30 December · **S01 and S02 on a physical Iceberg table.** The
[publisher](benchmarks/results/platforms/iceberg.md) streamed 409,700
different two-row files, then added the next file in 83 ms. In a separate
test, indexing 3.60 GB of new CELLxGENE layout took 42.65 seconds after
commit. Both engines returned the same selective result, but the new
layout required 78% more Parquet bytes. Keep data layout and index
freshness as separate measurements. Replayed or dropped notifications
did not lose a commit in the two local 96-commit tests.

30 December · **S19 completed on the fixed pool.** [Distributed merge results](benchmarks/results/platforms/reducers.md)
cover 600 paired timed runs and 32 controls. Four reducers helped large
groupings. Keep the single merger for small or highly overlapping results.
The [two goals](TPCH-PB-PLAN.md#two-goals) remain bounded execution and wider
coverage of DuckDB read queries. This work preceded the writer and
distributed SQL experiments above. S14 still needs
a read-only direct R2 key.
Keep DuckDB API comparisons and CPU tuning deferred. Use [focused checks](workspace/README.md#choosing-checks)
during development and the full suite before handing work back.

30 December · **S12 accounting correction.** Two counter handles could
reuse the same debit. The [32-byte regression](FIXED.md) now refuses
the stale handle. A failed disk sync prevents dispatch. A lost reply
stays charged. The [repeat](benchmarks/results/platforms/compute.md#interruptions-before-and-after-delivery)
matched both engines on 12 recoveries under snapshot change, 40 controls,
34 more interruptions and two lost-reply checks. Keep this second run
out of the primary timing comparison because the Mac was busy.

30 December · **S17 queue order.** In the [3,136 follow-up answers](benchmarks/results/platforms/compute.md#queue-ordering)
priority cut short p95 in the original shared-link Auto burst from 3.82
to 1.82 s for ZeroDuck and 4.29 to 2.39 s for DuckDB. With shuffled
arrivals the direction of the change depended on individual pairs.
Priority shifted delay, saved no GETs and sometimes reduced throughput.
Keep arrival order as the default. Across the four timed local studies
all 8,916 answers matched with 125,724 GETs, 195.74 GB read, 0.66% extra
message bytes and zero storage writes.

30 December · **S14 second-link decision.** In [40 paired
comparisons](benchmarks/results/platforms/compute.md#is-a-second-machine-worth-testing)
two workers moved to a second simulated 32 MiB/s limit. All 48 exact
range reads matched across both conditions and engines. The split won
10/10 pairs per engine. It saved 29.3% for ZeroDuck and 28.6% for DuckDB.
The same four slots are worth testing across two physical hosts when an
independent connection is available. No host was provisioned.

30 December · **S12 and S17 follow-up.** 34 additional coordinator kills
led to 20 correct recoveries and six safe refusals. The CLI replay of a
completed job fetched only 9,144 index bytes. All [5,200 scheduling
requests](benchmarks/results/platforms/compute.md#timings) matched.
With four slots, fast-store bursts ran at 17.16 / 10.72 queries per
second in ZeroDuck / DuckDB. The shared connection narrowed that to
1.28 / 1.25. Other Mac activity coincided with a 12.8% slowdown in round
19. Keep every observation and report sensitivity to the final rounds.

30 December · **S14 direct range reads.** [540 paired local
answers](benchmarks/results/platforms/compute.md) matched the original
CELLxGENE reference, including a miss, a rare hit and a scattered top ten.
Both engines used 48 GETs and 101.27 MB for the top ten at every width.
With four slots the local HTTPS median was 251 ms in ZeroDuck and 311 ms
in DuckDB. A modeled 25 ms per GET and 32 MiB/s shared link brought both
to about 3.7 s. The direct private R2 check needs a read-only signing key.
The [host comparison](TPCH-PB-PLAN.md#when-to-use-a-second-machine)
holds total compute constant and changes only available network capacity.

30 December · **S12 restarts during a table rewrite.** Twelve process
interruptions across both engines, two seeds and three widths preserved
the initial 12,011 identities through four new snapshots. Another 40
local comparisons matched. One equal-count substitution changed the
answer digest. Wider incomplete waves cost more to replay. Native Linux
can supervise a fixed-width job with a private checkpoint and a lifetime
index allowance. The old files and intact disk still have to survive.

30 December · **S17 confirmation after a lost reply.** An opt-in check
recovered a slot with a 166-byte exchange across two restarts. It retained
32 GETs and 163,950 spent bytes. The [TLA+ model](verification/scatter/README.md#confirming-completion-after-a-lost-reply)
explored 554 states and rejected six unsafe variants. A silently replayed
POST violates its assumptions. Unknown tickets stay charged.

30 December · **Local elasticity first.** Managed Lambda and EKS trials
(S15 and S16) are deferred. [The compute plan](TPCH-PB-PLAN.md#compute-priorities)
starts with direct R2 reads from local workers and recovery during a
snapshot change. S17 chooses how many existing slots to use. S20 tests a
separate local controller that can start and drain containers as demand
changes. The hosted checks stay open. S01 and S02 cover Iceberg publication
independently of the worker pool.

30 December · **S19 matched single-merger baseline.** [360 Linux answers and
60 Mac diagnostics](benchmarks/results/platforms/README.md#s19-equal-resource-limits)
matched with zero object writes. One CPU and 256 MiB on all five containers
gave medians of 338 ms for ZeroDuck and 614 ms for DuckDB. Disabling reply
compression raised ZeroDuck to 400 ms. Raising its group budget from 8,192
to 131,072 brought the compressed median to 324 ms. The earlier slow handoff
did not recur. The harness now caps DuckDB spill in both SQL stages and
rejects different resource profiles. No multiple-merger experiment ran.

30 December · **S19 distributed merging, planned.** Both engines used
one final merger in the [million-group comparison](benchmarks/results/platforms/README.md#how-the-million-group-query-ran).
DuckDB finished 621 ms sooner on the Lambda emulator path. On local pods
the gap was 6 ms in ZeroDuck's favor. Each comparison ran once. The
[experiment](TPCH-PB-PLAN.md#s19-distributed-merging-for-grouped-counts)
starts by isolating data transfer and memory use, then compares several
mergers with the best single process. Keep S14 first.

30 December · **S17 budgets on attached disk.** The optional
[ledger](benchmarks/platforms/README.md#keep-a-read-budget-across-process-restarts)
remembered 75,744 bytes from a lost task, held its slot, let a second
slot finish the query and stopped a fourteenth call after a second
restart. [896 more indexed answers](benchmarks/results/platforms/README.md#what-survives-a-restart)
matched with no object writes. A 373-byte ledger still needed dozens
of syncs. Combining changes already waiting for disk helped under load.
Keep in-memory accounting as the default. The [bounded model](verification/scatter/README.md#retained-read-budgets)
checked 9,060 states. Independent active coordinators, provider
cancellation and actual billing remain open.

30 December · **S17 shared capacity and S16 worker loss.** The
[1,280 overlapping answers](benchmarks/results/platforms/README.md)
matched their original-file references. Giving each query a turn reduced
short-request p95 from 313 to 80 ms on the light four-slot Lambda emulator
mix. In the busier mix 20/20 short requests missed 100 ms. Automatic
sizing saved worker time on isolated reads but sometimes cost latency.
Keep it optional. The [two shared-pool searches](verification/scatter/README.md#shared-capacity)
distinguish a caller timeout from a stopped worker. A conservative mode
holds uncertain slots. When a local EKS Distro worker node stopped, the
survivor finished after exactly one retry. The failed task held 96%
of the input bytes. Both nodes ran on one physical machine.

30 December · **S14, S12, S15 and S16 local runtime tests.** The new
[direct pool](benchmarks/platforms/README.md) runs one ARM64 binary in
the AWS Lambda Runtime Interface Emulator and EKS Distro. The Linux
coordinator, workers and storage emulator have no shared input directory.
The worker fetches its assigned ranges and replies directly. The
[2,702 timed reads](benchmarks/results/platforms/README.md) include
the overlap tests, 1,176 held-out scheduling comparisons and 38 trials
on three directory layouts. A separate attached-disk handoff worked
between both runtimes. All queries made zero object writes. The next
deployment gate is direct access to a real object store from independent
hosts. No hosted AWS service or new R2 scan ran.

30 December · **S14 deployment baseline.** The
[indexed R2 benchmarks](benchmarks/results/elastic/README.md) established a
baseline on one Mac. The [local handler](benchmarks/scatter/entry.py) uses
mounted directories. The [isolated guests](benchmarks/elastic/agent.py)
use pipes to a relay on the Mac. Neither path has run on AWS.
This baseline motivated direct worker downloads, bounded responses and
the [independent host checks](TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers).

30 December · **Measure indexed reads first.** Time the miss, rare hit
and top ten on both engines. For the all-range baseline, reuse saved
measurements or `--plan-only --scan`. On the local 45-file index the
planner matched all 498 Parquet requests and 3,602,538,986 bytes with no
data reads. Actual full controls are reserved for a diagnosed problem
such as ineffective pruning. Do not infer speed from byte savings.

30 December · **S14 and S12 now default to direct replies.** The
[50 indexed runs](benchmarks/results/elastic/README.md) matched with
1,732 R2 GETs and no writes. The four archived scan controls stay separate.
The top ten needed 48 GETs, saving 57 requests compared with the earlier
remote checkpoints. The optional disk path recovered after a forced
coordinator crash. It reran two of six batches with zero R2 writes. Keep
request counts, R2 bytes, reply sizes and observed times separate.

30 December · **Earlier S14 and S12 remote checkpoints.** All
[84 timings](benchmarks/results/elastic/README.md) matched the independent
DuckDB answers. Four warm isolated workers reduced the selective query
from 18.75 to 9.60 s for ZeroDuck. The direct path took 4.57 s. The extra
57 R2 requests were expensive even with little byte amplification.
Compression reduced 7.18× to 1.69× on the million-group fixture. Overlap
saved about two seconds on scattered directory reads, with inconsistent
full-query gains. Both options stay explicit. The Mac checks host space
before each wave. A [manual resume](benchmarks/elastic/README.md) reused
four of six batches after SIGKILL and a late owner failed to publish.
The [recovery model](verification/scatter/README.md#recovery-model) checked
200 states and seven negative controls. Independent hosts, live Iceberg
retention during recovery, Lambda and EKS remain open.

30 December · **S14 remains local.** Both entry points passed
[26 isolated invocations](benchmarks/results/scatter/isolation.json).
Skipped the unused string-group reservation. The revised reader passed
185 generated comparisons including all widths from one to sixteen.
Of the planned 87 timings, 86 completed and matched DuckDB. The final
one-CPU direct control was interrupted for disk space. Retain the two
runs separately. The revised indexed query took 442, 258 and 207 ms
at one, two and four CPUs. The [new guard](benchmarks/scatter/space.py)
checks the Mac's free space through the shared mount. Recreating the
disposable VM preserved the benchmark volume and 6,706 temporary files.
The next step is testing real remote delivery, cancellation and cleanup.

30 December · **S13 passed on one ARM64 VM.** [87 initial local comparisons](benchmarks/results/scatter/initial/measurements.json)
and 169 generated comparisons matched DuckDB. On a real query two indexed
readers took 266 ms versus 461 ms with one. Four readers took 290 ms.
A separate 1.009 PB logical model used three physical files. In a stress
case, workers emitted 16.8 MB of grouped state for 5.96 MB of compressed
ranges. Account for result traffic when placing workers.
[Nineteen fragment proofs and a bounded delivery model](verification/scatter/README.md)
cover specific checks. The [S14 package](benchmarks/scatter/README.md)
ran through both local entry points. Remote delivery and cancellation
come next. Keep [S12 multi-host recovery](TPCH-PB-PLAN.md#s12-scattergather-queries-across-readers),
S15 Lambda, S16 EKS, S17 scheduling, S18 repartitioning and S01 streaming
Iceberg publication separate. Earlier priorities remain in the roadmap history.

29 December · [Stress a large index with a small local sample](TPCH-PB-PLAN.md).
Use the projected petabyte layout to set key widths, directory depth and
fanout. Keep real Parquet small. No full-size R2 deployment is planned.
[Results and limitations](benchmarks/results/tpch/README.md) ·
[Reproduction](benchmarks/tpch/README.md)

- [x] M0 · Eight SF1 tables and 22 DuckDB reference answers. Track
  [ZeroDuck SQL coverage](TPCH-PB-PLAN.md#m3-sql-coverage) separately.
- [x] M1 · Two signed INT64 extraction paths, comparison with decoded
  keys, boundary cases and repeated 1.15 GB input bursts.
- [x] M2 · Sparse directory and global-ID probes, 14 local proofs and
  exact SQL selection in a bounded 1,024-file experiment.
- [x] M3 · Two complete local runs, 1,920 timed lookup answers across
  four modes. ZeroDuck has 0/22 full TPC-H queries verified so far.
- [x] M4 · Old, current and lagging snapshots during 56 local replacements.
  Lance control for both static layouts and an append-only side table.
- [ ] M5 · [Compare both stores](TPCH-PB-PLAN.md#m5-choose-the-storage-backend)
  under the same Iceberg updates. Verify file discovery, deletion handling
  and lag recovery. Keep pending work, traffic and peak resources bounded.
- [x] Resolve small file windows from a verified R2 view without loading
  the catalog on the query node. Repeat scan controls for sparse and broad
  matches. Keep the INT64 TPC-H and live publisher work separate.
- [x] Reproduce the [file-count and grouping limits](benchmarks/results/tpch/EXECUTION.md)
  and check a forced-spill DuckDB control on the same SF1 sample.
- [x] [Stream a counted file list](engine/sql/stream/README.md) in one
  serial SQL reader. Checked 65,537 distinct files and one million
  occurrences of the same file. Scalar aggregates use no scratch.
- [x] [Spill integer grouped counts and rank them globally](benchmarks/results/stream/README.md).
  All 1.5 million SF1 order counts matched DuckDB. The 200,000-part
  top ten took 449 ms vs DuckDB's 223 ms in memory and 462 ms spilling.
  Checked cancellation, two-file quotas, I/O faults and [12 local proofs](verification/README.md#streaming-query-execution).
- [x] [Connect index pages to one streaming query](benchmarks/remote_stream/README.md).
  Bind an exact receipt and stream verified ranges with two transient
  file slots. Require acknowledgement, a matching final count and EOF.
  Return all mandatory groups even if the indexed predicate has no hits.
  The [R2 study](benchmarks/results/remote_stream/README.md) measures
  transfer, requests, spill and peak memory. A separate model drives
  every one of 1,953,125 logical files through SQL, including a
  forced-spill run with one live key. Another fixture retrieves 4,097
  distinct Parquet objects from R2 and verifies all 1,048,833 output
  rows under a 128-key limit. Its writer bypasses catalog enumeration.
- [x] [Use supported file sizes in the scale model](benchmarks/results/remote_stream/README.md#a-logical-petabyte-with-80-mb-files).
  Verify 12.5 million ordinals and their exact masks on R2. Repeat
  three 80.71 MB Parquet files to represent 1.009 PB, comparing the
  same 64 matches under clustered and scattered placement. The separate
  metadata-only test covered all 175 million groups in 28 min 16 s
  with 32.8 MiB driver memory and zero Parquet reads. The public
  `--plan-only` option predicted the exact R2 ranges on two fixtures.
- [ ] Replace the compatibility publisher's 4,096-file snapshot
  enumeration with bounded manifest walks and durable incremental
  publication, then test a live INT64 index. DISTINCT, joins and other
  grouped aggregates still need separate spill rules.

29 December · [Distributed index validation](INDEX-VALIDATION.md).
The [TLA+ pilot](verification/retirement/README.md) found two schedules
in which cleanup of an old version can break a newer index if physical
names are reused. Both reproduced locally. Remote deletion stays disabled.
Next, generate independent snapshot answers and model multiple writers
with old reader pins. Record actual histories for replay before moving
to independent hosts and sampled production checks.

29 December · [Results for the five live index goals](benchmarks/results/census/PROTOCOL.md).
Two readers confirmed new R2 coverage within three seconds on 29 of 30
large changes. One was late. All returned correct results. Producer cost
exceeded the original 5% target in two small, noisy comparisons. The
[protocol](INDEX-PROTOCOL.md) and [reproduction guide](benchmarks/census/STUDY.md)
cover publication, fallback, worker limits and wrong-version checks.

29 December · [Scale and correctness](CENSUS-PLAN.md#capacity-follow-up).
The [largest local index](benchmarks/results/census/PROTOCOL.md#what-fits-at-781-million-files)
covered 7.81 million synthetic file descriptions. Spreading eight
replacements across eight regions cost 4.65× the index traffic. After
one change per region, 128 scattered hits consumed all 512 requests.
Searching all regions exceeded the decoded header limit. Stop increasing
synthetic sizes here. The next unknown is how often matches and changes
spread this widely on a real table. Judge capacity by sustained changes,
complete results and network cost. The [petabyte analysis](INDEX-SCALE.md)
keeps projections separate from measured work.

28 December · [Partitioning the directory](benchmarks/results/census/PARTITIONS.md).
The separate and packed layouts agree across 634,017,430 row-group and
feature checks. All 60 plans using lagged indexes matched the live file
reference. The localized cold lookup saved 85% of index bytes. The 60-hit
search read 13% more than flat. Keep a resident path for small tables and
measure distribution across partitions alongside selectivity.
All 768 R2 answers and 16 local timing checks passed. The 3.60 GB
replacement reached a reader in 28.03 seconds. [Waiting through a replay](benchmarks/results/census/PARTITIONS.md#waiting-for-the-index-instead-of-scanning-immediately)
and issuing a cold lookup took 15.7–21.9 seconds for selective queries,
versus 142–158 seconds to scan uncovered files. Replay checks used HEAD,
so only the first figure includes publication.

28 December · [Reads during a rebuild](benchmarks/results/census/CAPACITY.md#giving-sql-priority).
All 16 local median checks passed across 2,592 SQL answers. On private R2
we repeated all six orders of SQL alone, with the usual writer and with
reader priority. Short searches with priority were 1.9% and 2.0% slower
than idle for ZeroDuck and DuckDB. They took 27.4% and 26.4% less time
than with an unrestricted writer. Same bytes and requests, about 3.5 s
more per rebuild. Keep the limit optional. Larger queries had slower
worst cases under priority.

28 December · [Read performance as the index grows](benchmarks/results/census/CAPACITY.md).
Kept direct resident reads, added bounded posting pages, a second routing
level for overlapping masks, a coalescing writer and repeatable SQL timing
checks. A fresh directory per query prevents stale guest file sizes. Both
engines still fetched 56 Parquet ranges for ID 10001 on the last snapshot.
The 3.60 GB compactor replay avoided 1,439 dictionary reads. The extra
pre-commit work was 4.71 s in one pair. Reader lag and producer time are
tracked separately.

28 December · [Large sparse updates](CENSUS-PLAN.md) and [results](benchmarks/results/census/README.md). A 3.65 GB commit adds 1.35 billion count entries. The two readers agreed on all 96 native SQL runs and 10 private R2 runs. A fully indexed selective query used 85.2 MB versus 4.78 GB by scanning. The median present feature hits 3,393 of 3,416 row groups. Report that distribution alongside any selective win.

28 December · [Repeated 3.65 GB changes](benchmarks/results/census/README.md#repeated-365-gb-jobs). Starting with closed local files and SQL traffic, 12/12 published on time every 20 s and 8/12 every 10 s. Recoveries passed for all 96 replacements across the two job sizes. All 72 concurrent reads and eight interrupted-coverage reads matched. Persistent workers won 16/16 paired local builds (3.24× median) and 12/16 on R2 (1.24×). Source uploads were separate. Keep the optional compressed writer separate from the release reader.

27 December · [Secondary indexes on MovieLens 32M](INDEX-PLAN.md). The [local study](benchmarks/results/movielens/README.md) found rare searches improved 5.09× for DuckDB and 7.39× for ZeroDuck on a shared file index. Across five bands, indexed ZeroDuck reached 1.50× geometric and 1.59× summed against indexed DuckDB. Leave the release reader and ClickBench headline unchanged.

27 December · [Actual private R2 reads](benchmarks/results/movielens/PRIVATE-R2.md). All 140 MovieLens answers passed at 100 and 500 simulated changes/s, with 24,716 real data GETs and 7.95 GB transferred. A one-second delay added 4.0 and 10.2 GETs respectively per search. The [public orders control](benchmarks/results/movielens/R2.md) measured a 42% byte increase with half the groups uncovered.

27–28 December · [Saving and recovering indexes on private R2](benchmarks/results/movielens/PRIVATE-R2.md#querying-a-recovered-index). The full study verified 476 SQL answers on the shared path and 128 in a separate native HTTP control. On the 64-file burst at 500 simulated changes/s, serving entries immediately while persisting batches of 16 cut downloads by 69% at the burst boundary. Verified eight cold recoveries. The four-upload configuration looks insufficient for sustained 500/s.

28 December · [Independent Iceberg indexing on private R2](benchmarks/results/census/ICEBERG.md). Option A passed four physical compactions. An independent warm reader could use the index after 12.57–15.70 s for ~1.2 GB replacements and 32.43 s for 3.60 GB. Discovery took 0.52–1.07 s. Read traffic for the largest index update was 92.97 MB. The experiment rejects unsupported schema changes and delete files.

Updated 2026-12-24 UTC · Direct Parquet performance against DuckDB

Keep the [single HTML dashboard](PROGRESS.html) current at each milestone.
Record experimental findings separately from complete suite results.
Run `.venv/bin/python benchmarks/progress.py` after adding complete
campaigns or use `--note KIND TITLE TEXT --source FILE` for log entries.
Source filenames are relative to `benchmarks/results/goal`.

Use this file to choose the next experiment. At the end of each iteration,
update the priority list, check off validated work, record newly exposed gaps,
and append a dated entry with the finding, evidence and decision. Keep raw
timings in [benchmark results](benchmarks/results/) and link them here.
For every performance recommendation, give a ballpark gain and name the
comparison and workload. Label a measured change, an estimate and a
fixed-work upper bound separately. Check the tradeoff on a second layout
and avoid adding percentages from different baselines.
Track suspected DuckDB bugs with standalone reproduction steps in
[BUGS.md](BUGS.md). Recheck them on each DuckDB upgrade and move verified
resolutions to [FIXED.md](FIXED.md) with the version and evidence.

## Compact SQL reader · 24 December

[Build comparison, raw timings and checks](benchmarks/results/sql-compact/README.md)
· [Dashboard](PROGRESS.html#compact)

1. [x] Keep the 82,576-byte buffered image runnable. Compare two
   byte-identical copies alongside DuckDB 2.0.1 on the 18 joins before
   interpreting small timing differences. Split wins 9–9, with a 2.6%
   gap in the sums of per-query medians.
2. [x] Share equivalent decoder and metadata paths. Retain distinct
   dispatch, frame and output behavior. Check the packed images against
   each other, including branch destinations, embedded data, failure
   handling and workspace bounds. Estimate 4–5 KB saved in shared
   code alone, with roughly neutral execution time.
3. [x] Compare the 74,204-byte shared layout with the simpler
   78,404-byte version that removes only the five duplicate Zstandard
   regions. Preserve the original reader and front end. Retire the
   68–73 KB estimate as a target. Further repacking solely to hit a size
   cutoff would move thousands of sites with no extra routine sharing.
4. [x] Gate default selection on the structural checks, local proofs,
   differential tests, error cases, launchers and repeated timings on
   the primary 18, separate 14 and 18 joins. Keep the two older readers
   available and record regressions as well as wins.

Both builds passed the 3,892-pair structural comparison, 27 local proof
claims, three refutations and 2,063 emulated proof examples apiece.
The two solvers agreed on all 67 conditions. The full-image blocker is
unchanged at byte 976. The first shared trial routed a required-page
check through common error cleanup. Restored the join-only exit and
made the earlier branch a negative control. Rejected an interrupted
timing run after an edit to the mounted shell script. Each join run
now stages a private copy before timing starts.

The smaller build saves 10.14% of the executable and 32.7% of the join
increment. This required changes to four planner transfers and 891
retained kernel words. All 2,383 generated SQL answers, six large-count
checks and 521 rejections passed on each image. The default also passed
132 launcher checks and the cold-cache demo. Across 15 emulated paths
through one worker, dispatches fell by 0.50%. The same 1,002,870
instructions ran in order after excluding direct jumps and no-ops.

The 18 joins measured 2.47× DuckDB directly, or 2.39× without the eight
short probes. Sharing changed summed time by +1.3%, −1.9% and +0.2%
against Buffered. The 3.8 ms loss on grouped lineitem became a 7.8 ms
win on swapping launch names. Three queries lost time in all three
trials. The median matched loss on each was under 0.4 ms. Keep those
cases visible. There is no clear overall speed change.

The first two single-table directions reached 1.86× and 2.05×, yet
pooling the samples before taking medians gave 2.41×. The host was
swapping heavily. We repeated the entire comparison and retained
all samples. The 18 primary and 14 additional statements measured
2.02× and 1.52× DuckDB by pooled sums, 1.83× and 1.48× by adding
run-level medians, and 1.93× and 1.81× across 24 full passes each.
Removing the URL substring scan reduces the primary result to 1.51×.

**Decision.** Use Shared for the CLI and REPL. Keep Buffered, the
Zstandard-only comparison and the bounded baseline available. Stop
size work at the boundary of the shared helpers. A smaller file alone
does not justify moving the independent reader or changing its hot
paths. Before making a general 2× claim, repeat on a quiet host.

## SQL default change · 24 December

This earlier step selected the buffered layout. It remains available
with `ZERODUCK_SQL_READER=buffered`.

1. [x] Rebuild the 82,576-byte buffered reader and match the measured
   binary byte for byte. Check the prior bounded reader independently.
   Reuse the five single-table seeds. All 1,180 valid cases and 260
   expected rejections passed. Repeat the decoder and output checks.
2. [x] Run the primary 18 and separate 14 single-table statements
   in both orders. Compare with the bounded reader in all six orders
   alongside DuckDB. Keep direct pairs and complete-list results separate.
3. [x] Investigate the initial 14.7% slowdown on the primary panel.
   Check for execution of any changed word with an untimed diagnostic.
   In one additional crossover, put each binary in each of the two
   launch positions, balance order, and keep every observation. Compare
   like slots including the identical-image control. The 14 additional
   statements showed a much smaller 1.9% time difference.
4. [x] Promote the verified buffered image in both public SQL entry
   points and retain the bounded image as a runnable baseline. All 132
   launch checks and 40 capability examples passed. Rechecked the layout,
   24 local join claims and three additional claims for the buffered reader.
   Preserve the old measurements and the four-worker scheduling caveat.

**Decision.** The [default reader study](benchmarks/results/sql-promotion/README.md)
reports 2.04× on the primary 18 and 1.62× on the separate 14. Removing
Q21 leaves 1.70×. Keep the initial 14.7% timing loss in the record.
All 64 checks with changed words redirected to error exits still matched.
With swapped names the default took 2.1% less time on the 18 and 1.4%
less on the 14. The sign changed and identical executable copies varied
by up to 9.7%. We found no repeatable change to single-table speed.
Do not pool these controls with the DuckDB comparison.

On 18 joins, the matched reduction was 37.3% from 1,166 to 730 ms.
The two-engine repeat reached 2.62× and 2.55× without eight short
controls. Both the previous and new CLI are 82,576 bytes. The baseline
is available as `ZERODUCK_SQL_READER=baseline ./zeroduck`. The adaptive
filter and the other loop experiments stay out of the default.

## Worker balance · 24 December

1. [x] Check Linux CPU accounting and separate DuckDB's query pool
   from its asynchronous helpers by verifying the surviving threads.
   Compare elapsed time, CPU cost and the busiest worker's CPU load.
2. [x] Compare the current join reader, decoder-only build, scheduling
   candidate and unchanged DuckDB on the original 18 SQL joins. Keep
   the four large-output and missing-key controls separate.
3. [x] Repeat without reader probes and compare the default DuckDB
   helper pool with 8 and 0 helpers on the same eight virtual CPUs.
4. [x] Test four workers and deliberately uneven files. Estimate the
   remaining benefit of balancing using measured CPU time and matched
   trials. Record exceptions as well as wins on the dashboard.
   - Before the size sweep, fix a diagnostic for the scheduling decision.
     Simulate file claims in input order with row groups as the weight.
     Compare sharing when projected idle capacity exceeds 20% against
     the fixed 16-path policy and both unconditional schedules. Reuse
     the same threshold at four and eight workers. This is an offline
     estimate that assumes the file weights are already known.
   - [x] Repeat all 13 eight-CPU layouts once after the other studies.
     The first reverse order overlapped 249.5 MiB of host swap-out,
     and the result for ten equal shards disagreed between estimators.
     Report both runs without discarding either.
5. [x] Interleave the same SQL and answers at one, four and eight
   virtual CPUs. A 2× speedup from four to eight would indicate ideal
   scaling at fixed CPU cost. Check the actual time and CPU cost at
   each width, since full utilization can also reflect additional work.
6. [x] Check the projected 5% CPU-capacity tradeoff with a pair of
   clients. Run two requests apiece on taxi duplicates, grouped lineitem,
   the 100-file scan and SF10 supplier. Test shared eight and four workers
   per client, then four on disjoint CPU sets. Report burst throughput
   and finish gaps independently of the isolated 18-query result.
7. [x] Count actual group partials from each worker on identical input
   grouped by key versus an attribute. Four workers saved 16–24% time
   and 51–57% CPU versus eight on two large-output random-key joins.
   Check how that changes on a larger supplier scan before proposing
   any worker limit.
8. [x] Hold all eight CPUs available for each reader and vary only the
   number of ZeroDuck workers. Include ordered keys, a LIMIT 1 control
   and two supplier queries. Keep the faster default for scanning if a
   lower limit only benefits some large outputs. Four saved 18–20%
   on the 131k-key controls, including LIMIT 1. Four cost 15–60%
   on the supplier queries. Keep eight as the default.

**Decision.** The [worker study](benchmarks/results/sql-join-balance/README.md)
and [dashboard](PROGRESS.html#joinBalance) distinguish worker load from
total CPU work. On the ten longer joins, the current CLI kept 6.03 CPUs
busy to DuckDB's 7.64. The candidate reached 7.60. Budget 0–2% for
further scheduling work on that set, with an idealized 5% ceiling.
Prioritize the decoder (26% measured time saved on the 18) before
scheduling and buffering (another 17% at eight workers, 5% at four).
For two clients, four workers each instead of eight gave the candidate
3.3% higher burst throughput. Budget 0–5% on similar work. Pinning
alone gave 1.4% with an order reversal. Treat it as a 0–2% prospect
with downside risk. Keep both policies experimental.

## SQL joins · 24 December

1. [x] Bind one optional dimension file as `d` alongside the ordered
   fact shards `t`. Accept a single-file self-join, table aliases and
   either order of the ON equality. Keep SQL in the native reader.
2. [x] Reuse the checked integer hash join and worker reductions. Carry
   duplicate multiplicity and NULL semantics through independent key
   filters, aggregate projection and grouping by a dimension attribute.
3. [x] Exercise the prompt, one-shot queries, invalid plans, memory
   layout and differential cases against DuckDB. Keep the measured
   single-table image and its evidence reproducible.
4. [x] Time the new SQL path including binding, planning and output,
   report its size, and update the capability table and dashboard.
   - [x] [Benchmark 18 SQL joins](benchmarks/results/sql-joins/README.md)
     with two orders and compare each change in the same trial as DuckDB
     and the preceding reader. Keep the single-table campaign separate.
   - [x] Check scalar intervals with equal multiplicity, page reduction
     and compact lookup by a dimension attribute. Regress the lost
     extrema on later shards and missing NULL group at the output cap.
   - [x] Remove one interior key and test high-cardinality output on
     both controlled data and the TPC-H supplier projections. The strict
     interval reader dropped from 1.79× to 0.76× by summed medians.
   - [x] Compare direct lookup with explicit holes when the entire
     signed span fits the existing array. Across six queries with a gap
     it took 1.156 s versus 1.700 s for the preceding reader. Across
     the 18 original joins both took about 1.118 s. Keep this change.
     Wide and unequal-multiplicity cases stay on the hash path.
   - [x] Check the final reader through the CLI and REPL on real data.
     Both interfaces matched all 30 answers. Archive the [24 local
     proofs](benchmarks/results/sql-joins/proofs.json) with the exact
     image digest and keep the whole-reader limitation explicit.
   - [x] Audit the [single-table controls](benchmarks/results/sql-joins/README.md#effect-on-single-table-reads)
     and [reproduce the reports](tests/sql/check_report.py) from a clean
     source tree without local benchmark tools.

**Previous CLI baseline.** In 432 pairs the 82,576-byte reader
won all 18 join medians, 1.58× by summed medians and 2.06× geometrically.
Removing the eight short controlled probes leaves 1.48× summed on ten
queries. The 2× summed target would require about 239 ms less total time.
Prioritize the long lineitem and supplier scans over microbenchmarks.
Check how much time the decoder spends on each column before considering
new paths. Keep sparse and variable-weight build tables in any comparison.

The frozen reader took 1.038× as long as the new reader by summed medians
and 0.994× geometrically on single-table queries. Neither reader showed a
consistent advantage across the six engine orders.

## Slower join profiles · 24 December

The [buffered reader](benchmarks/results/sql-join-profile/README.md)
clears 2× by summed medians on the 18 joins. The single-table panels
are scored independently. See the
[per-query dashboard](PROGRESS.html#joinProfile).

1. [x] Collect independent worker clocks and program counter samples.
   Tag key and measure decompression separately. Validate profile output
   against DuckDB and strip all probes from timed builds.
2. [x] Test row-group scheduling, reuse the existing Snappy path, and
   measure the two changes together against the current reader and
   DuckDB in all six orders. Test 1–64 input paths and the 100-file scan.
3. [x] Test a 32 KiB CSV buffer on large sorted output and verify LIMIT,
   complete-row boundaries and short writes. Repeat the combined
   candidate on the original 18 joins with DuckDB alone.
4. [x] Sweep grouped and scalar filters, half-missing and sorted keys.
   Retain the adaptive grouped filter as a separate prototype. Reject
   both scalar loop edits on current evidence.
5. [x] Check the 24 previously proved instruction ranges. Add local
   proofs for the scheduling rule, output cursor, literal step,
   index clamp, conditional accumulator and sampling stride.
6. [x] Isolate the [decoder-only change](benchmarks/results/sql-join-profile/decoder-only/)
   with the original file claims. It cut summed time by 26% to 842 ms,
   reaching 2.12× against DuckDB and 2.03× on the ten longer queries.
7. [x] Before promotion, repeat the single-table controls on the exact
   proposed release. Preserve the existing checks on malformed compressed
   data and the known whole-reader verification gap.
   - [x] Retest the schedule on unequal files and another core count.
     The [worker study](benchmarks/results/sql-join-balance/README.md)
     shows a 17% time saving at eight workers and a 3% cost at four on
     the same five twelve-file joins, relative to decoder reuse alone.
8. [ ] If duplicate-key taxi joins matter, test dictionary-ID lookup
   with unequal build multiplicities. Preserve NULL and multiple
   attribute contributions. Avoid tuning the sampler to one cutoff.
   An estimated 10–20% cut in probe and update time would save about
   7–15% on the duplicate taxi total and under 1% across all 18.

## Verification and footprint · 24 December

- [x] [Measure executed instructions](benchmarks/results/footprint/README.md)
  on the actual Linux ARM64 binaries. Keep emulated dispatch counts separate
  from native time and hardware counters. Check the new reader against
  the frozen single-table reader and show all 22 queries on the
  [dashboard](PROGRESS.html#dispatch).

1. [x] [Track packed size](benchmarks/results/sizes/README.md) against
   the exact DuckDB executable, with separate whole-file and load-segment
   measures. Update the [chart](PROGRESS.html#size) with each SQL release.
2. [x] [Separate constants](verification/reader/README.md), check all
   instructions and direct edges, isolate verifier failures in tiny
   programs, and compare count alternatives against DuckDB. Preserve the
   measured 57,008-byte release and its seven local SQL proofs.
3. [x] **Submit the three pairwise adds upstream.** [ZeroLang PR #847](https://github.com/vercel-labs/zerolang/pull/847)
   covers `UADDLP`, `UADALP` and `SADALP`. The [patch run](verification/reader/PAIRWISE.md)
   cleared all 16 affected sites. Both solvers agreed on 32 conditions
   across 11 local proofs. The release and the 0.17.0 baseline stay fixed.
4. [ ] **Whole reader blocked on both builds.** Recheck when the
   decoder, Linux syscall policy and call model change. Keep explicit
   failure under `--require-whole`. A passing ELF layout would still need
   semantics for file operations and worker synchronization, loop
   invariants, and a SQL-to-result contract under stated input assumptions.
   See the [reproduction](verification/reader/README.md) and
   [timing controls](benchmarks/results/verification/aggregate/README.md).

### Whole-reader verification roadmap

This is our proposed order. We found no dated upstream commitments in
[ZeroLang's milestones](https://github.com/vercel-labs/zerolang/milestones)
or its [proof documentation](https://zerolang.ai/docs/prove) on 24 December.
The [current inventory](benchmarks/results/verification/pairwise.json)
counts static instruction positions. A call, loop or syscall can matter far
more to a proof than many instances of a missing arithmetic instruction.

| Order | Work | What would count as progress |
|---|---|---|
| 1 | Widening shifts and variable shifts | Start with `SSHLL` at PC 4573 in the separate layout and PC 9412 in the eight-row aggregate. Add `SSHLL2`, `USHLL` and `USHL` with signed, high-half and out-of-range shift tests. These cover 14 of 21 remaining decode refusals. Then prove one complete vector update including its count, value sum and tail bounds. |
| 2 | Remaining decoding and executable layout | Account for five `PRFM` hints and two CRC operations with explicit CPU assumptions. Check the separate-code image against all 224 ranges. Preserve the measured release until a candidate also passes the 18-query differential and timing checks. |
| 3 | Addresses, ABI and calls | Decide which of 28 `ADR` sites, 33 uses of `x18` and six unconventional returns can use the normal ABI. Establish a checked caller/callee contract for one real `BL`, then compose the parser, decoder and aggregate. The 430 direct calls need separate treatment from the refusal counts. |
| 4 | File input and outputs | Reconcile the ELF policy for `fadvise64`. Specify mapping bounds, read failures, output and exit for an immutable file. Check the single-worker path first, with a precise statement of which Linux behavior is assumed. The binary has 60 `SVC` sites. |
| 5 | Workers | Model all 83 atomic or ordered memory sites and prove ownership, publication, completion and merging without lost or duplicate rows. Retain scheduler and worker-failure controls. |
| 6 | End-to-end result | Start with one filtered count on a bounded, well-formed Parquet file. Prove the SQL-to-plan mapping, page and row bounds, loop invariants, NULL behavior, arithmetic bounds and exact output. Expand by operator and encoding. Track malformed-input rejection separately. |

In parallel with instruction work, try a minimal two-routine call proof as
soon as the prover models `BL`. Re-run the [pinned controls](verification/reader/README.md#reproduce)
and the [patch checks](verification/reader/PAIRWISE.md#reproduce) on future
ZeroLang versions. Keep `--require-whole` failing until the complete
contract holds. Continue using DuckDB for independent result checks.

## Read-only SQL roadmap · 23 December

The [capability table](engine/sql/CAPABILITIES.md) compares v47 and
current SQL against DuckDB, grouped by the phases below. Keep a working
example and a rejected example for each partially supported feature.
Update [the checks](tests/sql/check_capabilities.py) alongside changes.

**Completed 18/18 through SQL text** on the [original statements](benchmarks/results/sql/archive.tsv).
Both engines parsed, bound and planned the queries on each timed call.
The [SQL measurements](benchmarks/results/sql/README.md) cover 864
pairs with zero answer mismatches. ZeroDuck took 2.832 s versus 5.844 s
by summed medians, or **2.06×**. The geometric mean was **2.70×** and
the raw total ratio was **2.04×**. Every query won at the median and
13 reached 2×. Removing Q21 reduces the summed result to 1.785×.

**2× held on repeated queries.** Actual passes were less consistent.
The median of 12 back-to-back lists was 2.37× with two engines and
1.97× when rotating all six orders with the positional reader. On
[14 additional queries](benchmarks/results/sql/other.csv) the figures
were 1.81× summed and 1.66× per list at the median. Keep this distinction
in any public claim. Preserve all three controls when changing the SQL
reader. The [writeup](benchmarks/results/sql/README.md) and
[post draft](publication/sql-thread.md) use the SQL timings.

The original 18 positional queries remain the reference. Before
this work DuckDB 2.0.1 planned all 18 [replay statements](publication/replay.py)
and the ZeroDuck prompt rejected all of them after binding the input as
`t`. Keep v47 and those original results frozen.

1. [x] **SQL frontend.** Tokenize SQL in ZeroLang, parse expressions,
   bind the input columns and plan supported operations. Keep the prompt
   and one-shot entry points. Reject unsupported statements and trailing
   text. Never hand the query to another SQL engine.
2. [x] **Analytical SELECT.** First cover all 18 measured queries. Include
   filtered and distinct counts, numeric aggregates, byte predicates,
   grouping, ordered limits and the result expressions those queries need.
   Check changed identifiers, literals and ordering, NULLs, wrong shapes,
   multi-file inputs and the full results against DuckDB. Track broader
   aggregate combinations, ORDER BY, LIMIT and HAVING separately.
3. [ ] **Expressions and row projection.** Generalize SELECT lists,
   Boolean trees with SQL precedence and NULL semantics, arithmetic,
   casts, CASE, coalescing and date functions.
4. [ ] **Relational execution.** General joins, derived tables, CTEs,
   intermediate results, cost-based planning and bounded memory.
   - [x] One filtered integer inner join with aggregate output and
     optional grouping by an independent dimension attribute.
   - [ ] Filters on separate fact and dimension columns, multiple
     measures, outer joins, strings, composite keys and join chains.
5. [ ] **Advanced analytics.** Windows, set operations, grouping sets,
   nested types, spilling and further DuckDB read compatibility.

**Next priority for SQL.** Extend the expression representation and
NULL handling before adding more operators. Start with parentheses,
mixed AND/OR precedence, integer and byte NULL tests, and predicates
on columns independent of a scalar DISTINCT key. Then support row
projection, multiple measures, general ordering and HAVING. Add type
checks for logical types, casts, text decoding and collations before
claiming broader DuckDB semantics. Keep clear errors for unsupported
plans. See the [current SQL reference](engine/sql/README.md).

**Measurement contract.** Start both engines with SQL text on every
call, including binding, planning, reading and output. Keep both
directions and engine orders, result hashes, exact query texts,
reader versions, matched ratios and complete-list runs. Keep positional
numbers separate. Avoid special cases for query names, files, columns,
constants or datasets. Keep the [static checks](tests/sql/layout.py),
[proofs](verification/sql.py) and [differential tests](tests/sql/check_queries.py)
together when changing the frontend or worker protocol.

## Consolidation decision · 23 December

**Stop positional tuning on this Mac.** The repeated trials show meaningful gains
from key storage reuse, direct group offsets and compact reducer slots.
Host pressure can reverse small wins, even with two byte-identical readers.
The next useful evidence would come from an independent Linux ARM64 host
and a different workload. Do not pick more instruction variants from the
same machine. Unchecked experimental ideas below are parked.

Keep v47 as the installed positional CLI. The [CLI selection](benchmarks/results/goal/sample48-selection.json)
is `direct-index-next`. On the 18 it beat v47 in 35/48 matched passes
and in all four orders. On the other 14 it won only 27/48 and two of four
orders. The [session selection](benchmarks/results/goal/sample48-open-selection.json)
is `channel-idle`. It retains key record storage, excludes that storage
from unrelated worker processes and adds no helpers. It has the broadest
set of repeated measurements. Neither selection depends on the results
from the two additional shard lists.

**Local tests concluded.** In the [same 24 passes](benchmarks/results/goal/controllists47.md)
two byte-identical readers scored 1.942× and 2.077× summed. With both
engines open, record reuse reached [1.947× on the 18](benchmarks/results/goal/warm-expanded48.md)
and [1.990× on the other 14](benchmarks/results/goal/warm-other48.md).
The two extra sets of 8 million rows measured [1.971×](benchmarks/results/goal/sample48-live-adjacent.md)
and [1.859×](benchmarks/results/goal/sample48-live-spaced.md) with reuse.
These speedups use summed query medians. Keep process lifetimes separate.
A change in startup cost does not establish a faster execution kernel.

See the [decision and evidence](benchmarks/results/goal/README.md),
[final comparisons](PROGRESS.html#validation) and [runnable examples](README.md#which-reader-to-use).
The remaining priorities below are a record of the exploration.
Reopen the performance question on a second host with a different workload.

## ZeroLang verification · 23 December

- [x] Prove both standalone kernels and selected reader instructions with
  [ZeroLang 0.17.0](verification/README.md). Keep the existing packer
  and all three measured binaries fixed. Require non-vacuity, checked
  digests, negative controls and fresh solver results.
- [x] Cross-check eligible solver queries with Bitwuzla. Exercise actual
  ARM64 branch destinations, logical buffer limits and all eight-row
  masks independently. See the [recorded results](benchmarks/results/verification/results.json).
- [x] Prove selected dictionary counting and literal search operations
  on the same binaries. The [follow-up](benchmarks/results/verification/fastpaths/results.json)
  adds seven receipts and 4,288 emulator executions. Both runs together
  cover 197 distinct instruction positions shared by all three readers.
- [ ] For the next reader revision, add a non-executable stack declaration
  and supply an accurate code and data map. All three frozen images currently
  fail the ELF header gate. Keep `--require-elf` separate from local proofs.
- [ ] Establish caller preconditions and error propagation around the
  Compact Protocol decoder. The [patched prover](verification/reader/PAIRWISE.md)
  handles `uaddlp` at PC 9409. The complete SIMD aggregate still needs
  shifts, loop bounds and caller invariants. Continue DuckDB differential tests
  for query semantics and worker behavior.

## Reproduction and sharing · 23 December

- [x] Set up the private ZeroDuck repository and a [small SQL prompt](README.md#try-sql-in-a-minute).
  Keep the native filtered count and sum parser. Document which other
  queries need positional arguments. Use checksum-pinned [GitHub blobs](examples/github-blobs.txt)
  for test queries, a verified local cache and a separate offline mode.
- [x] Audit all 864 repeated pairs and 372 complete passes. Match all
  18 result digests against a [separate answer replay](publication/replay.json).
  Cover the original URL and advertising ID columns independently with PyArrow.
  Separate the [invalid page indexes](BUGS.md) from the measured fixtures.
- [x] Prepare the [writeup](publication/README.md), [figures and drafts](publication/thread.md)
  and [reproducible data](publication/method.md). Share 2.13× summed and
  2.70× geometric only with the repeated-query scope, the complete-pass
  results and the proof limits. Keep the repository private.
- [ ] On a second ARM64 host, freeze reader and workload choices in advance.
  Balance the immediately preceding engine separately from the current
  pair order. DuckDB-first and ZeroDuck-first subsets differ in every
  campaign. The current schedule cannot identify the cause.

## Goal and constraints

Build a ZeroLang-only engine for local Parquet reads, starting with filtered
aggregates and extending to grouping. Hand-author the Linux AArch64 ELF and
its instructions directly in hex or reuse unchanged verified catalog routines.
File I/O, parsing, decoding, execution and output all belong to the engine.
Keep fixture generation, test drivers, timing and DuckDB outside the query path.
Keep Linux ARM64 as the primary end-to-end benchmark. Label native Darwin
experiments separately and disclose differences in file setup and timing.

## Cache and multicore work, in execution order

1. [x] P0 Audit shared writes. Isolate the queue at byte 128 and check
   both reader and writer addresses in the packed executable.
2. [x] P0 Quantify [logical writes](benchmarks/results/cache/traffic.csv)
   and [sample anonymous memory](benchmarks/results/cache/memory.csv).
3. [x] P1 Test cache-sized decode/consume batches, including multiple
   short runs. Fuse compact reference emission into the group probe loop.
   Retain page decoding by default. Direct dictionary-to-filter fusion
   was tested separately below.
4. [x] P1 Discover host and guest topology. The VM obscures physical sharing.
5. [x] P1 Verify eight distinct guest CPU masks and compare pinned and
   unpinned runs with both ten and eight guest CPUs available.
6. [x] P1 Run the reader directly on Apple Silicon. The affinity hint returned
   error 46. Native throughput is measured, physical placement remains open.
7. [x] P1 Compare dictionary lookup on both platforms and verify dispatch.
8. [ ] P2 Test per-cluster queues on hardware with verified cache domains.
   The current workload has private per-chunk dictionaries. Revisit shared
   dictionaries only if multiple workers will consume the same dictionary.

## Benchmark method and earlier decisions

Use 2× DuckDB on analytical reads as the objective. Time both engines on
the same input, eight CPUs and equivalent output. Use the geometric mean
of within-query median DuckDB / ZeroLang ratios as a summary and show
each query. A suite average never establishes 2× on every query.
Keep cold starts, repeated/prepared data and native storage separate.

For the read replacement decision track the cost of running one of each
query, with the summed time ratio based on independent engine medians.
Compare the original 14 and the added four within the same run of 18.
The separately timed core can have very different system conditions.
For each complete panel the time still to save is the sum of ZeroLang
medians minus half the sum of DuckDB medians. A negative value means
the observed run cleared the target. Repeat with both query orders
before treating this as repeatable.
Report corrections, regressions and unsupported behavior. Keep the
[experiment data](benchmarks/results/goal/) and the original v32 control.

The fixed suite includes filtered aggregates on yellow taxi, the regions
projection and SF10 lineitem, full ClickBench Q2, Q8, Q5, Q6, Q13, Q21,
Q37 and Q38, and eight-shard URL, Title and MobilePhoneModel nonempty
counts. Keep projected duplicates, synthetic controls and other diagnostics
outside the average. Track both full results and changed-path holdouts.

The [v42 comparison](benchmarks/results/goal/v42-direct.md) cleared 2× on
both summary measures. See the [cross-checks](benchmarks/results/goal/v42-audit.md)
for reverse order, the original reader, Docker, mounted files and cold
guest files. Keep investigating the individual misses and the separate
grouped DISTINCT and multi-key reports before extrapolating to other queries.

Keep a second, predeclared 18-query panel. It adds the four full
Q9, Q11, Q14 and Q15 reports once each to the same 14 cases. The
[first run](benchmarks/results/goal/v43-expanded.md) exposed four losses
and brought summed speedup down to 1.11×. Score both panels separately
and repeat in reverse order. Test smaller scales and adversarial key
distributions independently. Favor gains that lower the total time as
well as the equal-weight geometric mean.

The [v44 audit](benchmarks/results/goal/v44-audit.md) records 2.91×
geometric and 2.15× summed on the core. The expanded result reached
2.41× and 1.62×. The latter still needs roughly 599 ms off a sweep
at the measured DuckDB times. Keep the six individual misses visible.

The [v45 audit](benchmarks/results/goal/v45-audit.md) records both the
first run under high load and an independent repeat. The repeat won
every paired median. The 14-query core reached 2.84× by geometric mean
and 1.93× by summed time. The expanded results reached 2.53× and 1.62×,
with six reports below the target. The two orders differed materially
on total time. Keep rotating the engine order and showing the Mac load
alongside the measured guest times.

In [v46 core](benchmarks/results/goal/v46-direct.md) the geometric mean
was 2.77× and the total was 2.30×. On the
[expanded panel](benchmarks/results/goal/v46-expanded.md) these were
2.47× and 1.99×. Six paired medians were below 2×. Q15, Q13, Q6 and
Q9 are the largest individual contributors. A 16.8 ms shortfall in
total time is smaller than the observed variability. Compare v45,
v46 and DuckDB together, reprofile, and check fresh inputs before
deciding whether the improvements generalize.

The [first v47 panels](benchmarks/results/goal/v47-local-audit.md)
reached 3.00× geometric and 2.51× summed on the core, 2.75× and 2.18×
on the expansion. The [first repeat](benchmarks/results/goal/v47-repeat-audit.md)
reached 2.84× and 1.68× on the core, 2.67× and 2.04× on the expansion.
[Position, guest reads and host load](benchmarks/results/goal/v47-variation.md)
varied strongly. The summed result on the core failed to repeat. Keep
all three observations visible on the same dashboard. The
[third campaign](benchmarks/results/goal/v47-third-audit.md)
reached 3.03× geometric and 2.48× summed on the core, 2.72× and
2.23× on the expansion. [Pooling all 1,704 raw pairs by query](benchmarks/results/goal/v47-pooled.md)
gives 2.98× and 2.35× on the core, 2.70× and 2.13× on the
expansion. Only the expansion cleared 2× summed in all three runs.
The third workload script added unrelated synthetic cases. The
archived signatures differ. Check each one and verify exact
agreement outside the unused case arms before pooling.

For [complete passes](benchmarks/results/goal/distance48.md) also show
the median within-pass DuckDB to ZeroLang total time ratio. The
installed v47 controls across all matched three-engine comparisons
currently reach 1.979× on the 18 and 1.713× on the other 14. To
reach a median of 2× at fixed DuckDB times, a proportional speedup
would need cuts of 1.0% and 14.4% respectively. Keep all trials
that enter those comparisons visible. Re-evaluate these numbers
after each complete list campaign and keep independent runs with
one ZeroLang reader and DuckDB separate.

The [interleaved result](benchmarks/results/goal/balanced47.md)
favored v47 on 13 of 18 paired medians against v46, 18 of 18 against
DuckDB. The 2.92× geometric and 2.21× summed measurements include all
24 rounds, with heavy system-wide paging. Use v47 as the installed
reader and control. Continue to track the nonempty URL filter gain,
Q15, Q6 and Q9 misses, and the Q13 variability. Preserve the smaller
controls and all release panels independently.

In [twelve complete passes](benchmarks/results/goal/sweep47.md)
the median ratio of actual totals is 2.33×, with eight at or above 2×.
Summing per-query medians on the same data gives 2.23× and the
geometric mean gives 2.39×. The four individual misses at workload
level make consistency the next question. Keep whole runs separate
from repeated-query timings and show the shortfall in milliseconds
alongside the two original measures.

The [instrumented repeat](benchmarks/results/goal/press47.md) measured
2.84× geometric, 2.08× summed and 1.93× at the median of complete passes.
With five of 12 meeting the objective, the 2× result needs more margin.
Q6 and Q15 both varied even when guest reads were low. Keep whole-pass
scores separate from diagnostic workloads.

1. [x] Profile the slow worker per V1 page. Cross-check masks against
   PyArrow. Q37 and Q38 leave 65.2 and 41.9 MB of data-page output
   with zero selected rows. Skipping this alone helps latency less than
   the volume suggests.
2. [x] Test sharing large chunks with idle workers, including dictionary
   fallback. The first four-way trial brought both original reports close
   to DuckDB. Keep the CPU budget bounded by workers that finished.
3. [x] Audit execution and verify the page scheduler with complete grouping,
   forced failures, live and unused dictionaries, reordered and mixed pages,
   NULLs and unaligned final masks. Test smaller slots with equal capacity.
4. [x] Profile the shared index, large byte values and predicate materialization.
   Include the coordinator and page helpers in the [PC samples](benchmarks/results/goal/v33-profile.csv).
5. [x] Count repeated integer IDs directly for same-key grouping. Use SIMD
   dictionary decisions for data pages without nulls. Check low-cardinality,
   densely packed, wide, corrupt and multiply padded ID streams.
6. [x] Combine signed integer measures with masks in vectors. Check signed
   extremes, large sums, sparse filters, mask boundaries and nullable pages.
7. [x] Accelerate string containment and the dominant Snappy loops. Check
   long and short fields, mixed prefix frequency and independent codecs.
8. [x] Reduce integer exact-set work. Count only observed dictionary IDs,
   prefetch for high cardinality, and share page tables where workers have
   independent stacks and scratch. Check failures after initial binding.
9. [x] Profile byte-key lookups, allocation, page faults and ranking on
   Q6, Q13 and controls. Avoid a change that only wins at one cardinality.
10. [x] Check numeric Snappy and byte decompression separately. Try reducing
   the dependency between commands and the cost of searching common prefixes.
11. [x] Measure disk reads directly, including cold guest files. Check
    consumption of PLAIN bytes and low-cardinality byte IDs without
    materializing every classifier result.
12. [x] Measure v35 directly in both query orders. The [20 paired rounds](benchmarks/results/goal/v35-combined.md)
    reached 2.09× by geometric mean. The summed ratio was 1.48×. Retain
    all 14 cases and keep targeting the expensive reads.
13. [x] Reduce random index probes and repeated byte work in Q6 and Q13.
    Include other byte columns, nullable, sparse, dense, one- and two-pass
    controls. Check that a fast path preserves exact distinct counts.
14. [x] Test simpler exact integer-set probes and measure fault costs
    on Q5, single-column and skewed distributions.
15. [x] Recheck the decompression bottleneck on byte and numeric PLAIN
    pages. Hold out independent codecs and full-size columns.
16. [x] Compare original vs revised under both orders, verify on a second
   runtime and measure outstanding gaps. Evaluate reusable physical data
   separately from direct reads if the latter hit a throughput limit.
17. [x] Check work distribution at smaller scales, and evaluate a change
    to partitioning or scheduling against both small and large tables.
18. [x] Recheck end-to-end time, including the sum of medians, the number
    of cases reaching 2× and the geometric mean. Keep all query weights
    unchanged. Require full-group comparisons for Q13, Q37 and Q38.
19. [x] Partition high-cardinality integer observations by hash, keeping a
    deterministic fallback for skew, mixed encodings and capacity. Validate
    the worker barrier, exact counts and cost on dense and sparse inputs.
20. [x] Profile and reduce string lookup on large tables. Evaluate batching,
    ownership, better use of the shared arena and a faster byte decoder.
21. [x] Retest the most expensive byte-array queries with the new scheduler.
    Test command decoding, substring matching and compact indexing against
    other columns and cardinalities. Keep the same 14 original cases.
22. [x] Measure how often complete page bounds settle byte predicates.
    Verify null counts, order, arbitrary literals, prefix semantics,
    CRC coverage, missing metadata and fallback to decoding.
23. [x] Reduce the first-touch cost of publishing byte keys. Check dense and
    sparse groups, worker-private versus shared memory, and high-cardinality
    lookups without changing exactness or accepting size-specific regressions.
24. [x] Keep pursuing the largest remaining cost, exact phrase keys in Q6
    and Q13. Test independent slot tags, collision handling, memory placement,
    hash cost and whether reductions can usefully be split between workers.
    Keep other columns, small scales, reversal, skew and sparse queries.
25. [x] Isolate major faults on shared host files. Compare Linux read-ahead,
    targeted file hints and explicit column reads. Check guest-local warm and
    cold inputs, mixed storage, both hosts and errors in the chosen hints.
    Discard the buffered prototype before extending its short-read and
    oversize tests. The selected code keeps the original mapped data.
26. [x] Recheck release and control on both runtimes, audit the query
    digests and report sensitivity to order and round variation.
27. [x] Fix integer reducer clone failures. Force failures at the first
    and third launches, scratch exhaustion, private producers and late
    reducer errors. Preserve the original count of result slots.
28. [x] Reprofile residual byte and string work. Measure distinct and
    ranking separately. Keep synthetic, distinct-by-group, IN-list and
    high-cardinality controls outside the fixed 14-query score.
29. [x] Repeat Q9, Q11, Q14 and Q15 at both scales. Prioritize expensive
    shapes that lag DuckDB. Check complete outputs on smaller data and
    validate ranking order as well as all key/count pairs for limited output.
30. [x] Evaluate sharing and partitioning for grouped pairs. Measure
    lookup and counter costs, including sparse selected rows, skew,
    negative values and a group with only NULL measures. Preserve exactness.
31. [x] Validate any retained version against the complete suite, the
    archived release and the new controls. Document costs and limitations.
32. [x] Remove duplicate composite-key lookups where one component
    determines the other. Preserve 64-bit values, NULLs and distinct pairs
    with the same first key. Cross-check low and high fanout.
33. [x] Test dense and sparse inputs for the next largest costs in the
    profiles. Evaluate reference materialization, memory placement and
    high-cardinality key ownership. Verify uncommon fallbacks before
    timing replacements on both panels.
34. [x] Try retaining the first distinct integer in the byte group, including
    integer extremes, NULL-only groups and integer values that could equal
    an address. Check exact values before and after partitioned execution.
35. [x] Profile Q9 grouping and reduction separately. Test reuse of the
    previous integer group, low-overhead counter updates, batching across
    the local reducer and the cost of writing dense partition logs.
36. [x] Revisit the shared costs in Q6, Q13, Q14, Q15 and Q21. Prioritize
    cross-column gains from key lookup, parallel selection, decompression
    and ownership of variable-length keys over tuning a single distribution.
37. [x] Verify duplicate-free, descending top-K output at a tied cutoff
    by checking every returned key against the complete DuckDB result.
    Include signed extremes and groups with only NULL measures, K on
    either side of 64 and both worker schedules. Keep the stricter
    exact-set rule for the timed queries.
38. [x] Repeat v45 on both panels with Mac load tracking. Keep the busy
    runs separate. Profile direct dictionary-to-reference conversion,
    known-length substring search and Snappy command dispatch independently.
39. [x] Try faster ranking without losing cutoff ties. Estimate the useful
    share before adding a parallel merge. Compare record and overflow
    prefetching with direct slot selection on new columns and on sparse data.
40. [x] Check surviving changes together, including the Apple host mount,
    Docker and cold guest files. Use the original output, timing and build
    checks and publish all panel results, including the remaining gaps.
41. [x] Verify and compare 17–24-bit wide dictionary groups. Check every
    packed lane and truncated input, nullable IDs, RLE transitions, signed
    values and padding. Retain a scalar tail and validate mixed encodings.
42. [x] Separate compact record cost from worker counter collisions.
    Exercise one-to-many composites, sparse predicates, hot keys, byte
    widths and an independent densely grouped column.
43. [x] Test substring filtering on repeated prefixes, arbitrary position
    and UTF-8 text outside ClickBench. Retain the existing query mix and
    separately measure the cost of decoding short Snappy commands.
44. [x] Eliminate the collapse in byte-key dispersion for short structured
    keys. Cover widths 1–16, both byte orders, full outputs, repeated
    prefixes and genuine equal-hash collisions. Keep the original panels.
45. [x] Compare a private anonymous byte map when address space is shared.
    Check masked maps, mixed launch failures, helper workers, partition
    isolation, memory pressure, late damage and both scheduling modes.
46. [x] Quantify the cost of writing group offsets and materializing keys
    for grouped distinct and composite counts. Include nullable pages and
    high fanout before removing or narrowing any intermediate value.
47. [x] Reprofile an integrated candidate on the full expansion. Check
    the cost of scans, ranking and faults by stage, then revisit the
    largest remaining gaps using independent workloads.
48. [x] Compare fixed and adaptive exact pair caches with consecutive
    duplicates, repeated nonadjacent pairs and uniform pairs. Prove a
    missing page, forced replay or saturated partition still gives the
    original outcome. Keep all 64 bits of each measure.
49. [x] Quantify primary index size versus collision cost. Test a bounded
    overflow area and direct probing on dense, sparse, small and large
    inputs. Force wraparound and check complete groups and late damage.
50. [x] Retest both panels in a quieter window. Report all results from
    completed campaigns, separate VM disk placement and remeasure the
    archive queries for each release on the full-history chart.
51. [x] Protect short byte keys beyond the first overflow region. A closer
    second start limits initial page faults but could force all insertions
    through one tail above 12.6 million distinct values. Test three bounded
    probe sequences, wraparound and actual arena and full-sort limits.
52. [x] Compare first-touch hints, smaller scalar headers and optional
    architecture-specific atomics. Require ordinary shared-memory and
    launch-failure behavior, exact ties and non-ClickBench measurements.
53. [x] Exercise all 100 shards with tied rankings for Q9, Q11, Q13,
    Q14, Q15, Q37 and Q38. Use both schedules around K = 64 and compare
    every emitted key, including when DuckDB chose another valid winner.
54. [x] Re-run a fixed sample of archived readers on all 100 shards.
    Include results only if both replay orders completed and all three
    report digests match. Keep the common 8-shard chart separate.
55. [ ] Address the highest remaining time costs after the combined
    release. Try reducing byte probes or unused value materialization,
    with separate tests at small and large cardinalities and using
    independent payloads. Keep failed experiments and trade-offs visible.
56. [x] Test how the grouped DISTINCT working set fits in cache. Hold
    the total log size constant across 64, 128, 256 and 512 partitions.
    Include hot, sparse, uniform and skewed groups. Check full replay
    and the unmodified scalar path at both schedules before deciding.
57. [x] Evaluate composite counts with four offset conversions per
    vector, exact counts without a presence marker and a separate
    all-defined integer loop. Check NULL integers and strings, tied
    cutoffs, adversarial integer values and the maximum supported rank.
58. [x] Check paired string copies and full equality. Force all keys
    through a single hash to expose any skipped byte. Include every
    mutation position up to 129 bytes, larger boundaries, binary keys,
    dictionary pages, both data page versions and both schedules.
59. [x] Test short-distance Snappy copies, separately for one byte
    and for repeating patterns. Verify malformed offsets, short
    remaining output, all copy types and full bytes before timing.
60. [x] Establish the influence of engine rotation, memory pressure and
    query order on the apparent release gains. Compare against v45 in
    the same rotations, record CPU and I/O and audit against checksums.
61. [x] Recheck both headline panels after combining improvements.
    Measure variation independently of individual misses, and retain
    the original v32, mounted files and cold comparisons separately.
62. [x] P0 Restore metadata skipping when a BYTE_ARRAY chunk begins
    with dictionary indices and falls back to PLAIN. The first v46
    three-engine run suggests a repeatable regression on projected
    URL and Title. Check D27 lifetime, force the fast branch on and
    off, verify nullable, unbounded, V2 and mixed data, and withhold
    installation on the persistent guest until the repair is verified.
63. [x] Avoid checking the presence counter for every row of a grouped
    distinct query. Prove the missing-value path keeps NULL-only groups
    visible and leaves ordinary integer groups unchanged when replaying
    or sharing partitions. Test rank ties, zero counts and mixed keys.
64. [x] Attribute the cost of producing the pair log. Separate memory
    faults from writing pairs and compare read and write traffic under
    different degrees of skew before changing the representation.
65. [x] Separate the cost of synchronizing on an occupied hash slot
    from inspecting its tag. Keep publication atomic, require an acquire
    before touching candidate data and test the worst collision chains.
66. [ ] Investigate a hash table that can grow with observed cardinality.
    A wide primary table already helps at high cardinality and hurts
    small inputs. Do not select a table based on the name, query,
    benchmark scale or the number of files.
67. [x] Recheck grouped pair reuse. Move the decision to a partition
    reservation and keep the last pair in integer registers for the
    duration of a measure page. Verify all register lifetimes and
    force admission, suspension, resumption and shared replay.
68. [x] Compare isolated and combined changes against the corrected
    reader at the original four secondary probes. Include the two byte
    queues, independent inputs and both engine orders. Keep improvements
    only when repeatable on the affected workloads.
69. [x] Avoid writing a synthetic padding length on every insertion.
    Distinguish empty byte keys, lost publications and unallocated
    tails. Verify serial and parallel walks, exact distinct counts,
    full grouping, replay, rank boundaries and rejected inputs.
70. [x] Reduce grouped DISTINCT log traffic without dropping any
    measure bits. Try shorter group references and check replay at
    both partition and local set limits, NULLs, skew and ties.
71. [x] Separate memory faults and actual stores on the byte allocator
    with matched worker samples. Use mixed reservations, empty bytes,
    inline integer zero and adversarial group sizes as independent gates.
72. [x] Validate page-marker as v47 against all build and guest checks.
    Repeat the archive and both primary panels as well as host and cold
    controls. Preserve v46 and the installed v45 for direct comparisons.
73. [ ] Isolate the paired byte comparison on short and long repeated
    keys. Check its CPU share and rerun it against the combined build.
    Guard against attributing unrelated workload swings to this change.
74. [x] Count actual tag rejections, repeated probes, equality checks
    and new records at each bank. Check whether batching misses can
    save enough work to matter, with fixed placement and atomic
    publication. Include highly skewed and nearly full inputs.
75. [x] Check the admission policy for a recent-pair cache under a
    balanced order with the v47 changes. Include runs, shuffled rows,
    NULL measures, random 64-bit values, taxi, lineitem and ClickBench.
76. [x] Repeat v47 after high host load. Retain the initial sample
    regardless of results. Start a new pair of 18/14-query panels
    when the Mac one-minute load is below 25. Compare v46, v47 and
    DuckDB with both readers taking turns in the warmup position.
    Report the first complete repeat, including any later load spikes.
77. [x] Measure batches of identical, already selected pairs. Skip only
    complete spans of equal 32-bit group offsets and 64-bit measures
    on pages with no missing measures. Cover boundaries, NULLs, sparse
    selection, alternating keys, distant high bits and partial tails.
78. [x] Show the two timing series and the middle 50% of observations
    on one chart. Verify all recorded quartiles, missing builds and
    the seven replay choices. Report host load and both campaigns.
79. [x] Check every pair against guest reads and compare both engine
    positions. Keep samples with reads in the headline score.
80. [x] Measure the host's system-wide paging across comparisons of
    v46, v47 and DuckDB. Take snapshots outside all measured calls.
    Avoid drawing per-engine conclusions from system-wide counters.
81. [x] Check long string equality using a single reduction over four
    vectors. Include 8–512 byte repeated keys with identical row order,
    PLAIN pages with and without Snappy and a separate build forcing
    every tag and probe start to collide. Compare against two-vector
    and one-vector readers on unrelated workloads before deciding.
82. [x] Try direct destination offsets for PLAIN, fully defined byte
    keys in composite and grouped distinct queries. Preserve the
    sixteen-key prefetch queue and the ordinary nullable, dictionary
    and partition paths. Check queue boundaries, null measures, empty
    versus missing keys, mixed pages, truncation and repeated output.
83. [x] Separately price skipping four more consecutive zero-length
    values after an empty match or rejection. Require both row and
    byte bounds, and explicitly detect accepted and excluded pages.
84. [x] In the grouped DISTINCT reducer, test storing a reference to
    the immutable logged pair instead of a second copy. Compare four-
    and eight-byte entries at the same load factor. Check both values
    on every tag hit. Force a single tag and start slot, overflow past
    128 probes and replay of a full partition. Measure both heavy reuse
    and almost unique pairs, including the NULL-only group case.
85. [x] Measure read-ahead on virtual filesystems. Keep the normal
    advice and add bounded ranges, then test preparing page tables
    for a selected chunk. Require identical answers if Linux ignores
    the request. Keep guest-local, host-mounted and cold results apart.
86. [x] Compare one and two initial probes with four on the current
    three-range table. Check both transitions and wraparound, skew
    and full capacity. Evaluate separate secondary prefetch address
    calculations on both key queues, with and without earlier overflow.
87. [x] Keep the first distinct measure in a byte group's temporary
    pointer during single-pass parallel reduction. Test the record's
    pointer value as a real measure, concurrent attempts, NULL presence,
    partition spill, long tails, both rankers and reconstructing the
    output pointer. Count the avoided log entries and compare with
    many values per group, especially touching a shared hot key.
88. [x] Check whether the benchmark guests can use large pages for
    anonymous shared working sets. Leave system policies unchanged.
    Evaluate only bounded, optional hints that retain ordinary-page
    behavior if unsupported.
89. [x] Reuse the producer's hash during grouped DISTINCT reduction.
    At the same sixteen bytes per entry, pair the full measure with a
    checked relative counter address and low hash bits. Verify every
    pointer recovery path, collision, overflow and fallback. Compare
    against recomputing the hash in the same layout. Check byte groups
    and integer groups, including missing keys and integer zero.
90. [x] Reduce each shared pair slot to four bytes. Use a 25-bit
    index for aligned 32-byte records and a seven-bit rejection tag.
    Keep full equality, retries, output and capacity. Check the
    composite case, serial distinct, forced collisions, partition
    overflow, full replay and rejection before output. Compare the
    same physical layout with one, two and four million primary slots.
91. [x] Verify that a small group table can stay on the original
    DISTINCT path using the location of each published key. Skip the
    initial MiB of records. Detect both routes and revisit old keys
    after growing. Compare a separate, bounded eight-row prefetch.
92. [x] Replace the 64-bit comparison, subtraction and mask in
    group-offset conversion with unsigned saturating subtraction.
    Compare four and eight lanes. Validate zero, pointers spanning
    a 32-bit boundary, dictionary and plain tails and NULL pages.
93. [x] Compare the two safe overflow layouts on structured keys
    and repeated byte workloads. Check both sides of the 27-million
    key capacity boundary. Retain the slow high-bit scaling results.
94. [x] Convert a fully defined byte dictionary to compact group
    references once per page. Write them directly on repeated and
    packed runs. Compare the half-page admission rule with bounded
    unconditional conversion. Verify each packed width and tail,
    unreferenced entries, invalid IDs in every lane, NULL fallback,
    both output modes and mixed pages with all three schedules.
95. [x] Fold the first composite count into the successful claim.
    Test the inline byte record separately from the shared overflow
    pair. Check a never-referenced dictionary key, rejected and NULL
    values, pointer-value collisions, lost publication, all child
    ranks, partial launch and full fallback. Time single and multiple
    measure values per key on the same inputs against v47 and DuckDB.
96. [x] Measure producer launch, last file, scan completion, reducer
    work and worker finish times at the barrier. Check the complete
    result against v47 and DuckDB. Separate waiting from CPU samples.
97. [x] Keep the recent-pair filter decision across page boundaries.
    Exclude the first reservation in each partition from the miss
    estimate and test a shorter sampling period. Force sleep, hit
    and reactivation and compare both clustered and shuffled pairs.
    The first window comparison is withdrawn for a cursor alignment
    error. Rerun both orders with the guards in cycle_check.sh.
98. [ ] Compare private anonymous memory for the grouped DISTINCT
    append log and reducer table when all workers share one address
    space. Verify the launch decision under separate address spaces,
    late arrivals, cancellation, mapping failure and a full log.
    Check each group and separate page faults from elapsed time.
99. [ ] Quantify launch imbalance on highly selective predicate scans.
    Determine how often workers open files, skip by metadata or handle
    row groups before changing queue policy. Check broad predicates too.
100. [x] Remove unused output fields from scalar byte DISTINCT.
     Measure a count plus length and a single length word with the
     presence flag in its high bit. Check dictionary keys without rows,
     capacity, repeated keys, table exhaustion and the unchanged
     integer and grouped cases before measuring against DuckDB.
101. [ ] Measure how many comparisons and which slot ranges are
     responsible for the composite-wide regression with two million
     initial positions. Test four million slots with the admitted
     counter and allocation changes before considering a release.
102. [ ] Isolate direct dictionary references using a separate key
     generator with sparse and dense predicates, clustered RLE runs,
     randomly ordered IDs, varied dictionary size, small and large data
     pages and nullable fallbacks. Check whether building once per
     dictionary is safe and useful across page and file boundaries.
103. [ ] Remove the integer dictionary lookups that simply return
     their own index on grouped DISTINCT. Decode checked IDs into
     the final group buffer. Compare 32-bit IDs, 16-bit IDs in the
     upper half and four known groups per iteration. Verify in-place
     bounds, unused groups, all packed lanes, short and long RLE,
     rejected IDs and both integer types before timing Q9 and controls.
104. [x] Instrument per-worker recent-pair hits, suspended rows, log
     admissions, full partition attempts and repeated trips to the
     shared fallback. Explain the quantity loss before selecting a
     default. Verify the counters against independent totals and test
     reactivation with both short and long negative controls.
105. [ ] After a partition reaches its irreversible 8 MiB limit,
     let that producer mark its private cursor as full. Compare
     avoiding repeated failed reservations alone and in combination
     with the pair filter. Verify one-block and actual capacity,
     hit detection, exact shared replay and absence of a flag on
     non-full partitions. Use the same data as the cache study.
106. [ ] Shorten the dependency between consecutive Snappy commands.
     Keep the same 129-byte input and 128-byte output guards. Compare
     a next-tag load indexed by command size with fetching the tag and
     both operand bytes in one word. Check all tag transitions, short
     and long literals, illegal distances, skipped tails, both codecs
     and the independent numeric decoder before drawing conclusions.
107. [ ] Measure the selectivity of integer measures in grouped queries.
     On eligible all-defined pages try validating IDs into narrower
     scratch and resolving only surviving rows. Keep RLE, hybrid padding,
     dictionary sizes, type width, nullable and PLAIN fallback, selection
     and adjacent duplicate semantics covered independently. Require
     clean rejection of an out-of-bounds ID even on an excluded row.
108. [x] Quantify apparent gains for identical binaries. Put another
     unchanged v47 in the same balanced rotation as direct offsets.
     Check both orders against DuckDB, within-rotation differences,
     system CPU and paging before selecting a combination.
109. [x] Repeat both reducer reference sizes on the same ordered 20
     cases. Compare against the first 24 pairs, including actual
     guest reads, CPU and host pressure. Check for a benefit on Q9 and
     shuffled pairs, a regression on Q14 and losses near capacity.
110. [x] Extend matched historical replays to Q9, Q11, Q14 and Q15
     at eight shards and at fixed 100-shard checkpoints. Include Q37
     and Q38 from the first predicate-chain build at 100 shards.
     Compare each version against the same DuckDB, record both run
     orders, result hashes and load. Keep release scores independent.
111. [ ] Simplify the byte hash loop without changing which bytes it
     reads or how they mix. Retain the final 16 bytes for a single load
     at the known end position. Try one and two preceding blocks per
     iteration. Compare every hash with v47 inside untimed readers, force
     a wrong hash and check the 15/16 boundary, real keys, variable
     lengths, collisions, nulls, empty strings and arbitrary prefixes.
112. [x] Complete the individual histories for the remaining nine
     release queries. Use the actual extended taxi, regions and SF10
     aggregates from the first compatible parallel version, Q2/Q8
     and all three projected string counts from the first COUNT(*)
     implementation. Preselect full Q21 checkpoints before measuring. Keep
     original panel scores separate and preserve failures and gaps.
113. [ ] Test prefetch of the group record for each selected composite
     pair. Compare eight records with and without prefetch to sixteen
     with prefetch. Preserve insertion order and the exact integer.
     Check every short tail, sparse pages, nullable fallback, misses in
     the inline slot, collisions, mixed pages and both schedules. Detect
     invalid read and write cursors before any access.
114. [x] Compare repeated queries with complete sweeps. One engine
     runs every query before switching to the next. Alternate who
     goes first and reverse the query order in a separate run.
     Keep DuckDB open and use identical result checks. Track actual
     per-sweep ratios, sums of per-query medians, CPU, guest reads
     and paging. Keep this experiment separate from both panels and
     show the split of 14 common queries and four additions.
115. [x] For single byte-key rankings with a bounded top K, store the
     count, length and bytes. Rebuild the key pointers only for winners.
     Keep a 32-byte minimum and the existing count and length offsets.
     Check that the allocator, workers and final walk always agree on
     the stride. Exercise padding, limit boundaries, NULLs, ties, large
     keys, fallback paths and full output against the original reader.
116. [x] Explain the misses in complete sweeps with per-call evidence.
     Log CPU split, page reclaim, refaults, and guest memory and I/O
     stalls where available for both engines. Check active heap size
     before the call. Preserve all runs including passes with slow
     ZeroLang calls and zero guest reads. Compare calls on the same
     query before interpreting differences between engines or workloads.
117. [ ] Start the first slot load while collecting each byte key.
     Save a snapshot alongside the 27 active hash bits in both queues.
     An empty snapshot must retry the current slot. Nonempty slots
     never change. Use an acquire either on collection or before
     consuming a possible match. Test late publication, forced
     collisions, duplicate values in a batch, partial tails, rejected
     values and exact equality. Compare against slot prefetch alone.
118. [x] Reduce repeated clearing of grouped DISTINCT reducer tables.
     A private table can tag each live entry with the unique partition
     number and initialize only the newly reached bytes. Test the same
     tags with the ordinary clear as a control. Poison retired scratch,
     force collisions, vary partition sizes on one reducer, cross the
     replay limit and check exact signed values, NULLs and both schedules.
119. [x] Check why CPU time changes for identical work. Run a fixed,
     independent integer loop before and after the same query for
     both readers in a separate diagnostic. Measure elapsed and guest
     CPU time, preserve both directions and raw counts. Check for
     similar variation when there is no I/O. Never scale the scores
     by this probe or drop a run based on its result.
120. [x] Make the per-query costs of the complete passes visible in
     the dashboard. For medians and every individual pass, check all 18
     results, both totals, geometric mean and distance from the goal
     against raw readings. Distinguish them from the two release panels.
121. [x] Force a clean exit on either new major-zero branch in the
     range-hint reader. Validate all Q6 results on 100 local files and
     require the detector to fire on the mounted copies. Check both
     scheduling orders. Do not attribute unchanged-path gains to hints.
122. [x] Test retaining anonymous key storage across repeated queries
     in a separate ZeroLang-only process. Compare a fresh process, an
     equivalent resident control with new pages, retained records,
     and retained slots. Reopen input and recheck answers on every
     request. Do not reuse results, dictionaries, counts, or file
     mappings. Check discarded padding, unpublished records, NULLs,
     mixed worker launch, cancellation, input replacement, resource
     exhaustion, failed queries and clean stop. Track memory after
     completion as well as time and page faults. Report setup and
     retention separately from the fresh-process score.
123. [ ] Keep all four primary slot probes and the original placement
     order throughout the query. On the first three tag misses, try
     advancing directly without computing the range transition. Compare
     this alone, with queued secondary prefetch and with prefetch only
     after a miss. Force equal tags, different tags and the final primary
     slot. Verify responses on smaller inputs, dense sets and mixed pages.
     Check publication retries, first-empty insertion and overflow paths
     before repeating both query orders.
124. [x] Extend the experimental resident reader to take a new argument
     list for every call. Keep one trusted local caller. Reopen and verify
     files, reset request storage and recheck output. Exercise changes of
     grouping and type, repeated keys, both schedules, large requests,
     split writes, malformed requests and late errors. Compare resident
     controls and the original CLI on the entire 18-query sequence with
     DuckDB. Report cold launch, retained memory and shutdown separately.
     Preserve the ordinary CLI as the release comparison.
125. [x] Retain the first 16 MiB of slots alongside the byte records as
     an independent trial. Clear that prefix explicitly and discard the
     remainder. Force keys spanning both sides, near capacity and after
     smaller calls. Estimate the incremental gain and memory cost against
     retaining just records and the full index.
126. [ ] On PLAIN pages without nulls, reserve the four-byte length
     of every remaining byte key in one check before reading the first
     key. Check the payload length against the remaining space as each
     key is read. Compare with the original loop and an early empty-key
     path. Exercise short length words, truncated values, extra tails,
     empty strings, mixed pages and last partial batches. Keep the
     original nullable and indirect paths. Measure count, grouping and
     distinct on the same input mix as the direct-offset trial.
127. [ ] For scalar byte DISTINCT, try a four-byte entry for keys of up
     to five bytes. A reversible transformation supplies a starting index
     and a quotient. Store the quotient and probe number together, so an
     occupied slot proves exact identity. Check all lengths, zero bytes,
     dictionary entries with no uses, concurrent publication, repeated
     keys across pages, overlapping probe paths, last slots and fallback.
     Compare small, empty, mixed-length, dense and collision-heavy sets
     with DuckDB. Include the 100-shard panel cases as controls.
128. [x] Check how much of each gain survives when direct group offsets
     and early reads of the secondary probe range operate together.
     Compare all four combinations in both directions with DuckDB.
     Include full reports, dense and sparse keys, small shards,
     compressed and plain data, hard collisions and capacity failures.
     Verify both queues, completion after partial drains and every group
     on Q9, Q11 and Q14. Do not select a change based on summed time
     alone if independent controls consistently regress.
129. [x] Apply the best supported standalone changes to a candidate
     and compare against the installed release and DuckDB on both
     panels. Preserve the CLI and the changing-query diagnostics as
     separate measurements. Repeat actual passes in both directions,
     compare their shortfalls and inspect remaining misses. Check
     layout, damaged inputs and complete output before promotion.
130. [ ] Measure a wider skip after a rejected key on all-defined
     integer measure pages. Compare two groups of four offsets with
     finding the exact first nonzero lane. Keep both tail checks and
     the nullable path. Test each position, partial final pages, signed
     measures, alternating sparse and dense runs, repeated groups and
     complete selection. Reuse the original Q9, Q11, Q14 and Q15 panel
     with separate small and generated controls.
131. [x] Check the four-byte reducer with direct offsets, with and
     without probe prefetch. Use the ordinary direct reader in the
     same rounds as a control. Compare Q9, Q11 and Q14 across all three
     standalone tests before choosing a layout. Check interactions on
     sparse, shuffled and skewed input, hot groups and full partitions.
132. [x] Compare v47, the best combined reader and DuckDB on matching
     full passes. Rotate all six engine orders and reverse the query
     order. Keep launch, teardown and output in the timed interval.
     Record the paired speedup over v47, actual pass totals, number at
     2×, CPU time, guest disk reads and host paging. Test first with an
     identical v47 executable under another name. Keep the original
     two-engine release panels as an independent check.
133. [x] Freeze a separate set of analytical queries on the last
     eight ClickBench shards (92–99, 7,997,497 rows). Change the group,
     measure and predicate columns. Include whole-group results, high
     cardinality ranking, scalar and grouped DISTINCT, substring and
     prefix counts. Recheck every result with DuckDB and both worker
     schedules. Report unsupported or mismatched queries. Keep these
     timings outside the original 14 and expanded 18. These rows are
     part of the full source data. This tests transfer to other queries.
134. [ ] Check the stores in the Snappy interior loop. In v47 two
     instructions at the end of its transfers account for about 41%
     of the Q21 samples. Test moving the upper 32 bytes first and
     splitting the two paired stores independently. Keep distances,
     validation, logical lengths and the fallback decoder identical.
     Include overlapping copies, tiny tails, invalid inputs and complete
     decoded values in both schedules before timing the full reports.
135. [x] Isolate process lifetime from retained memory. Compare the CLI,
     a session that discards the query workspace after each response and
     DuckDB alone. Start one session per list and charge launch, transport,
     cleanup and shutdown to the list. Use the identical CLI control for
     an estimate of variation with the same query and engine orders.
136. [x] Profile the largest misses on the additional queries. Measure
     signals in the byte lookup, record allocation, decoding, grouping
     and final ranking. Check tag and length rejections, the number of
     unique keys, page faults and CPU time. Compare the two initial
     controls to quantify variation. Keep this diagnostic separate from
     the release. Retest on the entire second set after integration.
     Sample the current binary and the two combined candidates on
     matching full-size queries, changing which columns are grouped.
     The timing binaries stay free of sampling instructions.
137. [x] For a validated PLAIN key whose row is already selected, let
     the winning slot publication include its first contribution. Try
     this on the standard layout and the scalar DISTINCT layout with
     a presence bit in the length word. Keep dictionary entries
     unmarked until selected. Force a lost race, a retry, a mixed
     PLAIN and dictionary duplicate and an unreferenced entry. Check
     top K and full grouping on the ordinary layout. Measure release
     queries and controls at several ratios of repeats to unique keys.
138. [x] Test both compact reducer combinations on complete lists.
     Include one with and one without secondary prefetch because
     Q15 changed direction between orders. Each test rotates the
     candidate with v47 and DuckDB for 12 rounds per direction on
     each of the 18-query and 14-other-query lists. Preserve all
     results including regressions. Compare CPU and read volume,
     report changes in paired pass time and 2× hit rate, and check
     the same measures on the byte-identical reader experiment.
139. [x] Identify which of the 32 query shapes actually reach the
     direct offset store, compact DISTINCT lookup, queue and extra
     prefetch. Use four independent untimed diagnostics. Require an
     explicit path marker together with the controlled exit, and
     compare every normal exit to DuckDB. Distinguish calls that
     reach the queue guard from calls that issue the extra hint.
     Expose changes in CPU and wall time for unaffected queries as
     controls. Never drop any query from the workload measures.

140. [x] Measure adjacent equal PLAIN byte keys on the original
     shards. Separate physical neighbors from neighbors after rejecting
     empty values, and report random length matches as well as actual
     equal bytes. Include search phrases and independent fields. Use
     the observed reuse and the overhead on unrelated values to decide
     whether to test a page-local shortcut. Preserve full equality,
     the first selected occurrence, and every grouped count.
141. [x] Test exact neighboring values only within the current
     16-entry queue of selected PLAIN keys. Try the scalar set alone
     and compare merging counts on every key against a 16-byte
     threshold. Compare full bytes before skipping hashing. Test
     mismatches in every position, 15/16/17 entry boundaries, page
     changes, rejected rows, first empty keys, repeated batches and
     counter cache conflicts. Include uniform lengths without reuse,
     string collisions and late input errors before measuring.
142. [x] Count per-page cache misses and shared increments on
     composite frequency queries. The minor version and country
     reports spend 24–32% of their samples in this counter path,
     although their byte dictionaries are small. Compare a second
     location per hash with double the direct capacity. Keep the old
     16 KiB footprint as a separate control. Check hits on both
     locations, a third colliding address, late pages, NULL measures,
     full output and private cache clearing. Include Q15 and
     high-cardinality pair controls in both orders.
143. [x] Show repeatability across complete, audited comparisons in
     the dashboard. Compare each experiment with its concurrent v47
     control on the same axis. Use one baseline series per comparison
     for the hit count, even with the identical copy. Link each row to
     its per-query timings. Verify every metric and both query sets
     against the raw measured calls on desktop and mobile.
144. [ ] For grouped DISTINCT and composite frequencies, keep a
     destination for every selected measure position, including
     repeated byte keys. Reuse the preceding resolved group pointer
     only within the current direct-offset queue after an exact byte
     comparison. Test intervening empty keys, changed measures, NULLs,
     disagreement in every byte, storage reuse across pages, collision
     retries, first and last batch positions and all grouped outputs.
     Measure the marker overhead with reuse disabled as a control.
145. [x] On independent samples of the compressed columns, measure
     how often consecutive Snappy commands use the same distance and
     how often a later copy needs bytes just written by its predecessor.
     Include the proportion of overlapping speculative 64-byte ranges
     and the stores required by the logical lengths. Compare the first
     and last shards and include numeric controls. Use these counts
     and the two instruction-order tests before choosing a decoder
     experiment. Never assume an offset or repeated byte sequence.
146. [x] Separate the secondary prefetch from favorable conditions
     during the complete lists. Compare with a reader that replaces
     exactly one instruction with a no-op at the same address. Include
     v47 and an identical copy, plus DuckDB. Run all 18 queries with
     a new engine order after each round of the same query. Reverse
     both the query and reader order. Report all six queries that
     reach changes and the other twelve, then split by the four
     that actually issue a prefetch. Repeat the original complete
     passes and the different-column list independently.
147. [x] In the 18-query complete lists, compare timings when the
     trial ran before v47 and when it ran after v47. Show guest CPU
     and I/O alongside wall time. Split the same six changed and
     twelve unchanged queries using the untimed controls, and check
     all three ratios to DuckDB and counts at 2×. Report the original
     observations unchanged. Include identical binaries and an
     independent repeat before attributing any difference to order.
148. [x] Pool the installed v47 series from complete matched lists
     to estimate distance to the objective without selecting the
     fastest run. Compare each query's share of the time gap, the
     number of individual passes reaching 2× and the range across
     studies. Keep the two sets separate. Count v47 exactly once
     per pass even for the identical reader copy. Calculate the
     percentage reduction at the median full-pass ratio in the
     dashboard and verify it from the original microseconds.
149. [ ] Determine both Snappy command lengths before choosing the
     width of their stores. Use one branch for the two commands.
     Try 16 and 32 bytes per copy, falling back to the existing
     64 bytes if either length exceeds 16 or 31 respectively. The
     immediate comparison can encode 31. Include a control that
     always uses full width after loading the second tag. Verify
     every length pair, dependencies within a pair, overlaps,
     four-byte copies, invalid offsets and short buffers. Prove
     that the tests catch a skipped tail, then compare byte and
     numeric columns and the full DuckDB reports in both orders.
150. [x] Check whether process launch can plausibly account for the
     fresh session's 490 ms median gain. Use the same 18 argument
     lists without executing queries. Time immediate process exit,
     request transfer and acknowledgement, then transfer plus a
     short-lived child with the usual per-request cleanup. Verify
     every frame and the behavior of malformed requests. Keep these
     costs separate from DuckDB query results. Include a real
     small-input comparison for the full request and response path.
151. [x] Isolate the minimum 32-byte scalar record from the
     admission accounting needed by shorter records. The single
     length word gained on full Q6 in both orders. Dense records
     helped mainly on large generated keys. Compare the length word
     alone, first-presence publication with the same minimum stride,
     and publication with dense records. Retain the identical query
     sets from the first layout test, including larger-than-16-byte
     groups and unaffected controls. Include different fields and
     the crossover with small scalar sets.
152. [x] Test the scalar presence bit together with direct offsets,
     the compact index and prefetch. A queued group and a scalar
     distinct both use a nonzero X16. Check which operation gets
     the first count, force a lost exclusive on each newly published
     key, and test the complete row destinations. Measure each
     addition against the previous combination and v47 on grouped,
     scalar and unrelated reads in both directions.
153. [ ] Try loading both Snappy payloads before storing the first
     result. A second copy may read the first output. Require its
     distance to cover both logical lengths before moving its load.
     On failure, finish the first transfer and resume the ordinary
     decoder at the second tag. Compare the original reader, stricter
     distance check alone and reordered loads. Verify every boundary,
     including invalid and wide offsets, short guards and cases where
     speculative lanes overlap. Compare byte and numeric columns.
154. [ ] Test two independent accumulators in the byte-key hash. The
     [profile](benchmarks/results/goal/combined48-direct-index-next-profile.md)
     placed 19% of distinct original URL samples there. Keep the
     existing multiplications, exact comparison, and full input span.
     Separate changes to control flow from changes to the hash.
     Check distribution on structured keys and all byte positions,
     dictionary and PLAIN equality, partitioned results, all lengths
     through the maximum, and deliberately colliding inputs. Include
     short and long real and generated queries against DuckDB.
155. [x] Show the pooled v47 comparison next to the latest release
     panels. Cross-check its counts, speedups and remaining cuts
     directly from each raw pass. Compare repeating one query at a
     time with running all 18. Quantify elapsed time, guest reads
     and CPU separately. Keep the complete sequences intact and
     distinguish between observed differences and their causes.
156. [x] Within one study, run each query twice in succession on
     the same engine before moving to the next query. Keep the
     original 18, both directions and all six engine orders. Compare
     the first query after a switch and its immediate repeat, including
     guest reads and CPU. Charge both calls to the actual measured
     pass and keep this experiment separate from the original lists.
     Use identical v47 controls and a separate comparison with the
     smaller index, direct offsets and prefetch.
157. [x] Repeat all 14 different queries with the same five
     executables as the 18-query prefetch crossover. Across two
     complete-list experiments, the trial lost on distinct titles
     in each direction. The identical-reader control also lost.
     Check the one-instruction effect, the two unchanged copies
     and other fields within the same rounds. Use the same timer,
     answer checks and engine ordering as the original crossover.
158. [x] Isolate the append store in grouped DISTINCT. In the
     combined reader, 22.7% of the samples for Q9 were on that
     instruction, including interruptions after a page fault. Keep
     the partition sizes, record widths, checks and replay policy
     unchanged. Compare a hot fall-through layout, a non-temporal
     pair store and a store prefetch bounded to the current 4 KiB
     allocation. Verify alignment, wrap and page tails, concurrent
     reservations, partial pages, full partitions and fallback before
     comparing wall time, faults and CPU on independent inputs.
159. [x] Repeat the 18 complete queries with only DuckDB and one
     reader at a time. Use v47, the combined reader twice, and v47
     again. Run both query directions and balance which engine runs
     first. Record the effect of immediately repeating the same
     engine at the turn between lists. Show all results alongside
     the three-engine tests, with their independent controls and raw
     resource counters. Audit the recorded output and totals before
     judging whether 2× holds outside the three-way comparisons.
160. [ ] On structured byte keys, check how often many values go
     to one starting slot. In the [two-byte sweep](benchmarks/results/goal/lanes48-buckets.md)
     4,096 distinct values can land in only 128 slots. Compare
     folding all 64 product bits into the initial index for long
     strings with the current mixing. Leave short keys unchanged.
     Vary positions, widths, ordering and decoders. Confirm complete
     equality checks, collisions and replay before timed trials on
     long keys, common short keys, real phrases and other fields.
161. [x] Put repeated experimental readers alongside the installed
     control in the dashboard. For each candidate repeated on both
     workloads, pool only its matched rounds with v47 and DuckDB.
     Keep the full v47 series as the default and list single studies
     in the detail view. Verify totals, remaining time, order and
     agreement with raw microseconds on desktop and phone screens.
162. [x] Measure the impact of the immediately preceding engine in
     balanced three-engine passes. Pair the two orders and check the
     transition across rounds from the first warmup. Compare v47 and
     the trial after DuckDB and after the other ZeroLang reader.
     Include a byte-identical control. Track guest reads, CPU and
     wall times for both the changed and unchanged subsets. Keep the
     original scores intact.
163. [x] Estimate how much of a byte arena could be saved by
     sharing repeated prefixes or suffixes across different keys.
     Compare one preceding distinct key and a best case where
     every earlier key is available. Charge for references and
     alignment. Use multiple columns from independent shards.
     Require a material budget before changing any record format.
164. [ ] Check hardware byte hashing for long keys. In the combined
     reader, hashing takes about 19% of the sampled CPU for distinct
     original URLs. Compare two independent hardware checksum lanes
     against a scalar control with the same dispatch. Use the Linux
     feature bit to select the path, verify the fallback and the
     shared and private worker cases. Preserve the original length
     bound and the full byte comparison for matching tags. Measure
     all byte positions, repeated blocks, empty inputs, short keys,
     long real strings, collisions, rank and distinct partitions.
165. [ ] Check the exact group pointer and signed measure before
     touching any shared counters on all-defined composite pages.
     A hit can update a private count directly. Check both words,
     keep NULLs distinct, flush each page and take the original
     shared path on a conflict. Isolate the cost of increasing the
     cell stride. Compare repeated keys, high cardinality, sparse
     inputs, alternating measures, mixed pages, both worker modes
     and the complete set of other queries.
166. [x] Time worker completion on the last eight shards. Two of
     them each have less than 9 MB of PLAIN original URL payload,
     and two others over 99 MB. Compare file-first and row-group
     scheduling on the full set of other queries. Record opens,
     unused worker time and the largest groups, with input order
     reversed independently of query order. Check full timings
     against DuckDB before deciding whether to split work further.
167. [x] Try lending selected Snappy V1 PLAIN pages of a large
     scalar byte DISTINCT chunk to idle workers. Keep ID pages and
     V2 with the owner, reuse the existing cursor and limits and
     require a separate guarded scratch area in the shared address
     space. Sum only the first-presence transitions made by each
     helper, once, after checking its exit. Force repeated values,
     failure, small tails, NULLs, mixed pages, alternate predicates
     and both schedules. Reject the idea if the cost on uniform
     workloads offsets the gain on skewed ones.

168. [x] Let idle workers produce the row offsets for byte groups on
     large V1 PLAIN pages. Restrict this to a single predicate on
     the group key followed by grouped DISTINCT or composite counts.
     Keep the measure pass on the owner after all children have
     exited successfully. Verify offset indexing, shared memory
     lifetime, mixed encodings, missing rows, awkward page boundaries,
     failed launches and exact groups before testing both workloads.
     Compare idle time against useful work done by actual helpers.
169. [ ] Compare multiple-register transfers on the decoder's two
     interior Snappy commands. Vary only the store, both transfers
     and finally the store's pointer update. Keep the 129 input and
     128 output byte guards, 64-byte width and scalar exceptions.
     Check every command length pair and inject incomplete writes.
     Test unrelated inputs and uncompressed controls in both orders.
170. [ ] Isolate copying byte keys from faulting in new record pages.
     On the combined reader, test two 16-byte vectors at a time, in
     both directions and with the non-temporal store hint. Retain
     short keys, exact bounds and release publication. Check forced
     collisions, missing final writes, 1 MiB keys and independent
     fields. Compare instructions interrupted inside the copy with
     interruptions at the padding write across profiles.
171. [x] Measure whether the changing-query reader benefits from
     reclaimable record pages. Compare Linux MADV_FREE with fresh
     memory and retained key pages in balanced complete lists. Count
     setup, cleanup and exit. Test immediate discard, rejected hints,
     the terminal error path, changing input at the same path and
     process-level reclaimable memory. Keep persistent processes
     separate from CLI release measurements.
172. [x] Measure the other 14 queries with only one ZeroLang
     reader and DuckDB per campaign. Mirror the main 18-query
     standalone study with 32 passes per reader, both query orders,
     balanced seats and two independent studies apiece. Retain
     separate DuckDB timings for each reader and compare against
     the matched-list results before deciding what transfers.
173. [x] Run both official local panels a third time on v47.
     The high host load coincided with a core summed ratio of
     1.68× in the second campaign versus 2.51× in the first.
     Report all three, include every measured pair and recompute
     query medians from raw values before forming either aggregate.
     Do not average campaign ratios or omit busy periods. Preserve
     the release comparisons, full-pass studies and unrelated
     14-query checks separately.
174. [x] Recheck parallel scaling with the combined candidate.
     Compare four, six and eight workers on the eight-CPU guest.
     Keep the eight-thread DuckDB reference and also report each
     engine at matched thread counts. Check the requested number
     of successful launches in separate binaries. Cover one file,
     both sides of each threshold, both schedulers, damaged files,
     skew and repeated paths. Separate elapsed time from total CPU,
     blocked time and read volume. Never select a width by field
     name or count a change to the DuckDB budget as a gain.
175. [x] Measure one idle worker per large scalar DISTINCT chunk
     together with the direct offsets, smaller reducer and optional
     secondary prefetch. Compare all four combinations against
     DuckDB in balanced positions. Keep unrelated shapes in the
     controls. Cross-check exact results, both schedules, one MiB
     keys, mixed and corrupt pages, reducer limits and a fresh
     alternate pass before considering a release. The other fields
     justified comparing up to three workers at the same threshold
     as well. Recheck both in the combined reader on the same fields.
     Run whole lists on the strongest repeatable change.
176. [x] After the host settles, repeat the 64 standalone passes
     for the other 14 queries. Leave the high-load data intact.
     Display both series and the load range for each direction.
     Compare the two sets of per-query times and count the passes
     reaching 2× without using a slower DuckDB run to rate either
     reader in the other campaign.
177. [ ] Reduce work per byte on long keys with a vector hash.
     Evaluate two parallel 16-byte accumulators, covering every
     byte and retaining the exact comparison. Test independent
     thresholds against the original hash, verify mixed pages,
     structured byte positions, repeated blocks, short and long
     tails, and partitioned output before timing. Check the worst
     occupancy and collision chains before attributing a benefit
     to a lower instruction count. Preserve the small-key path.
178. [x] Estimate the space saved by deferring long PLAIN key
     storage for scalar DISTINCT. For each exact nonempty key,
     compare a full stored record with an optimistic 32-byte
     reference that can be used only while a single page owns all
     copies. Revisit the first page if another page needs the key.
     Measure re-decode volume in both directions, using exact byte
     identity, real shards, alternate fields and explicit lengths.
     Include mixed encodings and cross-check exact cardinality.
     Do not trade exactness for a small chance of a hash collision.
179. [x] Identify temporary allocations that are reused across
     different queries. Inspect residency of the workers' 656 MiB
     private mappings after every worker has exited, before release.
     Keep the snapshot outside the timed runs and verify the same
     results against DuckDB. Check whether a bounded set of ranges
     could cover enough first writes to matter, accounting for
     worker forks whose private mappings disappear at exit.
180. [ ] Test whether combining the two vector halves separately
     prevents the observed loss of distinct hash values on some
     structured keys. Compare repeated words, varied byte positions
     and long overlapping tails. Keep exact answers, slot distribution
     and throughputs as three separate tests.
181. [x] Test whether a worker that uses a separate address space
     changes the cost of the next write to an idle record workspace.
     Compare the same intervening count in serial and parallel,
     include another shared-address-space query and no intervening
     work. Check address-space inheritance, faults in waited-for
     processes, advice failures and exact output before timing.
     Preserve ordinary inheritance whenever the workspace is in use.
182. [x] Audit historical page fault counters after two impossible
     deltas. Preserve answers and elapsed time. Show separately which
     counter comparisons remain usable. On new measurements retry
     incomplete snapshots outside the timer. Check that the retry
     cannot rerun a query or modify an elapsed time.
183. [x] Evaluate a narrower use of delayed byte storage for top K.
     Withhold just the first occurrence per bucket, keep the other
     counts exact and compare the upper bound of each group with
     the current Kth count. A missing occurrence raises any one
     result by at most one. Revisit candidates that could reach the
     cutoff, compare all relevant bytes and handle ties explicitly.
     Model singletons, deliberate collisions and flat distributions.
     Compare necessary page reads and storage to the current method
     before considering any reader change. Keep scalar DISTINCT
     separate because its output needs every omitted value.
184. [x] Try reusing a bounded part of the private decoder scratch
     in a changing-query coordinator. Cover the first 1 or 4 MiB
     at offsets 32, 160 and 288 MiB in at most eight scratch
     mappings. Keep counters, group references, rankings, masks
     and all other bytes fresh between requests. Compare discarding
     the entire mapping with the original unmap. Check poison,
     failure, repeated query shapes, stale bytes at both ends,
     independent clones and all lifetime limits. Inspect retained RSS
     and count process faults before measuring whole-list gains.
185. [x] Measure direct PLAIN offsets, compact pair indexes and the
     additional prefetch in the changing-query reader. Cross them
     with excluding or inheriting idle memory, holding the number of
     advice calls fixed. Use both full lists and both seat orders.
     Report CLI and persistent process results separately. Check the
     executable paths, changing schemas, bad inputs, collision cases
     and a forced restore failure before considering a longer run.
186. [x] Test whether an exact top K can omit one observation per
     bucket without storing a physical page locator. Keep K+1 exact
     candidates. Certify only if no winner could have lost a row
     and the extra candidate plus one is strictly below the Kth count.
     Require that count to exceed one even if fewer groups survived.
     Otherwise retry a full query before any output. Model worst-case
     ties, sparse and flat data, all-long keys, minimum lengths, extra
     memory, unhelpful retries and any repeated decoding. Check
     independent columns and order sensitivity before coding a reader.
     Keep the existing scalar DISTINCT and partitioned modes separate.
187. [x] Measure complete workloads with two long-lived connections.
     Keep one reader and one DuckDB open together for a direction,
     with one warmup per engine. Alternate which list starts first,
     reverse the list and first seat, and keep every answer and pass.
     Report launch, warmup and close separately for both engines.
     Include per-process memory and guest read volume. Check a reader
     that releases its memory, then test the best supported combination
     on the same 18 and other 14. Keep the CLI goal and results intact.
188. [x] Repeat the full 18-query idle-memory study after the host
     load spike in block six of the forward run. Keep both orders,
     report the loaded original and the independent repeat, and
     compare both with per-query and whole-session measurements.
189. [x] After choosing a CLI reader, record its executable digest
     before comparing the other 14 queries on two further inputs.
     Use adjacent shards 61–68 and spaced shards 5, 16, 27, 38, 49,
     60, 71, 82. Neither sample contains shards 92–99. Both are
     part of the existing full ClickBench data. Change only the file
     lists. Recheck the DuckDB answers, including exact membership
     above the cutoff and all valid ties at the boundary, on both
     schedules. Compare v47, the selected reader and DuckDB over
     12 complete passes per direction and sample. Keep all results
     separate. Do not use these data to choose the tested reader.
190. [x] Repeat the one-helper comparison on the other columns.
     Its reverse order reached 124.50 one-minute Mac load with
     more than 4 GiB of swap-outs. Keep every result. Compare the
     same readers and both directions after the host recovers.
191. [x] Test reuse of the grouped DISTINCT producer log in a
     single-client session. The Q9 producer writes about 339 MiB per
     call. It currently gets fresh, zero-filled pages every time.
     Keep group counters fresh. Clear each reserved block before the
     first write, including all possible padding. Prove that a
     poisoned previous request cannot change results or leave a
     stale pointer. Check full and partial blocks, shared fallback,
     every schedule, late errors, allocation and cleanup failures.
     Include the additional memory in both mixed workloads. Compare
     fresh allocation, forced discard and retained log pages.
192. [x] Bound the value of keeping long keys if another row in
     the current page has the same length. Use one immutable
     decision per bucket. This can protect frequent keys that
     prevented the earlier top K proof. Also model collisions in a
     smaller scratch array. Certify the count of every winner and
     the whole tie at the boundary. Compare the resulting retry
     cost with the previous unconditional model on all the same
     samples. Only investigate execution if the benefit is broad.
193. [x] Cross scalar page helpers with reusable key memory and
     the direct group offsets in a changing-query session. The
     combined cost of first writes and copying may be different
     after a previous request has already touched most pages.
     Compare one and up to three helpers to the same session with
     helpers disabled. Prove a helper contributed on both schedules,
     repeat the same request interleaved with a different operation,
     and reject late failures before acknowledgment. Keep the same
     workload order and memory accounting as the other sessions.
194. [x] Repeat the complete comparisons for one helper plus direct
     group offsets, compact reducer and overflow prefetch. The first
     24 passes on each workload changed substantially with order.
     Retain both directions and all active and inactive queries.
     Pool each workload independently. Favor the simpler build
     without an extra worker if its gain is equally repeatable.
195. [x] Compare the two CLI candidates directly on complete passes.
     The earlier three-engine studies measured each against v47 on
     different runs, while the four-reader study repeated one query
     at a time. Place the same grouping changes with and without the
     scalar helper alongside DuckDB in the same timed rotation.
     Report the helped queries, the rest, and the whole lists. Keep
     these runs out of the v47 and release summaries.
196. [x] Check whether pressure on the Mac coincides with changes
     in the measured speedup of the unchanged v47 control. Keep
     every complete order. Within each workload and direction, split
     the orders by median one-minute load, then separately by swap-out
     rate. Show order medians, absolute engine times, guest reads and
     individual passes at 2×. Include both halves in the headline and
     avoid attributing host-wide activity to an app or an engine.
197. [x] Make the session result reproducible on the small checked-in
     Parquet example. Show one trusted caller switching between a
     numeric filter, string filter, grouped distinct and the first
     query again. Verify reply boundaries and the reader digest.
     Keep the transport outside the reader. This smoke test only
     checks usability and output, never performance.
198. [x] Freeze a long-lived reader alongside the CLI before reading
     either new shard sample. Repeat the other 14 queries on those
     same new inputs with both processes kept open. Verify file hashes
     and cardinalities against the CLI campaign, independently check
     winners at and above ties, audit the two complete directions and
     keep this result separate from the original connected studies.
     Do not tune on either sample.
199. [x] Pool the repeated two-pass sessions using the command line
     from each matched experiment. Include the loaded run, its
     repeat and every order. Compare reuse alone and combined
     grouping on their common runs. Keep other studies of reuse
     alone in a separate summary. Track per-pass and per-session
     results, peak resident memory and sensitivity to dropping one
     study. [Pooled results](benchmarks/results/goal/session-pool48.md).
     At consolidation, stop the planned additional comparisons with
     grouping and helpers. The final open-process check covers page
     release and plain record reuse. The latter was fixed for the
     extra files before looking at their results.

## Previous grouping decision

[Grouping profiles and decision](benchmarks/results/rank/README.md) · [Timings and counters](benchmarks/results/rank/tables.md)

Keep v32 and file scheduling on the persistent Apple guest. A compact
bank with 16 nearby probes gained 1.11× on Q37 and 1.17× on Q38 in the
repeat. It lost 14 of 16 full Q6 pairs. Further fixed-size tuning risks
overfitting. DuckDB still leads the original reports.

1. [x] Separate parent ranking from worker service time, count probes,
   check page faults and compare scheduling on original and projected files.
2. [x] Compare hash mixing, fingerprints, bank size and overflow distance.
   Check all groups under both schedules and force long collision chains.
3. [x] P0 Break down the slowest worker by page and phase. Count decoded
   dictionary entries versus referenced entries and selected PLAIN values.
   Measure possible savings before implementing a different schedule.
4. [x] P1 If most time is in a few large pages or chunks, test smaller
   tasks with explicit mask boundaries and dictionary ownership. Check
   for duplicate decoding. Retain Q6 at both scales, dense URLs, sparse
   1,024-key grouping and the original reports as independent controls.
5. [ ] P2 Repeat viable improvements on Docker and on bare-metal Linux
   ARM64 when available. The 2× goal remains open.

## Previous decoder decision

[Apple and Docker v32 study](benchmarks/results/arm-scan/README.md) · [Timings](benchmarks/results/arm-scan/tables.md) · [Profiles](benchmarks/results/arm-scan/profile.md)

Keep v32 on the persistent Apple guest and use unmodified DuckDB 2.0.1.
The eight-shard Title and URL count medians fell from 134.13 to 99.80 ms
and 56.71 to 50.18 ms. The original Q37 and Q38 still favor DuckDB.
Paired gains were small and the separate Q37 deployment check was slower.

1. [x] Profile v31 workers on 37 workloads, including the original files.
2. [x] Compare hashing, equality, page population and Snappy changes.
   Keep only the guarded BYTE_ARRAY decoder and update packed-code checks.
3. [x] Cross-check Apple and Docker. Compare all groups under both schedules.
4. [x] Measure v32 parent ranking time, worker imbalance, lookup probes and
   memory faults separately. Start with the high-cardinality controls and
   full Q37/Q38. Keep the 1,024-key slowdown visible in later comparisons.
5. [ ] Repeat on bare-metal Linux ARM64 when available. Keep the 2× target
   tied to original reads and diverse holdouts.

## Previous VM decision

[Persistent VM](benchmarks/vm/README.md) · [DuckDB attribution](benchmarks/results/vm/README.md) · [Timings](benchmarks/results/vm/tables.md)

Use the persistent Apple guest for repeated performance work on this Mac.
Keep the stock DuckDB CLI and v31 as the reference pair. The original
100-shard Q37 and Q38 took 121.06 / 59.54 and 55.98 / 34.96 ms
(ZeroLang / DuckDB). The second run after restart narrowed both margins.
The 2× ZeroLang goal remains open.

1. [x] Stage the complete ClickBench inputs on persistent ext4, verify
   all files after restart and run both engines against the original layout.
2. [x] Check CPU, scheduling, contention, copying, allocation, faults and
   file reads. Isolate the paired ARM64 vector loads in an independent
   replay of DuckDB's Snappy decoder. Keep both query binaries unchanged.
3. [x] Profile ZeroLang v31 on the Apple guest with full Q37/Q38. Separate
   page selection, Snappy expansion, hashing and group lookup. Compare
   matched uncompressed controls, dense and sparse keys before changing code.
4. [x] Recheck promising improvements on Docker. Bare-metal follow-up
   remains in the active priorities.

## Previous runtime decision

[Four configurations](benchmarks/results/runtimes/README.md) · [Measurements](benchmarks/results/runtimes/tables.md) · [Reproduction](benchmarks/results/runtimes/METHOD.md)

Prefer a persistent Apple guest with Linux-local inputs for repeated Mac
benchmarks. Keep Docker for individual invocations and historical controls.
The same eight parallel cases gave ZeroLang a 1.12× lead over DuckDB on
Docker local and DuckDB a 1.13× lead on Apple local. The fresh-container
URL count favored Docker at 339 vs 1,291 ms. Keep runtime, storage, worker
schedule and guest lifetime explicit. Recheck close results on both
runtimes. Use bare-metal Linux ARM64 before making CPU affinity decisions.

## Previous reader decision

[Writer compatibility](benchmarks/results/writers/README.md) · [String study](benchmarks/results/decode/README.md) · [All 100 shards](benchmarks/results/writers/reports-full.csv) · [Validation](benchmarks/results/writers/validation.log)

Keep v31. It accepts the 14 controlled footer variants that v30 rejected.
Across six original ClickBench cases, the paired control-to-reader
ratios ranged from 0.98 to 1.02. Q37 and Q38 still trail DuckDB at
114.22 vs 107.02 ms and 65.70 vs 62.62 ms. Both complete group sets match.

Use file scheduling on the original 100 shards and row groups on the four
projected files. With the latter, Snappy URL and Title counts beat DuckDB on Docker
and trail it on Apple local. Dense grouping still loses. Keep the conditional-select Snappy decoder
experimental. It helped Title counts, had little effect on Q37/Q38 and
regressed on the bind-mounted taxi projection. Track the Linux volume and
Mac bind mount separately. The broad read replacement and 2× goals remain open.

### Next work in order

1. Establish exact reference results and cutoff ties for ranked OFFSET,
   starting with Q39. Check how deep the offset is relative to the number
   of distinct groups before extending the bounded ranking algorithm.
2. Profile the probe sequence and equality reads at high cardinality.
   Test against 1,024 keys, 500,000 keys, broad URL and Title filters
   and both original reports. Keep the previous bucket-size regression
   as a control. Avoid selecting a strategy from the column name.
3. Rerun Q14 with independent disk and cache telemetry. Keep single-file
   scaling, nested Boolean expressions and additional writer types on
   the backlog. Track unsupported inputs separately from hardening.

## Previous masked grouping decision

[Filtered grouping](benchmarks/results/filtered-groups/README.md) · [Matched readings](benchmarks/results/filtered-groups/tables.md) · [Worker profiles](benchmarks/results/filtered-groups/after.md) · [Validation](benchmarks/results/filtered-groups/validation.log)

Retain worker-local combining for masked byte counts and the smaller
record layout. Use file scheduling on the 100-shard page-view reports.
On 42 paired runs Q37 reached 112.25 ms vs 103.14 ms for DuckDB and
Q38 reached 59.45 ms vs 57.41 ms. Gains over the contemporaneous v29
reader were 1.04× and 1.02×. On dense selections with 1,024 keys the
file-scheduled gains were 1.84–3.64× over v29. Sparse cases sometimes
lost up to 5%. Live key bytes fell 22.7% and 30.0% on the two reports.
The broad read replacement and 2× goals remain open.

## Previous predicate chain decision

[ClickBench Q37/Q38](benchmarks/results/predicates/README.md) · [All groups](benchmarks/results/predicates/groups.csv) · [Validation](benchmarks/results/predicates/validation.log)

Keep repeated AND/OR prefixes in the positional reader and share exact
byte frequencies for independent filters. Both reports matched every group
and the ordered top ten over all 99,997,497 rows. Across three sessions
and 21 timed pairs, Q37 took 146.45 ms against DuckDB's 118.29 ms and
Q38 took 72.02 ms against 64.86 ms. The 2× target remains open.
Count-only runs favored ZeroLang. The advantage disappeared with grouping.

## Previous adaptive ranking and pruning decision

[Adaptive top-K and pruning](benchmarks/results/buckets/README.md) · [Paired results](benchmarks/results/buckets/tables.md) · [Validation](benchmarks/results/buckets/final.log)

Keep `*a` opt-in for high-cardinality byte frequency ranking. Q34
completed in two scans without disk writes. The [final run](benchmarks/results/buckets/final-full.csv)
took 9.055 s against 24.880 s for DuckDB, a 2.43× paired median with
substantial variation across three rounds. The first scan bounds each
key's frequency by its bucket total. The next counts exact candidate
keys. Return only a proven top K, otherwise retry all eight partitions.
The full input needed 32 MiB of counters plus 4.81 MB of reserved candidate
records, excluding slot arrays and worker memory. DuckDB still wins all
four smaller grouping controls. Avoid a general speed claim.

The initial disk design would have written at least 9.44 GB for one
URL per row, including length, before any reread. Defer disk writes
until a workload needs all groups, has a flat distribution or exhausts
all eight partitions. Retain failure without output for those cases.

Support small integer annotations, including the original UINT16
EventDate. Apply signed min/max pruning to compound predicates on
either side of AND. The wide range fell from 100.26 to 19.22 ms in
the paired control. Keep evaluating NULL as possible and bypass
independent rejection for cross-column OR.

## Previous floating-point filters and composite ranking decision

[Float and grouping study](benchmarks/results/numeric/README.md) · [Paired timings](benchmarks/results/numeric/tables.md) · [Checks](benchmarks/results/numeric/validation.log)

Keep FLOAT measures, independent floating-point predicates and the single
decode for a simple comparison on its own measure. The final taxi rerun
achieved 1.10–1.57× DuckDB 2.0.1 on paired medians. One of 16 standalone
medians favored DuckDB. The 2× goal remains open.

Keep exact composite frequency ranking for one byte key and one signed
integer. The Q14 profile pointed to byte lookup and equality ahead of
hash computation. Packing the length beside each offset improved 100-shard
Q14 and Q15 by 1.15× and 1.56× over the previous reader. The eight-shard
serial Q15 control lost about 9%. DuckDB remains faster on both at scale.
Q34 matched on all 100 shards with eight scans. Repeated decoding is now
the most expensive known capacity workaround.

The priorities at that checkpoint were as follows.

1. Measure the cost of reading and decoding URL once versus eight passes.
   Size a partition stream including lengths, hashes, counts and skew.
   Compare a bounded scratch design with the current read-only path and
   DuckDB before introducing writes. Include cleanup and capacity failures.
2. Extend the single-table filter model toward Q37/Q38. Inventory the
   required date representation, simultaneous predicates, grouping and
   output offsets before changing the CLI. Keep a real page-view baseline.
3. Expand flat metadata field-order compatibility using valid independent
   writer fixtures. Keep hostile input hardening separate. Recheck Q14 on
   a host where cache pressure and disk activity are independently visible.

## Previous DOUBLE and grouped distinct decision

[DOUBLE and grouped distinct study](benchmarks/results/double/README.md) · [Validation](benchmarks/results/double/validation.log) · [Full rerun](benchmarks/results/double/large-final.csv)

Keep compensated DOUBLE aggregates and paired grouped reads. The final
reader beat DuckDB 2.0.1 on all ten taxi shapes and worker counts,
with paired medians of 1.33–1.91×. Keep separate NULL counts and
numeric DOUBLE averages. Integer and DECIMAL averages stay exact.
The scalar skip avoids loading absent values. It helped sparse reads
modestly. Parallel noise was similar in size to the apparent gain.

Use one pass by default for grouped distinct. Two passes recovered the
900,000 long-key case without temporary files. At 100 shards a single
pass won Q11 in both sessions and DuckDB won Q14. Keep Q34 deferred
until there is a stable memory-pressure baseline and a plan for groups
that exceed the pair set even when isolated. A disk-backed design needs
a writable scratch location, bounded cleanup and a separate performance
experiment. The current engine remains read-only.

Next prioritize profiling Q14 on a stable host and measuring how much
time goes to repeated byte hashing, pair probes and paging. Then evaluate
FLOAT measures and floating-point predicates with explicit NaN and
literal parsing rules. Revisit composite keys for Q15 after sizing their
state. Avoid tuning hash widths or thresholds around these two runs.

## Previous shared scan decision

[Shared scan study](benchmarks/results/measures/README.md) · [Paired timings](benchmarks/results/measures/tables.md)

Keep two named scalar measures, independent DECIMAL filters and the
eight-row skip for unselected rows. On eight ClickBench shards the
four eight-worker reads improved by 1.49–2.52× over running two v24
processes and by 1.24–1.78× against DuckDB in paired trials. The only
2× DuckDB win in this release matrix was the small decimal slice.
Use the full SF1 decimal range and tax workloads to judge numeric reads.
On [100 million rows](benchmarks/results/measures/release100.csv), search
took 454 vs 664 ms and URL contains took 3.88 vs 5.06 s. The spread
on URLs was large. Treat the speedup as provisional.

Stop tuning this loop on the current inputs. Whole-page selection helped
only the deliberately clustered layout. The byte reuse candidate gained
5% on full Q6 and lost 6% on an eight-worker repeated-key control.
Keep the simpler exact byte table. Next prioritize reads that cannot run
yet. Start with DOUBLE measures on taxi fares, then grouped multi-measure
reads and a wider writer compatibility matrix. Keep exact decimal output
separate from any floating-point tolerance. Revisit page skipping when a
real workload has many unselected pages within selected groups.

## Previous probe decision

[Distinct probe study](benchmarks/results/probes/README.md) · [Paired trials](benchmarks/results/probes/tables.md)

Keep page-local duplicate checks and the measure tag in each pair slot.
Together they improved 100-shard Q9 by 1.77× over v23 in the paired
comparison. The shuffled low-entropy tag control regressed by 7%.
The final 100-shard reader took 572 vs 520 ms for Q5, 1,200 vs 720 ms
for Q6 and 1,204 vs 693 ms for Q9. The multicore gap remains open.
Retain demand paging. Preparing the first 32 MiB up front was inconsistent.

Offer explicit 2, 4 and 8 pass counts for scalar distinct and filtered
byte frequency top-K. Default to one pass. A 900,000-key workload
with 1 KiB prefixes now fits in two passes. Keep input files immutable.
Before adding more disk traffic, implement single-scan multiple measures
and compare with repeated reads. Prioritize a spill path if a required
query still exhausts partitions or repeated decoding dominates.

## Previous distinct decision

[Distinct counts and contention](benchmarks/results/distinct/README.md) · [Previous Q13 study](benchmarks/results/phrases/README.md)

Keep bounded worker-local combining on large frequency pages. A hot
model key and a high-cardinality search phrase behave very differently.
The retry counts rule out treating every slow phrase query as counter
contention. Measure the page footprint of the hash set, dictionary
lookup and byte copying separately. Retain the original file scheduler
and row-group scheduler. Avoid affinity assumptions on Docker Desktop.

Keep exact global and per-key distinct. The first 4,194,304 slots take
32 MiB. Four misses trigger a wider probe sequence. On eight shards
this reduced sampled parallel Q5 memory from 266 to 78 MiB. The flat set
was competitive on 100 shards. The compact-only control is too small to
serve as the default. Treat noisy large runs as provisional, particularly
when host paging can reverse a comparison.

The [v23 timings](benchmarks/results/distinct/tables.md) put Q5 at
892 vs 597 ms and Q6 at 1,099 vs 671 ms on 100 shards. Both trail
DuckDB. Prioritize memory traffic and probe costs for large grouped
distinct queries, especially Q9 and Q14. Keep the exact long-list
membership filter. Validate multi-measure reads next on original types.

## Previous independent grouping decision

[Independent grouping and two filters](benchmarks/results/columns/README.md) · [Timings](benchmarks/results/columns/tables.md) · [Validation](benchmarks/results/columns/validation.log)

Keep independent signed grouping and two filter expressions. The four-role
query reached 1.97× DuckDB at eight workers. OR was much closer to parity.
Next prioritize low-cardinality string grouping and multiple measures.
For performance, test filtering on a cheap selective column first and
measure how many later chunks can be skipped.

## Previous string decision

[Fixed-size string study](benchmarks/results/string-next/README.md) · [Checks](benchmarks/results/string-next/validation.log)

Keep the bounded Snappy copy loops. Prioritize queries that currently
require falling back to DuckDB. The first target is a string filter,
an independent integer grouping key and a third column for the measure.
Keep comparing the same files, aggregates and worker counts with DuckDB.

## Previous storage decision

[String study](benchmarks/results/strings/README.md) · [Reader timings](benchmarks/results/strings/tables.md) · [Storage timings](benchmarks/results/strings/storage.md)

Keep direct Parquet reads and the bounded Snappy literal optimization.
The current positional reader handles starts_with, in and contains.
On eight million rows DuckDB still wins empty URL equality. Test a narrow
Parquet cache with the ZeroLang reader before building another storage
reader. DuckDB native storage helped repeated reads, with very different
conversion payback across queries.

## Previous selective join decision

[Selective joins and string controls](benchmarks/results/selective/README.md) · [Timings](benchmarks/results/selective/tables.md)

Keep the pre-fork bound on eligible keys. It avoided roughly 128 MiB of
private page commitments on the ten-key control. The reordered measure
loads had mixed results and stay experimental. Move string filtering ahead
of more numeric join tuning. The URL control is the clearest gap so far.

## Previous build and probe decision

[Build and probe study](benchmarks/results/probe/README.md) · [Results](benchmarks/results/probe/tables.md) · [Validation](benchmarks/results/probe/checks.log)

Keep 16-byte dimension slots, scaled private probes and best-effort
writable page preparation on large builds. At 131,072 random keys both
queries now take about 35 ms with eight workers. The page request can
commit 16 MiB per worker even on selective queries. Verify selectivity
before applying this strategy elsewhere. Preserve the small-build controls
and investigate the ClickBench slowdown.

## Previous worker reduction

[Worker reduction](benchmarks/results/reduce/README.md) · [Validation](benchmarks/results/reduce/checks.log)

Keep worker-local reduction for both joins. With 131,072 random keys the
eight-worker global median fell from 87.82 to 54.52 ms and grouped from
94.43 to 57.31 ms. DuckDB took 43 and 60 ms. The grouped result is close.
One output per key remains a regression risk. Leave the shared output
hash experiment disabled.

## First join decision

[First join report](benchmarks/results/join/README.md) · [Implementation](engine/join.hex) · [Differential tests](tests/join_fixtures.py)

Use a serial build followed by worker-local fact aggregation. Duplicate dimension rows weight the fact counts
and sum. The build table is shared by inheritance and stays unmodified.
The single-table executable remains v14.

## Previous single-table checkpoint

[Single-table assessment](benchmarks/results/prejoin/README.md) · [Validation](benchmarks/results/prejoin/checks.log) · [Apache inventory](benchmarks/results/prejoin/final.tsv)

Keep v14. The grouped comparison loop improves taxi and ClickBench across
Linux ARM64 and native Apple Silicon. Use whole-file scheduling for normal
lists and expose shared row groups as an option for uneven files. Two
native workloads exceed 2× DuckDB. The target remains open elsewhere.
The simple single-table bar is met on the tested trusted layouts. General
Parquet interoperability and hostile input safety remain open.

## Priority queue

1. [x] **P0 · Independent grouping.** Bind an integer key, filter and
   measure separately. Check sorted results, NULLs, repeated roles,
   uneven page boundaries, multiple shards and both parallel schedulers.
2. [x] **P0 · Two-column filters.** Combine two integer or byte expressions
   with AND or OR. Check four distinct roles, row-group pruning and NULLs.
   [Predicate chains](benchmarks/results/predicates/README.md) now support
   repeated AND/OR prefixes. Verified 1,024 clauses and 64 distinct filter
   columns. Arbitrary expression trees remain open.
3. [x] **P1 · Bounded string grouping.** Compare bytes across
   dictionaries, PLAIN and workers. Check empty, NULL, embedded NUL,
   non-UTF8, concurrent publication and frequency LIMIT after merging.
4. [x] **P1 · Eight-shard Q13.** Remove the duplicate key scan, measure
   allocation and scheduling, compare every group, and test clean rejection
   above capacity. Shared atomic counts passed without partitioning.
   - [x] **Counter contention.** Compare shared and disjoint keys and
     count exclusive-store retries on synthetic and real data.
   - [x] **Exact distinct.** Q5/Q6 across all 100 shards. Compare every
     Q9/Q11/Q14 key on eight shards under file and row-group scheduling.
     Verify NULL, empty string, unused dictionary entries and shared users.
   - [x] **100-shard grouping.** Check the top ten for Q9, Q11, Q13 and
     Q14 on v20 and the [four-probe reader](benchmarks/results/distinct/release-top.log).
     All four returned the requested rows.
   - [x] **Probe budget.** Compare four and sixteen probes on both
     scales. Accept a small Q5 regression on eight shards for lower
     100-shard latency. Record the single-worker memory cost.
   - [x] **CPU and allocation.** Measure probe lengths, faults, CPU time,
     reservations and block refills. Compare repeated and shuffled keys.
   - [x] **Bounded rescans.** Partition scalar distinct and Q13 top-K by
     key, check full-scale answers and demonstrate clean capacity recovery.
   - [x] **Grouped distinct rescans.** Partition same-key byte top-K by
     group, compare two full Q11/Q14 runs and recover the long-key case.
     Compare DuckDB spill with rescans and record sampled peak memory.
   - [x] **Profile and size.** Sample Q14 workers, record cgroup faults
     and pressure, and measure the largest group (23,673 users). Host
     latency still varies. Check Q34 on eight and 100 shards.
   - [x] **Composite ranking.** Match Q15 at both scales. Check signed
     and NULL integer keys, duplicates, byte collisions and LIMIT.
   - [x] **Q34 capacity.** Measure partition stream size, compare pass
     counts, and verify exact two-scan ranking against DuckDB. Force
     proof failure and candidate exhaustion. Keep spill conditional.
   - [x] **Filtered byte counts.** Extend shared frequency ranking beyond
     predicates on the key. Preserve the separate NULL group where required.
   - [x] **Worker contention and record allocation.** Profile masked reads
     on dense, sparse, skewed and high-cardinality cases. Compare both
     schedules, two real filters and every grouped result against DuckDB.
5. **P1 · Measures and types.**
   - [x] **Fixed-point subset.** DuckDB-style DECIMAL on INT32/64, one
     primary whole-number cutoff and one measure. Verify wide sums, scale,
     overflow and NULLs. Compare original TPC-H lineitem types with cents.
   - [x] **Two scalar measures.** Share both predicates, preserve independent
     NULL denominators, wide sums, scales and page boundaries. Test file
     and row-group scheduling and compare with two complete reads.
   - [x] **Fractional filters.** Bind up to 16 cutoffs per side on two
     independent DECIMAL columns. Verify ranges, lists, signed overflow,
     aliases and excess precision. Run a 6,001,215-row lineitem projection.
   - [x] **Date ranges.** Validate INT32 DATE on TPC-H and TIMESTAMP_MICROS
     on NYC taxi with half-open intervals, serial and shared row groups.
   - [x] **DOUBLE measures.** Test fare, tip and distance with NULLs,
     non-finite values, cancellation and a documented accuracy contract.
   - [x] **Grouped measures.** Give group state its own measure descriptors.
     Budget the per-group footprint before generalizing beyond two measures.
   - [x] **Writer compatibility.** Check page CRCs and reordered flat
     fields with identical serialized leaf definitions. Test root label
     changes and drift on unselected columns. Broader metadata order
     changes remain open.
   - [x] **Floating-point predicates and FLOAT.** Define bounded decimal
     input, NaN order, signed zero and infinities. Compare both precisions
     on scalar, paired and grouped reads. Keep any further statistics
     pruning contingent on tests with NaNs and absent bounds.
6. **P2 · Workload-driven tuning.**
   - [x] **Long IN and common prefixes.** Benchmark dictionary and PLAIN
     cases. Retain the rejection table for three or more terms with exact
     byte comparison on potential matches. Repeated-prefix contains is
     still slower than the varied-prefix control on PLAIN data.
   - [x] **Selective scans.** Profile page boundaries after row-group pruning.
     No extra pages were skippable across five real filters. Keep bounded
     mask-word skips, including nullable compact value streams.
   - [x] **Byte reuse control.** Test the last interned record on phrase
     counts and matched PLAIN inputs. Leave it experimental.
     Keep projected caches optional. Defer a native format, broader SQL,
     regex, more joins and cache-domain scheduling until an actual query needs them.

**Release gates throughout.** Preserve static memory checks, isolated damage
tests, grouped and ungrouped controls, skew and nullable runs. Keep 2× as a
per-query goal. Continue to restrict use to trusted files. Before accepting
untrusted inputs, require a separate bounds, resource and isolation review.

## Earlier decision (native lookup)

[Native and Linux study](benchmarks/results/native/README.md) · [Dispatch probe](benchmarks/results/native/probe.log)

Keep v13 unpinned. Direct dictionary filtering repeatedly helped Linux
scans, but the native range results were mixed and grouped fallback
regressed in several tests. Both variants remain in experiments. The Mac
runner is for trusted known files only. Use isolated Linux tests for damage
probes. The 2× goal remains workload-specific.

## Earlier decision (v13)

[Cache and affinity report](benchmarks/results/cache/README.md) · [Validation](benchmarks/results/cache/checks.log)

Keep the compact group references and unpinned scheduling. V13 cut
sampled anonymous memory by 11–17% on the two serial grouping controls.
Full ClickBench grouping improved 1.05× over v12 and reached 1.40×
DuckDB. The strongest paired result was FHV NULL at 1.98× DuckDB.
Simple windowing and pinning do not warrant default execution paths.

## Earlier decision (v12)

[Interleaved report](benchmarks/results/scaling/README.md) · [Build checks](benchmarks/results/scaling/checks.log)

Keep dynamic width and file assignment. The strongest improvement over
v10 was on deliberately skewed shards. The 2× DuckDB target remains open.
The FHV NULL result fell to a paired 1.92× and sparse taxi grouping
lost every round. Further micro-optimizations have mixed results across
files. The [sparse grouping profile](benchmarks/results/scaling/selectivity/profile.log)
put 56.0% of serial samples in row processing and 41.3% in dictionary
and Zstandard decoding.

## Public verification queue

[Report](benchmarks/README.md) · [Build checks](benchmarks/results/scaling/checks.log)
· [CPU samples](benchmarks/results/profile/) · [Memory map](engine/MEMORY.md)

1. [NYC TLC](https://www.nyc.gov/site/tlc/about/tlc-trip-record-data.page).
   All twelve 2024 regular FHV and all twelve 2024 yellow taxi originals
   now run. Eight original yellow files also cover DOUBLE fare, tip and
   distance reads and grouped pairs. Keep
   the fare-in-cents projection to compare with the earlier run.
2. [ClickBench](https://github.com/ClickHouse/ClickBench). Read the
   105-column originals, including signed INT16 annotations and legacy
   dictionary headers. Retain the 8-file comparison and track the full
   100-file partition set as a separate custom workload.
3. [x] [TPC-H lineitem](https://duckdb.org/docs/stable/core_extensions/tpch).
   Generated SF1 and SF10 scaled integer projections and compared balanced
   and skewed partitions of the same rows. See the [manifest](benchmarks/results/prejoin/lineitem.log).
4. [x] [Apache parquet-testing](https://github.com/apache/parquet-testing).
   Classified 110 files, including 23 bad_data cases with isolation and resource
   limits. Keep the [snapshot gate](tests/check_apache.py) for future changes.

Record file hashes and writer metadata. Compare DuckDB and ZeroLang on
identical bytes and verify results before timing. Report original-file
acceptance separately from adapted scan performance.

## Earlier synthetic decision and evidence

[Reader](engine/table.hex) · [Checks](benchmarks/results/table/checks.log)
· [Performance report](benchmarks/README.md) · [Codec runs](benchmarks/results/codecs/)

One table is a list of schema-matched local files. The tested subset is
competitive on balanced shards. At 100M rows across eight files, ZeroLang
versus DuckDB 2.0.1 at eight workers took 56 vs 209 ms uncompressed,
185 vs 618 ms with Snappy and 526 vs 407 ms with Zstandard. The largest
sampled worker-tree RSS was 291 MiB. The 50-group Snappy query took
277 vs 423 ms with scattered nulls and 338 vs 443 ms with clustered nulls.
The single-file Snappy scan exceeded 2× DuckDB's eight-thread time.
Keep the file-level strategy for balanced tables and track this exception.

The earlier reader passed 710 checks including 533 table cases. All
100 truncations rejected. Of 512 byte mutations, 242 rejected and 270
produced output. None crashed or timed out. Byte changes may alter values
or unused fields. This experiment does not certify integrity or safety.

## Previous dictionary decision

[Paired dictionary runs](benchmarks/results/dictionary/) validated 10M and
100M identical logical rows. The original rejection fixture now passes.
At 100M the file shrank 28.4%, but the reader took 346.04 ms versus 223.45 ms
for PLAIN. Dictionary scans currently expand all present IDs into a page
buffer. This is a candidate cost, not an isolated measurement. Keep the
working decoder and prioritize compressed-file coverage next.

## Previous nullable decision

Keep the branch-reduced scalar loops and NEON validity expansion. In the
[paired comparison](benchmarks/results/null_matrix/), the 100M both-nullable
median fell from 623.96 to 426.63 to 242.96 ms. The optimized all-present
control was 151.39 ms. The 1.60× ratio met the proposed 2× goal. All six
both-nullable rounds favored the new reader at each scale. The 100M ID-only
result was noisier (4/6 wins). This round compared single-threaded readers.
The configurable benchmark above uses a different schema.

## Historical baseline before nullable optimization

[Original reader](engine/orders-v1.hex) · [Benchmark method](benchmarks/README.md) ·
[Control](benchmarks/results/orders_control/) · [Nullable](benchmarks/results/orders_nullable/)

Fixed query: `SELECT COUNT(*), SUM(amount) FROM orders WHERE customer_id >= 1000`.
Medians in ms, nine timed runs after warm-up. DuckDB 2.0.1 ran in a persistent
process. ZeroLang timings include process startup. Both files use uncompressed
PLAIN INT64. The nullable variant masks about 10% of IDs and 20% of amounts.

| Rows | Layout | ZeroLang 1 thread | DuckDB 1 thread | DuckDB 10 threads |
|---:|---|---:|---:|---:|
| 10M | All present | 16.28 | 84 | 22 |
| 10M | Nullable | 63.82 | 114 | 24 |
| 100M | All present | 151.08 | 848 | 210 |
| 100M | Nullable | 654.57 | 1,178 | 260 |

At 100M rows the nullable file was 13.4% smaller and ZeroLang took 4.33× as
long. The nullable path expands definition levels and conditionally advances
value pointers. Their individual costs remain unmeasured. The two layouts
also differ in selectivity and file size, and ran sequentially.

## Milestones and gaps

### 0. Native execution and benchmarking

- [x] Verify the count leaf on Apple Silicon and run 100M integers natively.
- [x] Run standalone Linux ARM64 binaries using seekable stdin, mmap and
      binary output. Whole-program verification remains unestablished.
- [x] Benchmark against DuckDB at 10M and 100M with and without nulls.
- [x] Compare all four combinations of ID and amount nulls at 10M and 100M.
- [x] Add matched null rates, clustered and scattered
      masks, 1M rows, and 0%, 1%, 10%, 50% and 100% predicate selectivity.
- [x] Sample single-process peak RSS, anonymous and file-backed memory.
      Use advisory eviction and warm runs. Track single-thread and parallel
      DuckDB separately. Preserve versions, queries, raw runs and failed cases.

### 1. Parquet reader

- [x] Read variable-size V1 PLAIN pages and uneven groups. Decode Compact
      Protocol varints and RLE/bit-packed definition levels for optional INT64.
- [x] Follow chunk offsets and validate the supported DuckDB metadata layout.
      Test relocated chunks, truncation, corrupt metadata and unsupported codecs.
- [x] Replace the fixed root schema prefix with bounded name and field parsing.
      Test omitted root repetition, long names, PyArrow and DuckDB, column
      reordering, extra columns and required fields.
- [x] Remove the fixed flat column count and worker schema-copy limits.
      Test extended lengths, 16,384 fields and late cross-worker drift.
- [x] Handle numeric leaf field IDs after names, key/value lists before
      chunk data offsets, empty V1/V2 pages and required V2 fields.
- [x] Verify optional page checksums and match reordered flat columns by
      complete leaf definition. Preserve the prefix fast path.
- [ ] Generalize remaining leaf and chunk metadata field order assumptions.
- [x] Decode DuckDB INT64 PLAIN_DICTIONARY on both columns, including RLE,
      packed IDs, nulls, dictionary changes and PLAIN fallback across groups.
- [x] Support RLE_DICTIONARY and fallback to PLAIN inside a single chunk.
- [x] Add INT32, Snappy and the sample-file acceptance test.
- [x] Exercise truncated inputs, broken root tags, damaged frames, bad IDs
      and failing shards. Reject known invalid cases without partial output.
- [ ] Establish general safe rejection of hostile inputs.
      Restrict current readers to [documented trusted inputs](README.md).

### 2. Filtered aggregates

- [x] Run fixed one- and two-column COUNT and SUM queries. Preserve independent
      null positions across unequal page boundaries. Distinguish NULL sums from zero.
- [x] Replace fixed column names and predicates with a positional CLI.
- [x] Add six signed comparisons and COUNT(column).
- [x] Add same-column AND, OR, IN, IS NULL, MIN, MAX and exact AVG.
      Preserve SQL semantics for empty and all-null groups.
- [x] Use 128-bit sums in extended and grouped modes. Compact mode rejects signed 64-bit overflow.
- [x] Add compensated binary64 measures, independent grouped pairs and
      cross-worker cancellation regressions.
- [x] Widen FLOAT measures, filter FLOAT and DOUBLE on either side and
      fuse same-column comparisons with scalar aggregates.
- [x] Use signed min/max bounds on either side of AND. Verify inclusive
      and strict ranges, IN, NULLs, OR and reordered columns.
- [x] Add seeded randomized differential tests alongside deterministic fixtures.

### 3. Faster reads

- [x] Profile FHV, yellow taxi and ClickBench. Exercise sparse and dense
      predicates, swapped columns, skew and one-file row-group scheduling.
- [x] Test dynamic file claims and shared group claims. Keep whole-file
      claims across files to avoid repeated footer work.

- [x] Skip negative-only groups in the [single-column reader](engine/scan.hex)
      using exact matching maxima. Bypass validity expansion on all-present
      runs in the orders reader.
- [x] Reduce nullable branches and expand packed levels with ARM NEON.
- [x] Consume packed validity bytes via NEON population count and skip
      RLE expansion for same-column ordinary comparisons. Fuse the scan
      over present values. Two-column queries still use byte masks.
- [x] Project only referenced column payloads in the configurable reader.
- [x] Extend statistics pruning to configurable queries,
      test late materialization, and evaluate parallel scans.
- [x] Evaluate the original targets across representative layouts: at most
      2× DuckDB elapsed time at matched thread counts and under 512 MiB for
      simple scans. The eight-file codec matrix met both. See one-file exception above.

### 4. Grouping

- [x] Start with bounded integer keys, then dictionary keys and general hash
      grouping on the filter column. Support nulls, parallel merge, ascending key order and serial LIMIT.
      Target at most 3× DuckDB elapsed time for low-cardinality grouping.

- [x] Profile grouping and combine single all-present comparisons with
      hash lookup. Test the same reader with file vs row-group claims on
      balanced and skewed TPC-H projections.

### 5. Broader coverage

- [x] Add bytewise string and epoch-microsecond timestamp filters, Data Page V2,
      RLE_DICTIONARY, multi-file scans with schema checks, and a small SQL grammar.
- [x] Add Zstd with DuckDB and PyArrow fixtures and [explicit limits](README.md).
      Windows, writes and transactions remain out of scope.

### 6. Filtered integer joins

- [x] One dimension file, sharded fact files and separate key predicates.
- [x] Duplicate multiplicity, NULL exclusion, exact wide sums, empty and
      all-null results, checked count products and late shard failure.
- [x] Shared read-only build state, private fact groups, serial execution,
      file claims and row-group claims. Sample memory across workers.
- [x] Compare nine workloads with DuckDB using the same Parquet files.
- [x] Vary build size, access order, skew and join hit rate.
- [x] [Sweep fact-key predicate selectivity](benchmarks/results/sql-join-profile/sampled/)
      at fixed unfiltered join coverage, holding each dimension constant.
- [x] Group by an independent signed integer dimension attribute, including NULL.
- [x] Bind the same plans from SQL and keep the positional interface.
- [x] Check uniform multiplicities and unique attribute maps with
      missing keys, signed endpoints and many-to-one assignments.
- [x] Eliminate parent fact-key merges and compare against original and DuckDB.
- [x] Check duplicate keys, colliding probes, union limits and output cardinality.
- [x] Isolate serial build costs from probe costs and measure worker CPU.
- [x] Validate signed sparse keys, wrapped collisions and failed page hints.
- [x] Reduce selective-query memory and compare broad-probe throughput.
- [x] Test reordered aggregate loads and retain the existing loop.
- [ ] Revisit broad predicates with few actual hits and scattered sparse keys.

### 7. String filtering in priority order

- [x] Validate current bytewise comparisons against DuckDB on five original
      ClickBench columns, one and eight shards. See the [baseline](benchmarks/results/selective/README.md).
- [x] Profile URL and Title equality and inequality. The Snappy tag and
      copy loops dominated the sampled time. Validate a bounded vector
      literal copy against identical PLAIN rows with and without compression.
- [x] Extend tests for NULL versus empty, short and long strings, UTF-8,
      overlapping matches, PLAIN, dictionary fallback, V1/V2 and codecs.
- [x] Add starts_with, string in and literal contains for integer aggregates
      across files. Verify DuckDB answers and time one and eight shards.
- [x] Compare one and eight workers on the same eight shards and sample
      worker PCs for URL filters. Compare empty and nonempty selections.
- [ ] Isolate dictionary cardinality. Check large IN
      lists, long shared prefixes, bytes/s and memory before specializing.
- [x] Count and group raw byte keys. Support parallel frequency LIMIT.
- [x] Evaluate composite keys on Q15 and eight-pass URL ranking on Q34.
- [x] Verify UINT16 day numbers, multi-term pruning and the DuckDB
      Q37/Q38 baseline on all 100 original shards.
- [x] Handle reordered footer fields in supported flat schemas and chunks.
      Compare all row IDs and nullable measures with both reference readers.
- [x] Separate Snappy cost from lookup, selection and worker scheduling.
      Retain the matched compressed and uncompressed controls.
- [x] Execute Q37/Q38 end to end with five predicate columns.
      Keep regex, collation and string joins separate.

### 8. Repeated reads and native storage

- [x] Compare DuckDB 2.0.1 on original files, a checkpointed six-column
      database and two projected Parquet layouts. Record load cost, storage
      size, compression, query latency and approximate break-even.
- [x] Compare projected Parquet in ZeroLang first. Verify the current
      reader accepts each chosen writer layout and track refresh cost.
- [ ] Revisit cold reads and incremental refresh if a deployment needs a cache.
- [ ] If repeated hot projections justify it, prototype a rebuildable
      read-only cache with validity bitmaps, offsets and byte buffers for
      strings, optional dictionary IDs and per-block statistics. Include
      source identity and a format version. Validate offsets and staleness.
- [ ] Reconsider direct .duckdb support only for an interoperability need.
      Scope a specific version, checkpoint state, catalog, block chains and
      compression coverage first. No native format reader is implemented.

## Iteration log

| Date | Finding and evidence | Decision |
|---|---|---|
| 2026-12-21 | [Native scan](benchmarks/README.md) moved the execution loop into a standalone ELF. | Keep external languages in test tooling only. |
| 2026-12-21 | [Footer tests](benchmarks/check.sh) validated relocated pages and the zero boundary for pruning. | Use metadata offsets and conservative statistics checks. |
| 2026-12-21 | [Orders tests](benchmarks/orders.sh) produced 12 ID pages and 7 amount pages for the same rows. | Align by logical row and validate COUNT(amount) independently. |
| 2026-12-21 | [Orders fixtures](benchmarks/results/orders/resident.log) selected PLAIN_DICTIONARY even with compression disabled. | Track encoding separately from compression. Keep dictionary rejection coverage until decoding works. |
| 2026-12-21 | [Nullable comparison](benchmarks/results/orders_nullable/) exposed a 4.33× slowdown at 100M rows. | Move null handling ahead of dictionary decoding. Keep both layouts in future performance comparisons. |
| 2026-12-21 | [Paired matrix](benchmarks/README.md) and [edge tests](benchmarks/results/null_matrix/checks.log) met the 2× nullable target with exact results. | Keep NEON and scalar tails. Move dictionaries to first priority. Track direct packed consumption separately. |
| 2026-12-21 | [Dictionary tests](benchmarks/results/dictionary/runs.log) passed including a PLAIN final chunk and invalid IDs. The smaller file took longer to scan. | Keep the decoder, track scratch and lookup costs, move to Snappy. |
| 2026-12-21 | [Named query tests](tests/query_fixtures.py) passed 168/168 including required columns, Snappy, projection and all comparisons. | Keep the positional interface and preserve fixed readers for regression comparisons. |
| 2026-12-21 | [100M wide scans](benchmarks/results/query/) matched all three outputs. Snappy saved 38% of file bytes and increased elapsed time 3.98×. | Isolate decoding cost and memory use next. |
| 2026-12-21 | [Shard sweep](benchmarks/results/table/) measured file-backed RSS dominating anonymous scratch. | Discard completed file spans and split work by file. |
| 2026-12-21 | [Selectivity sweep](benchmarks/results/advanced/) exposed a large 0% penalty. | Prune with signed statistics, including strict endpoint comparisons. Skip empty selections before reading measures. |
| 2026-12-21 | [Writer fixtures](tests/table_fixtures.py) exposed progressively widening dictionary ID widths in PyArrow. | Check individual IDs and accept PLAIN fallback, V2 and optional metadata tails. |
| 2026-12-21 | [Parallel results](benchmarks/results/parallel/) favored eight workers on eight and 64 shards, with no speedup on one file. | Keep parallelism explicit. Track intra-file splitting separately. |
| 2026-12-21 | A parallel NULL group lost half its rows because placeholder bytes differed across workers. | Merge by NULL slot identity. Add parallel grouped cases and retain the corrected rerun. |
| 2026-12-21 | [Strict boundary](benchmarks/results/final/) reduced the no-match scattered 100M scan from 345 to 1.02 ms. | Preserve equality tests at both range endpoints. |
| 2026-12-21 | [Initial Zstandard run](benchmarks/results/failed-v6/) hit a Huffman workspace overlap missed by small files. | Separate literal storage, add a full-width regression and rerun all codecs. |
| 2026-12-21 | [Codec sweep](benchmarks/results/codecs/) found Zstandard smallest and slowest in ZeroLang. | Assess the actual codec mix before extending the engine to joins. |
| 2026-12-21 | [Regression suite](benchmarks/results/table/checks.log) covered packed tails, long schema names and damaged inputs. | Keep the trusted-input boundary and document the remaining parser limits. |
| 2026-12-21 | [Packed layout audit](tests/check_layout.py) detected three intersections with the historical literal range. | Check decoder bases, capacities and frame bounds before every table suite. |
| 2026-12-21 | The original FHV writer stored nonzero compact column offsets. | Parse the field, test malformed offsets, and keep the real shards in the public suite. |
| 2026-12-21 | [Real scans](benchmarks/results/public/) lost to DuckDB on all original FHV cases. The adapted yellow taxi shards also exposed nullability drift. | Prioritize timestamp cost and original-file compatibility before joins. |
| 2026-12-21 | [SIGPROF sampling](benchmarks/results/profile/) put 61.5% of original timestamp samples in Huffman decoding. | Interleave four streams, bound every refill and profile the remaining sequence work. |
| 2026-12-21 | [Wide input tests](tests/table_fixtures.py) now cover up to 119 fields, empty dictionaries, 1–17 bit IDs and SIMD tails. | Keep the one-byte leaf descriptors and test the bound against the next frame slot. |
| 2026-12-21 | [Single-file trials](benchmarks/results/real/) exposed the whole-file scheduling bottleneck. | Distribute groups by ordinal for a single input. Keep all-worker validation and exact result comparisons. |
| 2026-12-21 | [Original FHV](benchmarks/results/real/) improved 2.09–2.91× over v8 in parallel. Only NULL reached 2× DuckDB (18.93 vs 40 ms). Yellow grouping trailed (82.95 vs 73 ms). | Keep the 2× goal per query and measure scheduling imbalance on yellow. |
| 2026-12-21 | [All 100 original ClickBench shards](benchmarks/results/click100/) matched DuckDB on 99,997,497 rows. Parallel scan took 145.65 vs 161 ms and grouped took 203.03 vs 255 ms. | Retain both custom workloads as full-scale checks before joins. |
| 2026-12-21 | [Dynamic descriptors](engine/MEMORY.md) passed 16,384 DuckDB columns and 4,096 mixed PyArrow columns. The parallel schema-copy slot was a second limit. | Parse the first schema once, inherit it and check every byte before reuse. |
| 2026-12-21 | [Scheduling runs](benchmarks/results/scaling/) showed a penalty when workers repeatedly parsed all footers. Whole-file claims gave 1.75× over v10 on skew. | Share groups for a single file and claim whole paths otherwise. |
| 2026-12-21 | [Alternating engine order](benchmarks/results/scaling/interleaved.csv) showed no median 2× result across 17 cases. The full ClickBench ratios were 1.15× and 1.40×. | Keep the 2× target per workload. Measure intermediate writes, avoid dataset-specific paths and defer joins. |
| 2026-12-21 | [Cache audit](engine/MEMORY.md) found the queue and worker zero in one host cache line. | Move the cursor to 128 and enforce offsets at build time. |
| 2026-12-21 | [Group references](benchmarks/results/cache/README.md) now need four bytes per row. V13 saved about 400 MB of logical writes across 100 ClickBench files. | Keep the compact layout. Do not equate logical stores with memory bandwidth. |
| 2026-12-21 | The [first probe](benchmarks/results/cache/split.log) never entered the split. [Cross-run batching](benchmarks/results/cache/cache-window.csv) had mixed results. | Keep both as experiments. Test eliminating expansion rather than moving its boundary. |
| 2026-12-21 | Pinned workers lost 32 of 42 [equal-pool trials](benchmarks/results/cache/cache-eight.csv). Guest cache domains conflict with host topology. | Keep worker placement unpinned and defer physical cache grouping to suitable hardware. |
| 2026-12-21 | [Native Apple Silicon](benchmarks/results/native/paired.csv) matched DuckDB on 11 workloads at one and eight workers. Darwin declined the affinity hint. | Keep native scans for cross-checks. Physical cache-domain pinning remains untested. |
| 2026-12-21 | [Direct lookup](benchmarks/results/native/linux-repeat.csv) saved work on Linux scans. The [probe](benchmarks/results/native/probe.log) caught an unintended 16-bit fallback in the fixture. | Keep lookup experimental and require path checks alongside SQL comparisons. |
| 2026-12-21 | [V14 grouping](benchmarks/results/prejoin/final.csv) won all 28 Linux taxi grouping rounds against v13. Native full ClickBench grouping took 108 ms against DuckDB at 149 ms. | Keep the fast loop and checked collision path. |
| 2026-12-21 | [Shared row groups](benchmarks/results/prejoin/claims.csv) won 14/14 skewed SF10 rounds but lost 12/14 balanced rounds. | Expose caret modes and keep ordinary lists on file claims. |
| 2026-12-21 | [Apache coverage](benchmarks/results/prejoin/final.tsv) doubled from two matches to four. Both empty-page versions work. No unexpected exits. | Limit claims to tested layouts. Stop at join design. |
| 2026-12-21 | [Filtered inner joins](benchmarks/results/join/README.md) aggregate by key before applying duplicate counts. A 70,000 × 70,000 hot key produced an exact 4.9 billion pair result. | Keep the aggregate-only path. Test larger dimensions before extending payloads. |
| 2026-12-21 | [Large build sweep](benchmarks/results/join-scale/tables.md) showed 63.4% of parent samples in worker merge at 131,072 random keys. | Measure merge reduction next. Key order affects both engines, hardware miss counts remain unavailable. |
| 2026-12-21 | [Independent dimension grouping](engine/join-by.hex) passed 177 cases including conflicting duplicate attributes, NULLs and limits. | Keep the scalar reader unchanged. Offer grouped output via --by. |
| 2026-12-21 | [Worker reduction](benchmarks/results/reduce/README.md) removed the scalar key merge, previously 163 of 257 parent samples. The new run recorded zero of 72 there. | Keep private output hashes. Revisit high output cardinality and profile the serial build. |
| 2026-12-21 | [Compact builds and probes](benchmarks/results/probe/README.md) cut the random global query from 56.61 to 35.09 ms and grouped from 53.57 to 35.08 ms. All 396 checks passed. | Keep the compact hash and early page preparation. Investigate selective memory cost and the measure loop next. |
| 2026-12-21 | [Selective memory and string baseline](benchmarks/results/selective/README.md) showed lower selective PSS and 129.93 vs 79 ms on eight-shard URL equality. | Keep the eligibility check. Prioritize a controlled URL profile and prefix filtering next. |
| 2026-12-21 | [String filters and storage](benchmarks/results/strings/README.md) reduced eight-shard URL equality from 115.70 to 98.55 ms. Native DuckDB repaid six-column import in about 85 title scans or 781 model membership scans. | Ship all three byte predicates. Test projected Parquet as a cache before new storage formats. |
| 2026-12-21 | [Fixed eight-shard string study](benchmarks/results/string-next/README.md) cut URL equality from 106.11 to 95.84 ms with eight workers. DuckDB took 78 ms. Snappy accounted for 87% of equality samples, while comparison took 52% for contains. | Keep bounded long copies and original files. Implement independent grouping next. Test block substring search in the next string pass. |
| 2026-12-21 | [Independent grouping and compound reads](benchmarks/results/columns/README.md) matched ordered DuckDB CSV at one and eight workers. Four distinct columns took 111.73 vs 219.06 ms at eight workers. OR took 26.29 vs 29.80 ms. | Keep a single selection mask. Test string grouping next and prioritize cheap selective predicates before expensive byte scans. |
| 2026-12-21 | [ClickBench reads](benchmarks/results/click-reads/README.md) matched filtered counts and frequency rankings. Q13 took 23.85 vs 12.39 ms serially on one shard. Eight shards exceeded key capacity. | Track full-scale counts, keep model and phrase controls, and investigate duplicate decoding and bounded high-cardinality reduction before widening the join path. |
| 2026-12-21 | [Q13](benchmarks/results/phrases/README.md) matched all 725,147 groups. Serial took 281 vs 344 ms. Eight workers took 148 ms by file and 95 ms by row group vs 83 ms for DuckDB. | Keep block allocation and short ranking. Profile contention with controlled skew before adding worker-local copies. |
| 2026-12-21 | [Counter retries](benchmarks/results/distinct/retries.csv) fell from 2,606,156 to 4,665 on shared hot keys and from 36,046 to 35,314 on phrases. | Combine counts within large pages. Measure hash probes and decoding separately for phrases. |
| 2026-12-21 | [Exact sets](benchmarks/results/distinct/bank-check.log) matched 17,630,976 users and 6,019,103 phrases on 100 shards. Every regional, model and phrase group matched on eight shards. | Keep the bounded exact set and record its limits. No approximation on exhaustion. |
| 2026-12-21 | [Full-scale grouped trials](benchmarks/results/distinct/tables.md) matched all four top tens. Q9 took 4.46 vs 0.81 s and Q14 took 6.62 vs 1.84 s under variable memory pressure. | Measure pair insertion and page faults before changing ranking. Keep finite capacity explicit. |
| 2026-12-21 | [Original DECIMAL slice](benchmarks/results/distinct/shipped-decimal.csv) matched 31,308 selected lineitems and 1,758,341,929.33 total. Median latency was 1.93 vs 4.00 ms. | Keep fixed-point output. This slice does not establish performance on a full TPC-H query. |
| 2026-12-21 | [64-term IN](benchmarks/results/distinct/short-columnsMembership.csv) fell from 363 to 74 ms on eight million phrases. DuckDB took 124 ms. The PLAIN common-prefix control improved up to 43.30× over v21. | Mix the final bytes before rejection and always compare possible matches exactly. Keep short lists on the linear path. |
| 2026-12-21 | [Four probes](benchmarks/results/distinct/four-columnsDistinct100.csv) improved Q5 and Q6 by 1.24× and 1.53× versus sixteen on 100 shards. Q5 on eight shards regressed by 8–12% in paired throughput. | Keep four for scale. Recheck time and memory together on a stable host before further tuning. |
| 2026-12-21 | [Date windows](benchmarks/results/distinct/release-columnsDates.csv) matched 8,773 TPC-H lineitems and 680,034 NYC taxi trips. Pre-epoch and NULL cases passed. | Use signed epoch days for INT32 DATE and keep timestamps in microseconds. Reject date measures. |
| 2026-12-21 | [Worker probes](benchmarks/results/probes/tables.md#baseline-worker-profile) showed 72.18% of Q9 lookups reached the larger table at full scale. Pair tags and repeated-value checks improved Q9 by 1.77× over v23. | Keep both, track shuffled data and avoid mandatory page preparation. |
| 2026-12-21 | [Partitioned counts](benchmarks/results/probes/large.log) matched Q5, Q6 and Q13 across 100 shards. Two passes handled 900,000 long keys after one pass rejected. On eight shards Q13 rose from 164 to 217 ms. | Use explicit 2, 4 or 8 passes when needed. Keep one pass as default. Disk spill and grouped distinct partitions remain open. |
| 2026-12-21 | [Shared scans](benchmarks/results/measures/release.csv) on eight shards took 135 vs 250 ms on URL contains and 22 vs 40 ms on numeric filtering with eight workers. Both measures matched DuckDB in full. | Keep the second scalar measure. Grouping still uses the same descriptor slot. |
| 2026-12-21 | [Exact ranges](benchmarks/results/measures/ranges.csv) selected 546,449 SF1 lineitems with a discount range and a tax cutoff. Four original DECIMAL columns took 33 vs 37 ms with eight workers. | Keep per-literal scaling at bind time. Reject excess scale explicitly. |
| 2026-12-21 | [Page walk](benchmarks/results/measures/pages.csv) found 0 of 170 remaining pages skippable on real filters and 448 of 480 with clustered synthetic hits. [Mask skips](benchmarks/results/measures/mask.csv) improved rare serial taxi reads 1.22× over the pre-skip build but lost 4% on the dense parallel control. | Retain the eight-row optimization. Avoid adding a page decoder shortcut based only on synthetic ordering. |
| 2026-12-21 | [Last byte record](benchmarks/results/measures/phrases100.csv) improved paired Q6 by 5% at scale, with mixed [controls](benchmarks/results/measures/reuse.csv). | Keep the experiment separate. Avoid specializing for empty search phrases. |
| 2026-12-21 | [DOUBLE taxi results](benchmarks/results/double/mask.csv) reached 1.45–1.91× DuckDB with eight workers. A compensated sum recovered a lost unit across workers. | Keep separate arithmetic for DOUBLE and exact decimals. No consistent 2× result. |
| 2026-12-21 | [Apache controls](benchmarks/results/double/oracle.csv) showed DuckDB 2.0.1 returning zero rows instead of 5,120 with IS NOT NULL pushdown on two V1 files. | Materialize the projection for this correctness suite. Keep ordinary optimization in performance trials. |
| 2026-12-21 | [Two passes](benchmarks/results/double/capacity.log) recovered a 900,000-key query. [DuckDB spill](benchmarks/results/double/spill.csv) completed eight-shard Q14 in 165 ms at 160 MB. [Full timings](benchmarks/results/double/large-final.csv) varied substantially. | Keep rescans explicit. Prioritize Q14 profiling under controlled memory pressure before introducing external spill. |
| 2026-12-21 | [Worker samples](benchmarks/results/numeric/profile.md) charged 26.2% of Q14 to byte lookup and equality, 2.7% to byte hashing. Cgroup memory stalls were zero despite variable latency. | Store length with the offset and keep exact comparison. Leave host paging attribution open. |
| 2026-12-21 | [Filter fusion](benchmarks/results/numeric/fused.csv) improved serial same-column DOUBLE 1.98× over two passes. The [release](benchmarks/results/numeric/release.csv) reached 1.10–1.57× DuckDB in 16 paired taxi trials. | Keep one decode where NULL semantics allow it. Use the general ordering path for NaN cutoffs. |
| 2026-12-21 | [Q15](benchmarks/results/numeric/tag-pairs.csv) matched at two scales. Length tags improved 100-shard Q15 1.56× and [Q14](benchmarks/results/numeric/tag100.csv) 1.15× while losing 9% on small serial Q15. | Keep the fixed-size tag and nullable composite counts. DuckDB still wins both full-scale queries. |
| 2026-12-21 | [Q34](benchmarks/results/numeric/url-full.csv) matched over 18,342,019 keys in eight passes. One run took 60.76 s versus 26.55 s for DuckDB. | Model the cost of partitioning decoded records once before adding disk spill. |
| 2026-12-21 | [Q34 diagnostics](benchmarks/results/buckets/audit.csv) found a cutoff of 1,525 and 4.81 MB of candidate reservations. A [capacity retry](benchmarks/results/buckets/capacity.csv) and a collision retry both recovered exact results. | Keep opt-in certified top-K. Defer the 9.44 GB partition stream. |
| 2026-12-21 | [Eight-shard controls](benchmarks/results/buckets/small.csv) improved 1.06–1.46× against single-pass grouping. DuckDB won all four. | Retain one-pass and explicit partition modes. Avoid dataset-specific dispatch. |
| 2026-12-21 | [Compound pruning](benchmarks/results/buckets/prune.csv) improved the wider date and counter filter 5.22× over the previous reader and 2.08× over DuckDB. [Q37/Q38 sizing](benchmarks/results/buckets/pageviews.log) found 298,787 URL groups and 42,155 Title groups. | Prioritize filtered shared byte counts before five-column AND. Validate both complete reports against the stored answers. |
| 2026-12-21 | [Predicate chains and shared byte counts](benchmarks/results/predicates/README.md) matched all 298,787 URL groups and 42,155 Title groups. Final-key fusion improved the paired controls 1.30–1.33×. Skipping rejected PLAIN keys added 1.28–1.34×. | Keep both optimizations. Preserve X8 during byte decoding, since COUNT alone missed a SUM regression. Profile grouped reads next. |
| 2026-12-21 | [Worker samples](benchmarks/results/filtered-groups/profile.md) showed 64.8% in shared increments for the dense hot key but 2.3% for Q37. [After combining](benchmarks/results/filtered-groups/after.md) the hot share was 4.0%. [Full comparisons](benchmarks/results/filtered-groups/groups.csv) matched every key under both schedules. | Retain the private counter cache and smaller records. Keep the original hash and probe range. Shift the next compatibility pass to valid writer layouts. |
| 2026-12-21 | [Footer variants](benchmarks/results/writers/variants.csv) all matched. The [Apache snapshot](benchmarks/results/writers/apache.tsv) stayed at six matches. | Keep the private normalization path. Expand unsupported types separately. |
| 2026-12-21 | [Matched inputs](benchmarks/results/decode/README.md) reversed the apparent compression advantage after staging in Linux. The [copy experiment](benchmarks/results/decode/experiment.md) helped Title but lost 14 of 21 taxi pairs on the bind mount. | Keep the previous decoder. Profile high-cardinality lookup separately from codec work. |
| 2026-12-21 | [Runtime comparison](benchmarks/results/runtimes/README.md) showed that a persistent Apple guest improved ZeroLang 1.17× and DuckDB 1.48× on Linux-local files. | Prefer Apple for repeated Mac performance measurements and retain Docker for fresh-container commands. |
| 2026-12-21 | [Persistent VM study](benchmarks/results/vm/README.md) verified all 260 files after restart. Splitting paired vector loads closed 95.7–99.4% of the isolated Snappy replay gap. | Keep Apple-local as the repeated baseline. Profile v31 on the original files and measure grouping separately. |
| 2026-12-22 | [v32](benchmarks/results/arm-scan/README.md) improved eight-shard Title and URL counts in 16/18 and 17/18 Apple pairs. The original 340,942 groups matched DuckDB under both schedules. | Keep the byte-array loop. Retain v31 grouping and measure parent time and key access next. |
| 2026-12-22 | [Grouping](benchmarks/results/rank/README.md) found only four eligible row groups across 100 files. The compact index increased full Q6 extra probes from 0.47 to 3.02 per lookup. | Keep v32. Profile the busiest worker before testing finer scheduling. |
| 2026-12-22 | [Page work](benchmarks/results/goal/page-profile.md) showed that the busiest worker classified an entire unused dictionary. [Compact four-byte slots](benchmarks/results/goal/half.csv) held capacity constant and avoided the small-bank penalty on Q6. | Share eligible pages using spare worker capacity. Delay dictionary classification and validate every byte equality. |
| 2026-12-22 | [Encoded IDs](benchmarks/results/goal/id-rows.csv) showed 97.8M repeated values in Q2/Q8. Scalar histograms hurt packed counts. [Vector lookups](benchmarks/results/goal/mask-fixed.csv) recovered those losses. Four SF10 files padded by at least a full extra group on a vector boundary. | Keep histograms for grouped counts and direct masks for filters. Advance across validated padding. |
| 2026-12-22 | [v33 on Apple](benchmarks/results/goal/mask-panel.csv) reached 1.54× DuckDB over 14 workloads, 10 wins and two above 2×. [Docker](benchmarks/results/goal/v33-docker.csv) confirmed the large grouping gains. | Keep the suite fixed. The largest remaining gaps include Q5, Q6, Q13, string scans and measure aggregation. |
| 2026-12-22 | [Vector sums](benchmarks/results/goal/sum-vectors.csv) won 27/27 comparisons with v33. Low halves accumulate unsigned, high halves signed. [String windows](benchmarks/results/goal/find.csv) reduced Q21 search time. | Keep exact 128-bit carry propagation. Scalar suffix checks still handle overlap. Retest first-position matches. |
| 2026-12-22 | [Page tables](benchmarks/results/goal/set-vm-cost.csv) cut Q5 minor faults from about 749k to 159k. [Grouped keys](benchmarks/results/goal/key-vm.csv) did not see a consistent benefit. | Only single-pass scalar distinct workers with independent stacks and scratch share the address space. Keep the checked parent barrier. |
| 2026-12-22 | [Paired Snappy](benchmarks/results/goal/sn-two.csv) helped byte scans. [v34 candidate](benchmarks/results/goal/two-panel.md) reached 1.87× DuckDB, 12 wins and four above 2×. Summed latency improved 1.36×. [Expanded tests](benchmarks/results/goal/v34-workers-final-validation.log) passed. | Target expensive phrase sets and decompression before recertifying. [Reduced strides](benchmarks/results/goal/key-slots.csv) did little and [batching](benchmarks/results/goal/key-window.csv) had mixed results. |
| 2026-12-22 | [Short numeric pairs](benchmarks/results/goal/sn-numeric-repeat.csv) improved filtered measures. [Direct PLAIN counts](benchmarks/results/goal/plain-run.csv) reduced Q21 work. [Counting repeated IDs](benchmarks/results/goal/byte-ids.csv) brought model counts from 2.36 to 0.95 ms and ranking from 4.23 to 1.32 ms. | Retain exact generic fallbacks for nulls, wide matches, partial pages and mixed encodings. |
| 2026-12-22 | [Guest I/O](benchmarks/results/goal/hint-files-stats.csv) showed 3.32 GB of reads on Q2 with a cold guest file cache. File-relative advice brought this to 6.62 MB. Q21 fell from 7.90 to 2.63 GB. | Keep the local hint. Keep cache eviction out of the engine. Separate host and guest cache claims. |
| 2026-12-22 | [v35 vs v32](benchmarks/results/goal/fused-first.md) reached 2.25× DuckDB. [Direct comparison](benchmarks/results/goal/v35-combined.md) reached 2.09× with six queries above 2×. [Expanded checks](benchmarks/results/goal/fused35-validation.log) passed. | Keep a second direct run independent of v32 read-ahead. Q6 and Q13 remain behind DuckDB. |
| 2026-12-22 | [CPU sampling](benchmarks/results/goal/v35-profile.md) put 41% of Q6 and Q13 in byte lookups. [32-byte records](benchmarks/results/goal/key-room.csv) lost all nine sparse runs. [Reverse word order](benchmarks/results/goal/key-scale.csv) improved URL, Title and Referer controls but lost five of six full nonempty phrase set pairs. | Set aside the smaller floor. Test avoiding redundant lookup and counter work, retain sparse and alternate-column controls. |
| 2026-12-22 | The old guest wall clock sometimes went backward. A [monotonic clock](benchmarks/results/goal/clock.log) measured 42 µs per pair. [Repeating the file test](benchmarks/results/goal/file-advice.md) gave 48 of 48 wins for range advice. | Use the same external monotonic clock for both engines. Leave old raw trials identifiable. |
| 2026-12-22 | [Integrated string lookups](benchmarks/results/goal/strings-anchor.md) improved full Q6 and Q13 in all ten paired comparisons with v35. Both schedules agreed on [6,019,102 Q13 groups](benchmarks/results/goal/v36-keys.csv). A [smaller index](benchmarks/results/goal/bank-fold.csv) helped sparse Q37 and Q38 but hurt dense controls. | Keep the original index. [v36](benchmarks/results/goal/v36-panel.md) reached 2.23× on the fixed 14 by geometric mean, 1.77× by summed medians. Repeat without the v32 control. |
| 2026-12-22 | Two single loads per 32 bytes accelerated the projected URL and Title counts by 4.33× and 4.04× on [Docker](benchmarks/results/goal/sn-transfers-control.md), with [mixed results on Apple](benchmarks/results/goal/sn-transfers.md). | Test shorter transfers and compare full columns before choosing a portable variant. |
| 2026-12-22 | [Command counts](benchmarks/results/goal/sn-commands.csv) showed most transfers fit in 16 bytes. Shortening based on command length slowed Title and URL. The [64-byte split loads](benchmarks/results/goal/sn-width.md) retained full Q21 speed on Apple in the repeat. | Use split loads across runtimes. Keep the existing guarded transfer size and distance checks. |
| 2026-12-22 | [Q5 resource counters](benchmarks/results/goal/ids-shape-cost.csv) showed about 33k minor faults at eight shards and 129k at sixteen. [CAS and prefetch variants](benchmarks/results/goal/ids-atomic.csv) did little. [Hash partitioning](benchmarks/results/goal/ids-fitting.md) reached 109 vs 329 ms on full Q5. | Keep 64 partitions, stagger log starts and give each partition a single owner after the scan barrier. |
| 2026-12-22 | [PLAIN holdouts](benchmarks/results/goal/ids-classes.md) showed that deferring every key can cost twice as much on repeating values. [Sampling and bounded probes](benchmarks/results/goal/ids-probe-bound.md) preserved unique-key gains and reduced work on long collision chains. | Use a small sample to select an exact strategy. Replay through the shared set when full. Leave skew and exact-fill cases in tests. |
| 2026-12-22 | [Complete dictionaries](benchmarks/results/goal/ids-coverage.md) sped up distinct quantity and discount 4.52× and 7.12× over v36. [Row groups](benchmarks/results/goal/group-schedule.md) helped eight-shard Q6/Q13, slowed full Q5 and Q13. | Validate remaining IDs in vectors. Preserve the selected schedule. Both schedules can use separate guarded stacks and a shared address space. |
| 2026-12-22 | The [first integrated build](benchmarks/results/goal/combined37-validation.log) rejected two mixed-encoding sharded sets. Deferred input left the uncompressed PLAIN INT64 cursor at the start of its page. [Regression checks](benchmarks/results/goal/v37-validation.log) passed after advancing by the physical byte count. | Add uncompressed PLAIN and nullable variants and check the packed cursor advance. |
| 2026-12-22 | [v37 against v32](benchmarks/results/goal/v37-panel.md) reached 2.34× DuckDB. [Twenty direct rounds](benchmarks/results/goal/v37-direct.md) reached 2.32× on the fixed 14 with all 14 medians ahead, six at 2× or more. Summed medians improved 1.91×. | [CPU sampling](benchmarks/results/goal/v37-profile.md) still puts 40–42% of Q6 and Q13 in byte lookups and 91% of Title in Snappy. Target these next. |
| 2026-12-22 | [Batched slot prefetch](benchmarks/results/goal/byte-prefetch.md) helped alternate string columns and full Q6/Q13. [Short equality](benchmarks/results/goal/byte-short.md) helped small keys. [Doubling the first index](benchmarks/results/goal/byte-middle.md) gained 11–12% on full phrases but increased time 27–39% on Q37/Q38. | Keep 16-key batches, full equality and the original bank size. Set aside [changing short hashes](benchmarks/results/goal/byte-probe.csv), which lost all sparse spread pairs. |
| 2026-12-22 | [Shorter numeric copies](benchmarks/results/goal/sn-eight-fast.md) improved the three SF10 filters 8%. [Two pairs per guard](benchmarks/results/goal/sn-double-eight.md) added little. | Use a single guarded pair of eight-byte transfers. Leave byte-array commands on the separate 64-byte loop. |
| 2026-12-22 | [Row-group sharing](benchmarks/results/goal/work-prefix.md) improved all 13 smaller-scale medians. [Stealing after the file queue empties](benchmarks/results/goal/work-owner.md) helped eight-shard Title 1.40× and both phrase queries over 1.50×. [Combined prototype](benchmarks/results/goal/work-blend.md) reached 2.57× geometric and 2.01× summed. | Use the existing group cursor below eight files. Otherwise reserve the first group for each owner and share unclaimed groups. Verify repeated paths and [late failures](benchmarks/results/goal/v38-balance.log) separately. |
| 2026-12-22 | [v38 direct](benchmarks/results/goal/v38-direct.md) reached 2.55× geometric and 2.14× summed over 20 rounds, with 14 wins and eight cases at 2×. The [CPU profile](benchmarks/results/goal/v38-profile.md) puts 83–87% of URL and Title counts in decompression and 31–35% of Q6 and Q13 in lookup. | Focus on removing work before the decoder and on the remaining byte set costs. |
| 2026-12-22 | [Verified page statistics](benchmarks/results/goal/byte-stats.csv) cover 7,075,886 of 8,000,000 projected URLs as nonempty. [Nine paired rounds](benchmarks/results/goal/stat-wide.md) improved URL 2.66× and Title 1.24× over v38. Other cutoffs ranged from no change to over 10×, including cases where DuckDB pruned most of the work as well. | Use checked V1 PLAIN bounds for scalar comparisons and prefixes, including nullable pages. Keep the original decoder when they cannot determine the count. Use decoded rows for intentionally inconsistent test metadata. |
| 2026-12-22 | [v39 direct](benchmarks/results/goal/v39-direct.md) reached 2.75× geometric and 2.06× summed, with 11 at 2×. [Prefaulting reservations](benchmarks/results/goal/commit-step-cost.csv) did little. [Smaller indexes](benchmarks/results/goal/slot-tiny.md) helped the two filtered reports but doubled the dense synthetic grouping time. [Independent overflow hashing](benchmarks/results/goal/slot-second.md) lost on uniform keys. | Focus on sharing address translations. Keep the 4M front index. |
| 2026-12-22 | [Page helpers](benchmarks/results/goal/helper-vm.md) gained 14–16% on original Q37 and Q38. [Private copies of predicate chains](benchmarks/results/goal/worker-chain.md) brought total gains to 37% and 30%. [Q37 minor faults](benchmarks/results/goal/worker-chain-cost.csv) fell from 63,354 to 24,875. | Keep separate stacks, predicate records and decode scratch. Check [forced fallback and shared workers](benchmarks/results/goal/chain-paths.log), [257 archived clauses](benchmarks/results/goal/chain-mixed-chain.log), complete groups, and late failures. |
| 2026-12-22 | A dictionary-ID page after 188 PLAIN pages was rejected by v39. [V1 and V2 fixtures](tests/mixed_pages.py) now exercise separate string and numeric columns across three codecs. | Keep dictionary availability separate from current page encoding. Reset it on every chunk and preserve the owner's deferred dictionary through page helper waits. |
| 2026-12-22 | [v40 direct](benchmarks/results/goal/v40-direct.md) reached 2.85× geometric and 2.02× summed. Q37 and Q38 reached 2.04× and 2.62×. Regions was 1.98×. Q6 and Q13 were 1.30× and 1.26×. [Larger indexes](benchmarks/results/goal/slot-wide.md) still hurt both reports. | Prioritize the expensive phrase queries. Preserve the full suite and both runtime checks. |
| 2026-12-22 | [Hash tags and shorter collision loops](benchmarks/results/goal/slot-tags.md) improved dense synthetic grouping 15%, but slowed exact URL lookups 9% and full Q6 by 6%. | Keep the existing length tag and full comparison. |
| 2026-12-22 | [v40 cold guest-file checks](benchmarks/results/goal/v40-cold.md) won all eight paired medians. [Disk reads](benchmarks/results/goal/v40-cold-io.md) occurred in 8/8 calls for each engine on each case. Q21 consumed 2.63 vs 4.22 GB and won 3.08×. | Keep the eight original-file cold cases separate. The underlying Mac can cache guest blocks. |
| 2026-12-22 | The first [Docker pass](benchmarks/results/goal/v40-host-diagnostic.log) showed over 615,000 major faults per full Q21. The mounted timing script changed before teardown, causing the shell to fail after the last forward result. | Exclude the entire run from release comparisons. Check the driver hashes before accepting either order. |
| 2026-12-22 | On Apple host files, eight-shard Q5 intermittently returned status 2 starting with v37. [Launch diagnostics](benchmarks/results/goal/reducer.md) found errno 12 on the first private clone after the producer barrier. [Reuse of retired stacks](benchmarks/results/goal/reuse-id.md) took Q5 from 132 to 118 ms vs 358 ms for DuckDB. | v41 reuses scratch and guarded stacks after a successful wait. The parent drains remaining work and merges all original slots after partial startup. [Failure injection](benchmarks/results/goal/set-reuse-reducer.log) and [regressions](benchmarks/results/goal/v41-validation.log) passed. |
| 2026-12-22 | [Apple shared files](benchmarks/results/goal/hints41-apple.md) and [Docker shared files](benchmarks/results/goal/hints41-control.md) strongly favored restoring normal Linux read-ahead for larger columns. On [cold local files](benchmarks/results/goal/hints41-cold-io.md) the same policy read 2.88 GB for Q5 vs 276 MB and 977 MB for Q2 vs 6.62 MB. [Explicit reads](benchmarks/results/goal/hints41-apple-io.md) avoided most faults but cost more CPU. | v42 checks the device only for a larger chunk. A nonzero major keeps sparse file hints, and zero restores ordinary read-ahead. The major is a heuristic. [Apple](benchmarks/results/goal/lazy41-apple.md), [Docker](benchmarks/results/goal/lazy41-control.md), [mixed inputs](benchmarks/results/goal/file-lazy-device.log) and [regression checks](benchmarks/results/goal/v42-validation.log). |
| 2026-12-22 | DuckDB 2.0.1 pushed predicates returned zero on five of six deliberately false maximum fixtures. [The materialized scan](BUGS.md) found 401 on all six. | Keep this as an oracle warning. No upstream defect inferred from damaged data. |
| 2026-12-22 | [v42 direct](benchmarks/results/goal/v42-direct.md) won 14 of 14 paired medians, 11 at 2×. Geometric mean 2.91×, summed medians 2.22×. [Apple with v32](benchmarks/results/goal/v42-apple.md) and [Docker with v32](benchmarks/results/goal/v42-docker.md) reached 2.92× and 2.83×. [Order and rotation audit](benchmarks/results/goal/v42-audit.md). | Installed the [checked binary](benchmarks/results/goal/v42-installed.log) after [all Q13 groups](benchmarks/results/goal/v42-keys.csv), [all Q37 and Q38 groups](benchmarks/results/goal/v42-groups.csv), parser, late failure and collision checks. |
| 2026-12-22 | [Apple host files](benchmarks/results/goal/v42-host.md) reached 2.19× geometric but 1.49× summed. The [eight cold originals](benchmarks/results/goal/v42-cold.md) reached 1.95× geometric and 2.02× summed. | Use guest-local files for the reference, label other storage explicitly. Keep the [original drivers](benchmarks/results/goal/v42-drivers/benchmarks/) for the archived runs. |
| 2026-12-22 | [Parent timestamps](benchmarks/results/goal/v42-phase.md) put ranking at 9.4% for Q13 and 6.6% for Q37. [Worker samples](benchmarks/results/goal/v40-profile.md) on the unchanged string loops put Q6/Q13 lookup around 33%, Snappy around 24% and reservation and copy around 19%. | Start with the worker path. Test the whole distribution before accepting extra setup to save a few milliseconds of serial work. |
| 2026-12-22 | [v43 membership](benchmarks/results/goal/v43-members.md) indexed comma-separated byte values once, checked a length bitmap and compared candidate bytes exactly. A 4,096-value phrase list dropped from 5,385 to 135.66 ms, 3.62× DuckDB. Length collisions and >65,535 entries are tested. Small dictionary inputs can still lose to v42. |
| 2026-12-22 | [Expanded v43](benchmarks/results/goal/v43-audit.md) measured 1.98× geometric, 1.11× summed. Profiles of [grouped distinct and composites](benchmarks/results/goal/pairs-profile.md) attributed 77% of Q9 CPU samples to insertion and lookup. [Wider tables](benchmarks/results/goal/pairs-layout.md) penalized smaller inputs. [Compact records](benchmarks/results/goal/pairs-size.md), [prefetch](benchmarks/results/goal/pairs-batch.md) and [direct storage](benchmarks/results/goal/pairs-direct.md) were inconsistent. |
| 2026-12-22 | [Partitioned pairs](benchmarks/results/goal/pair-partitions.md) improved Q9. Every group [agreed with DuckDB](benchmarks/results/goal/pair-radix-pairs.csv) under both schedules. [Sampling](benchmarks/results/goal/pairs-radix-profile.md) found the shared increment took 42% of Q9 and 83% of a repeated-key case. [Private counters](benchmarks/results/goal/pair-counters.md) improved Q9 another 1.55×, with little benefit on millions of sparse groups. [Reversed controls](benchmarks/results/goal/pair-guard.md) beat v43 on all eight cases. These trials ran under variable load. Recheck retained code in both orders. |
| 2026-12-22 | [v44](benchmarks/results/goal/combined44-pair.md) puts the first composite association inline and partitions exact distinct pairs. Q9, Q11, Q14 and Q15 improved 2.73×, 1.97×, 2.29× and 1.73× over v43. The [expanded panel](benchmarks/results/goal/v44-expanded.md) reached 2.41× geometric and 1.62× summed. Q15 remains close to parity. [Forced fallbacks](benchmarks/results/goal/v44-forced-fanout.log) matched on both schedules and rejected late damage. [Complete grouped outputs](benchmarks/results/goal/v44-pairs.csv) agree at both scales. |
| 2026-12-22 | [Private byte storage](benchmarks/results/goal/gate-bytes.md) helped the independent wide-key tests by 8–18%, with little gain on the larger reports. [Fusing offset writes](benchmarks/results/goal/fused-refs.md) at the expense of prefetching did not pay off. Check worker activation and sample v44 before choosing the next implementation. |
| 2026-12-22 | [v44 CPU samples](benchmarks/results/goal/v44-profile.md) showed the Q11 measure and reference loops at 47%, byte lookup about 30% on Q14/Q15 and a mix of grouping, measure and partition costs on Q9. [Batching zero offsets](benchmarks/results/goal/skip-offsets.md) improved Q11 by 22% but Q14 was inconclusive. [Removing the composite presence marker](benchmarks/results/goal/skip-presence.md) was a small change. [Inline first distinct measure](benchmarks/results/goal/inline-distinct.md) gained 2% on Q14 and lost 7% on wide fanout. [The combination](benchmarks/results/goal/inline-skip.md) repeated the Q11 gain. Keep looking for a way to accelerate sparse offsets alone. Two synthetic cutoffs crossed ties, so measure and verify all 244 and 38 groups for those controls. |
| 2026-12-22 | [Reuse](benchmarks/results/goal/reuse-int.md) accelerated repeated integer keys but lost 8% for shuffled input. [Hoisting distinct checks](benchmarks/results/goal/direct-value.md) saved 8% on Q9. [Combining them](benchmarks/results/goal/paired-int.md) reached 1.69× DuckDB on Q9 while still losing 7% for shuffled keys. [Prefetching reducer slots](benchmarks/results/goal/prefetch-pairs.md) helped Q9 5%. Recheck in a combined build without the repeat-only shortcut. The first run completed ten controls before two unknown ID case names stopped the script. The repeat includes the corrected ID tests. |
| 2026-12-22 | [Queueing lookups](benchmarks/results/goal/queue-probes.md) helped Q14 and Q15 by 12% and 18%. [Reversing](benchmarks/results/goal/queue-reversed.md) gave 21% and −2%. [Direct references with prefetch](benchmarks/results/goal/queue-offsets.md) won all eight Q15 pairs against v44. Write-prefetch [lost on hot keys](benchmarks/results/goal/queue-writes.md). Both readers [matched every group](benchmarks/results/goal/queue-probe-pairs.csv) on Q9, Q11 and Q14 in both schedules. [Late errors and high fanout](benchmarks/results/goal/queue-rows-fanout.log) passed. Use a reverse-order confirmation and keep frequency, sparse and unrelated controls. |
| 2026-12-22 | [Shorter ID windows](benchmarks/results/goal/packed-window.md) lost on Q9. [Hoisted measure checks and sparse batches](benchmarks/results/goal/dense-measure.md) reached 1.86× DuckDB on Q11. [Shared key lookups and measure batches](benchmarks/results/goal/queue-combined.md) improved Q9/Q11/Q14/Q15 by 9/33/46/20% relative to v44 in paired ratios, then [11/39/22/41%](benchmarks/results/goal/queue-combined-rev.md) in reverse. Q13 was inconsistent. [Fusing the references](benchmarks/results/goal/queue-fully-fused-rev.md) had mixed results. [Private pair storage](benchmarks/results/goal/gate-pair.md) lost the four full cases amid heavy host activity. Prefer the smaller queue and existing shared arena. |
| 2026-12-22 | [v45 direct runs under load](benchmarks/results/goal/v45-busy-audit.md) reached 2.88× geometric and 2.01× summed on the core and 2.48× and 1.70× on the expansion. The [Mac load snapshots](benchmarks/results/goal/v45-busy-load.csv) reached 335. The broad summed interval was 1.28–2.11×. Preserve these timings and remeasure separately with host load sampled every five seconds. [v45 validation](benchmarks/results/goal/v45-validation.log) passed all 4,323 table cases. [Complete groups](benchmarks/results/goal/v45-pairs.csv) matched in both schedules. [Six readers](benchmarks/results/goal/candidate46-ties.log) each passed 222 tie and missing-value cases, including the prior inline-distinct experiment. Keep that experiment out given its wide fanout cost. |
| 2026-12-22 | [v45 repeat and prior runs](benchmarks/results/goal/v45-audit.md) reached 2.84× geometric and 1.93× summed on the core, 2.53× and 1.62× on the expansion. All medians favored v45. Q6 split the 16 expansion rounds evenly. [Host load](benchmarks/results/goal/v45-expanded-load.csv) varied substantially. [Samples](benchmarks/results/goal/v45-profile.md) show first-touch cost, probe delays and 43% in the ID path on Q11. Installed the identical packed v45 in the local Apple guest. Keep testing broader inputs under paired rotations. |
| 2026-12-22 | [Compact byte records](benchmarks/results/goal/keys-32.md) cut some dense and full-size costs but slowed spread grouping by over 2×. [Counter alignment trials](benchmarks/results/goal/cache46.csv) restored 33.18 to 13.66 ms by including address bit 5. [Direct tag selection](benchmarks/results/goal/slot-select.md) and [overflow prefetch](benchmarks/results/goal/prefetch-overflow.md) were inconsistent. [Ranking cutoff](benchmarks/results/goal/rank-early.md) saved little on Q13. [Decoding wide IDs](benchmarks/results/goal/new46-wide-id.log) matched 60 queries and rejected 200 damaged inputs per reader. Keep the contention controls and test broader distributions. |
| 2026-12-22 | [Reversed wide IDs and direct dictionary references](benchmarks/results/goal/id-high-revB.md) put Q11 17% and [16%](benchmarks/results/goal/dict-direct-revB.md) ahead of v45. The wide decoder improved Q9 by 5% but Q14 was flat. [Four-probe controls](benchmarks/results/goal/probe-two.md) showed that cutting over earlier can hurt the smaller cases. [Checking the final literal byte](benchmarks/results/goal/find-ends-wide-held.md) reduced repeated-prefix cost. [Both page paths](benchmarks/results/goal/find-all-both.md) brought 53 ms to 4 ms. Add terms with uninformative first and last bytes before selecting a search algorithm. |
| 2026-12-22 | Fixed endpoints [regressed by 12×](benchmarks/results/goal/find-all-learn.md) on new terms. [Reusing the byte that failed](benchmarks/results/goal/find-adapt-learn.md) recovered those losses and improved four repetitive cases 12.7–13×. Two short cases lost about 0.3 ms. [Both implementations and v45](benchmarks/results/goal/learn46-substring.log) passed 520 queries and nine errors each. [Memory layout controls](benchmarks/results/goal/keys-tier-tier.md) suggest that keeping the first few megabytes spread out reduces the loss on wide fanout. [Avoiding exclusive loads](benchmarks/results/goal/keys-peek-tier.md) and [checking additional tag bits](benchmarks/results/goal/keys-fingerprint-tier.md) did not recover it. Check pointer mixing next. |
| 2026-12-22 | [Adaptive substring search](benchmarks/results/goal/find-adapt-steps.md) repeated the win on four hard misses and eight-shard URL probes, but Q21 was flat and two short hits cost 0.2 ms more. [Snappy width selection](benchmarks/results/goal/sn-adaptive-length.md) barely changed the average and lost on Q21. Keep the fixed transfers. The [mixed wide ID](benchmarks/results/goal/mixed46-wide-id.log) and [Snappy command tests](benchmarks/results/goal/width46-snappy.log) now cover 436 and 230 cases per build. [Mixing composite keys](benchmarks/results/goal/keys-mix-mix.md) helped high fanout. Verify probe counts before making a decision. |
| 2026-12-22 | [Producer counters](benchmarks/results/goal/mix-probes.md) identified collisions in composite lookup. Changing the minimum stride from 64 to 32 raised the median overflow count from 12,030 to 28,795 on one high-fanout workload. Mixing the record address brought it down to 2,535. The 64-byte mixed version achieved paired speedups of 1.13× and 1.17× in the [two](benchmarks/results/goal/keys-mix64-varied.md) [orders](benchmarks/results/goal/keys-mix64-variedB.md). Q15 had few overflows under either hash. Keep the larger record and test address mixing in combination. |
| 2026-12-22 | A [new holdout](benchmarks/pair_mix_inputs.py) exposed a [short-key problem](benchmarks/results/goal/hash-widths.csv). Only 13,056 starting slots were used by 100,003 seven-byte keys. A larger multiply selected 98,467. The incomplete mixed46b run overlapped a separate counter experiment and is excluded. In [eight isolated rounds](benchmarks/results/goal/tail-mul-isolated.md), 5,389 ms became 23.95 ms against DuckDB at 27.26 ms. [Full group and distinct checks](benchmarks/results/goal/short-width-check.log) passed all 36 columns and both schedules. Keep these outside the score. |
| 2026-12-22 | Private allocation after a successful shared launch improved 8-shard URL, Title and Referer distinct by 10–12% in [forward order](benchmarks/results/goal/gate-alias-gateA.md) and 10–17% in [reverse](benchmarks/results/goal/gate-alias-gateB.md). The full Q6 and Q13 gains were smaller. [Forced execution and fallback](benchmarks/results/goal/alias-checks.log) covered masked aliases and worker errors. The [rank prototype](benchmarks/results/goal/rank46-ties.log) passed launch and child failure tests. Measure the integration separately. |
| 2026-12-22 | The [byte width matrix](benchmarks/results/goal/tail-mul-holdout.md) repeated the collision slowdown at twelve widths. Reducing the width of the multiply did not fix the [first-touch cost](benchmarks/results/goal/tail-wide-pagemap.md) on three-byte little-endian keys. The front pages used went from 273 to 4,034, costing roughly 3 ms with the [private map](benchmarks/results/goal/tail-private-pagemap.md). Keep the simplest multiply as the provisional baseline and check a way to reduce page spread without recreating the collision problem. |
| 2026-12-22 | The [forward](benchmarks/results/goal/rank-split-testA.md) and [reverse](benchmarks/results/goal/rank-split-testB.md) rank split improved Q13 by 5–7%. Q14 and Q15 were more variable. Extending the [private byte map](benchmarks/results/goal/gate-both-bothB.md) to pairs helped full Q14 6% twice and Q15 9–19% but increased latency on distinct-wide. [Mixed producers](benchmarks/results/goal/both-gate46.log) still matched. Recheck together before retaining either. |
| 2026-12-22 | [Reusing integer groups](benchmarks/results/goal/group-pass-groupB.md) gained 4–6% on Q9 but lost about 5% on shuffled pairs. A direct canonical counter prototype [failed](benchmarks/results/goal/int46-pairs-check.log) by using byte record +24 instead of +8. The [corrected](benchmarks/results/goal/int46b-check.csv) [version](benchmarks/results/goal/counter-cached-intsB.md) and [private log](benchmarks/results/goal/log-private-intsB.md) changed little. Do not adopt those changes. Investigate decoding IDs directly to group offsets and reducing touches to dense logs. |
| 2026-12-22 | The combined byte path reached 2.20× on Q14 [forward](benchmarks/results/goal/gate-keys-mergedA.md) and 2.22× [in reverse](benchmarks/results/goal/gate-keys-mergedB.md). Host pressure increased sharply in the second run and stayed high for the [isolated ranking comparison](benchmarks/results/goal/gate-rank-gateCost.md). Repeat before attributing these gains. [Span checks](benchmarks/results/goal/spans46-full.log) covered 1 MiB keys and partial launches. [Integer mapping](benchmarks/results/goal/idmap-check.log), [nine holdouts](benchmarks/results/goal/idmap-guard.log) and [all original groups](benchmarks/results/goal/gw46-check.csv) matched. [Masked wide IDs](benchmarks/results/goal/gather46.log) passed 64 checks and 512 expected rejections per reader, including corrupt IDs in lanes with zero references. |
| 2026-12-22 | The [full history](benchmarks/results/goal/history.md) replays the same compact taxi scan on all 44 eligible archived images, v1–v45. Sixteen paired rounds each, with both version orders, gave 281.79 ms at v1, 52.80 ms at v3 and 12.36 ms at v45. The dashboard also includes [50 dated milestones](benchmarks/milestones.tsv) back to the pre-table probes. Keep replays outside official panel scores. An unrelated Mac load spike during the longer [interrupted run](benchmarks/results/goal/history-distinct/a-load.csv) made one Q6 timing 49.73 s. No point from that run enters the chart. |
| 2026-12-22 | The [reuse sample](benchmarks/results/goal/pair-reuse.csv) showed adjacent comparisons already drop 84.0% of Q9 rows. A 4,096-entry cache could catch 0.84% more of the remainder there and about 77% on taxi and the narrow projection. The [first](benchmarks/results/goal/log-recent-recentA.md) and [reverse](benchmarks/results/goal/log-recent-recentB.md) trials sped up taxi 1.91× and 2.00× over v45, reaching 1.11× and 1.09× DuckDB. Q9 gained 4% then lost 4%. Compare a per-worker bypass with smaller partition entries. |
| 2026-12-22 | [12-byte records](benchmarks/results/goal/log-dense-compact.md) lowered [minor faults](benchmarks/results/goal/dense46-fault.csv) by 10.7% on Q9 and 18.6% on taxi. Elapsed Q9 stayed at 1.00× v45 in 20 pairs. The [cache](benchmarks/results/goal/log-recent-compact.md) won 19/20 taxi pairs vs v45, reaching 1.10× DuckDB. [Early bypass](benchmarks/results/goal/log-adapt-compact.md) lost half that gain. All three matched [complete outputs](benchmarks/results/goal/dense46-guard.log), with [skew](benchmarks/results/goal/dense46-fan.log), forced replay, one-block capacity and offset checks. Keep 16-byte entries and test a longer observation window. |
| 2026-12-22 | The [ClickBench replay](benchmarks/results/goal/history.md) on shards 0–7 matched Q5, Q6 and Q13 for every release from v20 to v45 in both directions, 624 measured pairs. Q5 jumped from 0.81× at v36 to 2.00× at v37. Check the [dashboard](PROGRESS.html) with `tests/check_progress.py`. The [second integer presence test](benchmarks/results/goal/group-mark-mapB.md) gained 16% vs v45 on Q9. [Load](benchmarks/results/goal/idmap46b-load.csv) climbed from 15 to 64 and the quantity control lost 33%. Check shorter passes. |
| 2026-12-22 | The [compact key trial](benchmarks/results/goal/gate-compact-records.md) recovered first-touch gains but lost 28–39% on the uniform 1,024-key control in both orders. [Direct counters](benchmarks/results/goal/slot46.md) found no overlap in five trials, then 32/40 conflicts in a second series. Changing the reservation from 64 to 96 KiB distributes starting positions across the eight sections of the private counter cache. Conflicts disappeared in 40 trials and [uninstrumented](benchmarks/results/goal/compact-rot-spacing.md) time fell from [24.01](benchmarks/results/goal/gate-compact-spacing.md) to 16.91 ms, 1.54× DuckDB. The many-key control remained at 0.91×. The incomplete slot46-timing-a tried a missing hot projection. Use only the completed slot46-check-a/b with the present dense and sparse projections. Recheck both scales with cold pages and forced fallback. |
| 2026-12-22 | [Two- and three-byte packing](benchmarks/results/goal/gate-narrow-narrow.md) reduced 16,387 little-endian 3-byte index starts from 4,034 pages to 64 and delivered 2.11× and 2.20× over gate-ready. The [distribution audit](benchmarks/results/goal/narrow46.csv) also enumerates 65,536 two-byte variations at each position. [Static checks](tests/check_compact_records.py) verify the 32-byte record, index, alignment and both rank guards. [Forced limits](benchmarks/results/goal/record46-limit.log) passed with and without NULL. [Three complete group sets](benchmarks/results/goal/span46-check.csv) matched with the integrated reader. The [four-ID](benchmarks/results/goal/group-four-blocks.md) test lacked a clear win, with extreme [load](benchmarks/results/goal/four46-b-load.csv) in reverse order. Recheck the simpler scalar cache with other changes. |
| 2026-12-22 | [Integrated samples](benchmarks/results/goal/span-int-profile.md) place byte lookup at 27.9% of Q13, ahead of Snappy at 25.4%. Allocation and copying fell from 28.6% to 15.5%. On Q9, pair reduction takes 26.8%, measure iteration 17.3% and partition logging 16.7%. [Reusing recent pairs](benchmarks/results/goal/span-recent-pre.md) halved taxi time in both orders. Q9 was flat overall. [Saving the hash](benchmarks/results/goal/span-prelog-pre.md) in the upper half of a counter offset did little. Keep full addresses and try a longer cache observation period. The [reverse order](benchmarks/results/goal/integr46-b-load.csv) of the prior integrated run encountered heavy host load. No headline scores use these trials. |
| 2026-12-22 | [Four first probes and an address comparison](benchmarks/results/goal/slot-end-both.md) changed little vs span-int. Expanding the primary index to [16M slots](benchmarks/results/goal/slot-sixteen-both.md) improved full Q6 22–27% in both orders and slowed full Q38 by 75% in both. This is a cardinality trade-off. [Wraparound](benchmarks/results/goal/end46-short.log), [all groups](benchmarks/results/goal/end46-check.csv) and [tie handling](benchmarks/results/goal/end46-ties.log) passed. [Host pressure](benchmarks/results/goal/end46-b-load.csv) reached 131 in the reverse run. Measure more compact overflow ranges. |
| 2026-12-22 | On [24 pairs per control](benchmarks/results/goal/span-adaptive-both.md) a periodically resampled exact cache gained 1.96× on taxi, 1.24× on refresh and 1.16× on regions vs span-int. It lost 6% on Q9, as well as on quantity. The [fixed cache](benchmarks/results/goal/span-recent-both.md), [register](benchmarks/results/goal/span-stream-both.md) and [vector](benchmarks/results/goal/span-stream4-both.md) loops had no clear advantage for the panel. Keep scalar iteration. [Complete groups](benchmarks/results/goal/stream46-check.csv), [integer cases](benchmarks/results/goal/stream46-int.log), [skew](benchmarks/results/goal/stream46-skew.log) and [parser fixtures](benchmarks/results/goal/stream46-fixtures.log) matched. [Dashboard](PROGRESS.html) now includes absolute time and a build-by-build comparison to the earliest eligible measurement. |
| 2026-12-22 | [Two-slot overflow spacing](benchmarks/results/goal/slot-double-dist.md) improved Q6 by 12/18% and Q14 by 10/13% over span-int. [Fault counts](benchmarks/results/goal/records46-faults.md) fell by about 41,000 on Q6 with no comparable increase on Q38. The [smaller set header](benchmarks/results/goal/set-header-trial.md) removed another 11,789 faults alone. [Sharing a bit with the length](benchmarks/results/goal/set-bit-trial.md) saved more faults but no more time. Both passed the [scalar fixture sweep](benchmarks/results/goal/header46-exact.log), [forced storage boundary](benchmarks/results/goal/header46-limits.log) for the bit-packed reader and [static isolation checks](tests/check_set_headers.py). Try the simpler header with the closer overflow area. |
| 2026-12-22 | [Adaptive substring checks](benchmarks/results/goal/find-adapt-hybrid.md) on 16 paired rounds reached 3.31× DuckDB on full Q21. The [larger vector cutoff](benchmarks/results/goal/find-window-hybrid.md) was inconsistent. [Retaining repeated pairs over a reservation](benchmarks/results/goal/span-block-epoch.md) cut taxi time by half and improved refresh by 29%, with no gain on full Q9 or quantity. Keep the ordinary probes. [Fault measurements](benchmarks/results/goal/fill46-faults.md) confirm a smaller scalar header saves 11,792 minor faults for Q6, while explicit page preparation changed this count by about 0.1%. Compare elapsed times on new inputs. |
| 2026-12-22 | The [smaller header](benchmarks/results/goal/double-header-fill.md) gained 7% in paired ratios on full Q6 but fell behind on Title in both orders. Preparing the [primary slots](benchmarks/results/goal/fill-initial-fill.md) or [each reservation](benchmarks/results/goal/fill-slab-fill.md) did not consistently help. The [host trace](benchmarks/results/goal/fill46-b-load.csv) rose above 160. Retain the shared record layout and demand-page allocations. Add a [dense capacity test](benchmarks/vm/large_check.sh) before adopting any closer overflow area. |
| 2026-12-22 | [Probe counters](benchmarks/results/goal/tier46-count.md) show that 16 secondary probes cut third-range visits from 32,913 to 71 per Q6 while increasing cost from 9.71 to 16.34 probes per lookup at 28.3 million keys. [Actual boundaries](benchmarks/results/goal/tier46-limits.log) matched the known answers and DuckDB up to 27 × 2²⁰ + 10 keys. All variants rejected #65 and full sorting at 17 × 2²⁰ + 10, then rejected 28 × 2²⁰ + 10 without output, even for scalar count. The [trap](benchmarks/results/goal/tier46-wrap.log) and [two ranking fallbacks](benchmarks/results/goal/final46-rank.log) passed. The checked dashboard can now show original save times on the x-axis as well as build order. |
| 2026-12-23 | [By date](PROGRESS.html#progress) now draws build dates proportionally, in addition to equally spaced versions. Browser tests at 1,380 and 390 pixels checked all 122 points, the failed v6 gap, step navigation and actual time deltas. The [new ranking oracle](benchmarks/vm/rank_real.sh) requires enough DuckDB rows to prove it includes every possible tied winner and verifies each key exactly once. A first diagnostic probe-count run stopped at Q14 because its two barriers wrote the counters twice. The [driver](benchmarks/vm/probe_counts.sh) now requires identical totals before counting a duplicated snapshot once. |
| 2026-12-23 | The [16 secondary probes](benchmarks/results/goal/tier-16-choices.md) gave 1.60× DuckDB on Q6, 1.77× on Q13, 2.20× on Q14 and 1.41× on Q15, but cost almost 2× the wider start in both orders for 25 million [dense IDs](benchmarks/results/goal/tier-16-growing.md). [Four probes](benchmarks/results/goal/tier-4-growing.md) retained more large-scale throughput at a cost in Q14. Do not adopt this trade-off without a better general path. An [inline scalar variant](benchmarks/results/goal/short47-inline.log) checks exact length, all bytes and first use in one word. Forced collision 133 used the normal fallback. [Static checks](tests/check_inline_bytes.py) pin the bounds and fallback controls. |
| 2026-12-23 | In [12 paired rounds](benchmarks/results/goal/inline-seven-packed.md) a one-word distinct set reduced median time on 28.3M keys from 2,325 to 677 ms against DuckDB at 405 ms. Small seven-byte inputs slowed from 2.08 to 7.21 ms. This comparison also changes the underlying overflow layout. Keep it experimental and isolate memory costs. A [static data-flow check](tests/check_fingerprint.py) now follows every branch between computing the slot tag and restoring the payload end. |
| 2026-12-23 | After 20 pairs across two orders, the optional ARM atomic instructions for [publication](benchmarks/results/goal/atom-publish-atom.md), [byte keys](benchmarks/results/goal/atom-byte-atom.md) and [pairs](benchmarks/results/goal/atom-pair-atom.md) gave mixed results. Byte counts improved Q13 by 5%, were flat on Q6 and lost 7% on Q15 in paired medians. A hot key lost 10–12% in both orders. Retain the portable exclusive loops. All [ranked results](benchmarks/results/goal/atom46-ties.log) and [group sets](benchmarks/results/goal/atom46-keys.csv) matched. |
| 2026-12-23 | [Minor faults](benchmarks/results/goal/inline47-faults.md) roughly halved above 25 million packed values, but nearly doubled for 16,387 short values. Keep a single arena. [Four secondary probes and five fingerprint bits](benchmarks/results/goal/tag-four-tags.md) improved three large capacity controls by 1.84–2.25× over span-int and reached 1.71× DuckDB on Q6, 1.66× on Q13, 2.25× on Q14 and 1.57× on Q15. The [wide variant](benchmarks/results/goal/tag-wide-tags.md) was faster on 25M keys and slower on Q15. [All groups](benchmarks/results/goal/tag47-keys.csv), [collisions](benchmarks/results/goal/tag47-short.log), [capacity](benchmarks/results/goal/tag47-dense.log) and [page boundaries](benchmarks/results/goal/tag47-pages.log) matched. Stage tag-four for v46, subject to full validation. |
| 2026-12-23 | The [100-shard historical replay](benchmarks/results/goal/history.md#full-clickbench-input) matched 384 paired timings across 16 predeclared checkpoints, v20 to v45. Q5 went from 835.5 ms to 115.0 ms, Q6 from 1,096.9 to 309.1 ms and Q13 from 1,040.8 to 315.1 ms. The [dashboard](PROGRESS.html#progress) has separate full-table time and speedup views. Browser checks passed at 1,380 and 390 pixels including navigation, date spacing, refresh and hidden lines. The browser tool blocks file URLs, so the tests served a byte-identical copy over loopback. The first [v46 package validation](benchmarks/results/goal/v46-validation-readonly.log) stopped when the new ranking oracle could not create a scratch directory on the read-only Docker root. Give only this test an isolated 16 MiB non-executable tmpfs and rerun the full suite. |
| 2026-12-23 | The full [v46 package](benchmarks/results/goal/v46-validation.log) passed all tests with a bounded ranking scratch directory. All [19 guest scripts](benchmarks/results/goal/v46-checks.log) passed. The [100-shard ranking checks](benchmarks/results/goal/v46-rankings.log) included one additional valid winner for Q38 and two for Q11 at K = 64. Both schedules matched eligible results and every [Q13 group](benchmarks/results/goal/v46-keys.csv) and [Q9, Q11 and Q14 group](benchmarks/results/goal/v46-pairs.csv). The [capacity run](benchmarks/results/goal/v46-large.log) accepted 27 million distinct keys and rejected full-arena and full-sort overflows without output. |
| 2026-12-23 | The [v46 audit](benchmarks/results/goal/v46-audit.md) verified every timing and shared digest in five panels. The [core](benchmarks/results/goal/v46-direct.md) reached 2.77× geometric and 2.30× summed. The [expanded](benchmarks/results/goal/v46-expanded.md) reached 2.47× and 1.99×. Its central 95% resampled sum range was 1.87–2.17×. Host mounts reduced summed speedup to 1.43× on Apple and 1.81× in Docker with v32. The separate eight cold guest controls reached 1.94×. The [historical replays](benchmarks/results/goal/history.md#continuing-the-timeline) now contain 1,796 paired timings, including 84 new v46 pairs. Recheck against v45 in both three-engine rotations. |
| 2026-12-23 | In sampled [Snappy pages](benchmarks/results/goal/snappy-overlap47.csv), one-byte repeats account for 46,641 of 52,685 eligible overlapping bytes on phrases, 119,906 of 133,515 on projected width, and 276 of 2,963 on URLs. [Static checks](benchmarks/results/goal/trials47-static.log) now cover repeating distances 1–15 and the initial composite, partition, address and key-copy candidates. Test each against decoded bytes, including short outputs, and benchmark independently. |
| 2026-12-23 | All six orders in the [24-pair comparison](benchmarks/results/goal/v46-balanced.md) gave v46 2.63× geometric and 2.38× summed against DuckDB, v45 2.68× and 2.19×. Keep the two-engine result primary. [Sampling 23 shapes](benchmarks/results/goal/v46-profile.md) put 29% of Q6 and Q13 in byte lookups and 32% of Q9 in pair logging. Offsets accounted for 15% on Q11. |
| 2026-12-23 | [Page-order probes](benchmarks/results/goal/page47-early.log) found a scratch D27 in the v46 ID path clobbering byte order eligibility before PLAIN fallback. Three instructions now use D29. [Mixed pages](benchmarks/results/goal/page47-order.log), [integers](benchmarks/results/goal/page47-int.log) and the [24 paired trials](benchmarks/results/goal/page-order-bounds.md) agree. URL 24.33 to 10.46 ms and Title 49.61 to 38.86 ms, 4.51× and 2.20× DuckDB. Keep the persistent guest on v45 until a corrected release passes the full gate. |
| 2026-12-23 | On Q15 the [all-defined measure loop](benchmarks/results/goal/composite-fast-fast.md) gained about 1%. Removing presence writes and [packing offsets](benchmarks/results/goal/composite-offsets-fast.md) gained 14% and 13% in the two orders. [Prefetching](benchmarks/results/goal/composite-look-fast.md) was less consistent. Full [Q15 ranks](benchmarks/results/goal/comp47-ties.log) and [independent groups](benchmarks/results/goal/comp47-fan.log) matched. Test the offset path in isolation and a low-bit presence marker for grouped DISTINCT. Multi-pass winners need re-encoding before a parent merge, including NULL-only groups. |
| 2026-12-23 | The [overlap oracle](benchmarks/results/goal/sn47-overlap.log) verified all 165 decoded pages and rejection of 48 damaged ones in both schedules. [Periodic copying](benchmarks/results/goal/page-periodic-overlap.md) improved eight-shard phrase reports by 4–7% and full Q15 by 9% over the page repair. Full Q9 and Q14 lost 12% and 10%. [Single-byte fills](benchmarks/results/goal/page-broadcast-overlap.md) had little effect on full Q21 and lost 7% on lineitem. Keep the original Snappy implementation. |
| 2026-12-23 | With 512 MiB held constant, [128](benchmarks/results/goal/parts-128-sizes.md), [256](benchmarks/results/goal/parts-256-sizes.md) and [512](benchmarks/results/goal/parts-512-sizes.md) partitions lost time on smaller reports and shuffled pairs. At 256 full Q9 reached 2.07× DuckDB but split 10/20 rounds with the 64-partition control. Keep 64. Verified [ordinary groups](benchmarks/results/goal/parts47-keys.csv), [integer keys](benchmarks/results/goal/parts47-int.log), [falling back](benchmarks/results/goal/parts47-fallback.log) and [full replay](benchmarks/results/goal/parts47-repeat.csv). |
| 2026-12-23 | [Composite counts repeated](benchmarks/results/goal/composite-offsets-single.md) at 1.13× tag-eight for Q15, from 381.9 to 340.4 ms, 1.62× DuckDB. [Offsets alone](benchmarks/results/goal/offsets-only-single.md) were less effective. The [NULL marker](benchmarks/results/goal/null-marker-null.md) passed [all groups](benchmarks/results/goal/null47-groups.csv), [partition overflow and map failure](benchmarks/results/goal/null47-fallback.csv), [tied winners](benchmarks/results/goal/null47-ties.log), [rank limits](benchmarks/results/goal/null47-ties-full.log) and [late errors](benchmarks/results/goal/null47-guard.log). Q11 gained 4% and Q14 3% over composite-offsets, with six wins in 12 full Q14 pairs. Recheck the combination against the page fix and v46 with a fixed primary table. |
| 2026-12-23 | Neither [absolute limits](benchmarks/results/goal/tag-range-addresses.md), [split overflow](benchmarks/results/goal/tag-split-addresses.md) nor [both changes](benchmarks/results/goal/tag-divide-addresses.md) improved every large control. They were 12–13% slower on the 24-file high-cardinality test. [All 8,739 mutated keys](benchmarks/results/goal/cover47-bytes.log) matched DuckDB and construction, even at one hash. [Paired comparisons](benchmarks/results/goal/cover-match-copy.md) improved Q13 by 15% in each order but Q6 was inconclusive. [Paired copies](benchmarks/results/goal/cover-copy-copy.md) and [both together](benchmarks/results/goal/cover-both-copy.md) were inconsistent. Retest comparison only. |
| 2026-12-23 | [16](benchmarks/results/goal/log-hint16-populate.md), [64](benchmarks/results/goal/log-hint64-populate.md) and [256 KiB](benchmarks/results/goal/log-hint256-populate.md) preparation windows verified on both schedules with [success and forced EINVAL](benchmarks/results/goal/hint47-hit.log). At 64 KiB, Q9 scored 2.10× DuckDB but 1.00× tag-eight in paired runs, five wins in ten. [Faults](benchmarks/results/goal/hint47-faults.md) stayed close to 200k, kernel CPU rose from 250 to 290 ms. Taxi pairs gained 16% while distinct-wide fell to 0.89×. Do not enable by default. |
| 2026-12-23 | [Deferred acquire](benchmarks/results/goal/tag-late-prefetch.md), [data prefetch](benchmarks/results/goal/tag-ahead-prefetch.md) and [both](benchmarks/results/goal/tag-scout-prefetch.md) matched [mutated keys](benchmarks/results/goal/ahead47-bytes.log), [ties](benchmarks/results/goal/ahead47-ties.log) and [capacity checks](benchmarks/results/goal/ahead47-dense.log). Q6 reversed direction in every pair of orders. The two prefetch variants lost on full Q13. Keep acquire at the slot and prefetch the slot alone. Added balanced carryover schedules to diagnostic runs and a [round audit](tests/check_rotation.py). |
| 2026-12-23 | [Adaptive early overflow](benchmarks/results/goal/grow-near-growth.md) uses a nonmatching record address as immutable evidence of arena growth. It passed [repeated keys across the threshold](benchmarks/results/goal/grow47-switch.log), [all schedules and late damage](benchmarks/results/goal/grow47-guard.log) and the [capacity checks](benchmarks/results/goal/grow47-dense-compact.log). Q6 and Q13 reached 1.54× DuckDB but each won just 5/12 against v46. Reject the two premature shortcuts. [grow-hash](benchmarks/results/goal/grow47-dense.err) timed out with 17 × 2²⁰ + 10 distinct keys and [grow-wide](benchmarks/results/goal/grow47-dense-two.err) with 27 × 2²⁰ + 10. The first can restart in a crowded primary bank, the second can bypass the next eight million slots. Both passed all small output tests. Test two maps that admit the whole remaining range and avoid the primary bank. |
| 2026-12-23 | Full Q9 [control](benchmarks/results/goal/hint47-control-profile.md) had 419/2,506 interruptions on the pair store, [preparation](benchmarks/results/goal/hint47-profile.md) had 12/2,089 there and 193 after the kernel request. Pair stores were identical. The profile shift plus unchanged fault counts suggest first-touch cost. [Preparing cursors](benchmarks/results/goal/reuse-prepare-cache.md), [integer registers](benchmarks/results/goal/reuse-reg-cache.md), [block admission](benchmarks/results/goal/reuse-bit-cache.md) and [both](benchmarks/results/goal/reuse-both-cache.md) did little for Q9. On taxi pairs the combination won 12/12 against v46, 179.80 to 88.86 ms, 1.19× DuckDB at 104.00 ms. [Faults](benchmarks/results/goal/cache47-faults.md) went from 187,360 to 73,625. [Full group outputs](benchmarks/results/goal/cache47-all.csv) and [suspend and retry](benchmarks/results/goal/cache47-seen.log) passed. The second order experienced a host load above 40, so repeat with balanced predecessors. |
| 2026-12-23 | The new [three](benchmarks/results/goal/pilot47-three.log), [four](benchmarks/results/goal/pilot47-four.log) and [five-engine](benchmarks/results/goal/pilot47-five.log) schedules passed the actual order audit. [Pairing 16-byte string comparisons](benchmarks/results/goal/page-match-repeat.md) won 5/12 against page-order on Q13 and measured 0.95×, reversing the earlier 15% gain. It improved Title exact on eight shards in both orders but Q6 was flat. Do not ship this change on that evidence. |
| 2026-12-23 | In 40 balanced pairs, [offset conversion and composite counts](benchmarks/results/goal/page-offsets-cross.md) won 32/40 on Q15 over page-order, a paired 1.16× and 1.80× DuckDB. [With NULL markers](benchmarks/results/goal/page-marker-cross.md), Q11 improved 11% and 7% across the two directions, Q14 improved 12% and 9%. Against DuckDB the latter build reached 2.33× and 2.39×, with Q9 at 1.91× and Q15 1.58×. Q15 had one slower order despite the same composite loop. [Paired byte comparison](benchmarks/results/goal/page-compared-cross.md) put Q13 at 1.99×, but the changed instructions account for only 28/2370 samples on [v46](benchmarks/results/goal/v46-profile.csv). Stage page-marker and keep the long-string change separate pending focused evidence. |
| 2026-12-23 | [12-byte pairs](benchmarks/results/goal/log-slim-compact.md) and [contiguous appends](benchmarks/results/goal/log-tight-compact.md) matched [all groups](benchmarks/results/goal/slim47-all.csv), including 6,019,102 Q14 groups under both schedules. [Disagreeing worker bases](benchmarks/results/goal/slim47-base.log) stopped without output. Contiguous appends cut Q9 [minor faults](benchmarks/results/goal/slim47-faults.md) from 199,756 to 178,824 and won 16/24 against v46, reaching 2.23× DuckDB. Q14 split 12/24 and the quantity holdout lost in both directions. [Larger claims](benchmarks/results/goal/log-bulk-block.md) reversed direction on Q9. Keep the 16-byte records and test low-cost admission before further packing. |
| 2026-12-23 | The [v47 build](benchmarks/results/goal/v47-validation.log) passed the layout and instruction audits, 5,435 table checks, 222 rankings and all 612 damage expectations. All [22 guest checks](benchmarks/results/goal/v47-checks.log) passed. The [new boundary fixture](benchmarks/results/goal/v47-preflight.log) matched DuckDB, independent construction and both v46 and v47, including an empty string paired with an inline zero, a 1 MiB key, dictionary and plain pages, NULLs and variable reservation sizes. Full Q13 and Q14 grouping each covered 6,019,102 keys. |
| 2026-12-23 | The [initial v47 audit](benchmarks/results/goal/v47-local-audit.md) verified all raw calls and output fingerprints. The expanded panel reached 2.75× geometric and 2.18× summed, with 13/18 at 2×. The core reached 3.00× and 2.51×. [Load](benchmarks/results/goal/v47-expanded-load.csv) peaked near 120. An edit to the live shell driver interrupted the move to storage controls after both panels were saved. It now reads the whole campaign function at startup. The predeclared [expanded repeat](benchmarks/results/goal/v47-repeat-expanded.md) yielded 2.67× and 2.04×. In the [I/O split](benchmarks/results/goal/v47-expanded-variation.md) just 2/16 and 4/16 full Q14 pairs avoided guest reads in the two runs. Host load rose again to 91. Do not use this small subset to estimate I/O cost or exclude any samples. |
| 2026-12-23 | [v47 repeat](benchmarks/results/goal/v47-repeat-audit.md) on 14 queries fell to 1.68× summed as one-minute Mac load ran from 69 to 350. All 14 paired medians still favored v47, nine at 2×. The [order breakdown](benchmarks/results/goal/v47-variation.md) shows both directions below 2×. The [dashboard](PROGRESS.html) shows both complete measurements side by side, with 1,880 archived pairs and all seven two-engine time comparisons. [Static checks](benchmarks/results/goal/trials48.log) cover four repeated-pair variants and three fixed probe runs. |
| 2026-12-23 | The [path detector](benchmarks/results/goal/active48-route.log) showed that the direct repeated-pair shortcut belongs to the parallel measure loop. The first test also required a serial trap and [failed there](benchmarks/results/goal/active48-corners.err). The corrected [eight cases](benchmarks/results/goal/active48-adjacent.log) check the serial output against DuckDB and construction, require the detector under both parallel schedules on positive inputs, and require no trap on alternating keys. Every non-detector reader matched, including the small-partition, shared replay and no-map controls. |
| 2026-12-23 | The [five-panel v47 audit](benchmarks/results/goal/v47-audit.md) verified both original panels and the resumed storage controls. Docker, Apple mounted and Apple cold were 2.77×, 2.31× and 1.90× geometric, 1.60×, 1.42× and 1.83× summed. [Cold Q21](benchmarks/results/goal/v47-cold-io.md) read 2.63 GB vs DuckDB's 4.21 GB, but cold Q6 lost 3 to 5 despite fewer bytes. [Mac load](benchmarks/results/goal/v47-cold-load.csv) stayed above 138. [Packed checks](benchmarks/results/goal/trials48-stream.log) cover the next 64-byte comparison, direct filtered offsets, partition indexes and read-ahead trials. |
| 2026-12-23 | [Counted every probe](benchmarks/results/goal/keys47-tallies.md) over three runs on each of 18 cases. Q6 made 10,690,705 lookups, published 6,019,103 values including the empty string and inspected 2.49 slots per lookup. Only five publications lost a race. A different tag rejected 15.48M slots, length rejected 496k more, and 7,479 rejected keys needed a byte comparison. The four-probe cutoff sent 24.7% to overflow and eight probes left only 0.31%. On 28.31M keys 55.68% passed eight probes. The crafted collision case needed 52.71 probes per lookup despite 97 unique keys. Test consecutive tag loads on both extremes. |
| 2026-12-23 | [v47 samples](benchmarks/results/goal/v47-profile.md) put 24.3% of Q9 interruptions in reduction and 21.8% in the log. On Q6, 31.8% were at byte lookups and 20.7% specifically at padding store 5671. Faulting and host paging can change these shares sharply. [Matched output and overflow checks](benchmarks/results/goal/index48-bounds.log) covered the same 515,401 distinct pairs in runs and shuffled order. Both forced-collision builds, a 16 KiB cap and the original matched all groups. Both parallel schedules reached 128 probes. |
| 2026-12-23 | [All 40 direct offset cases](benchmarks/results/goal/stream48-cases.log) matched across three schedules. Both detectors reached precisely their permitted pages. Damaged final lengths failed cleanly in V1 and V2. [All 4,099 binary groups](benchmarks/results/goal/long48-groups.log) matched on four size bands, two codecs and both parallel schedules. [All 8,739 mutated keys](benchmarks/results/goal/long48-bytes.log) also passed through a single tag and initial slot. The synthetic dense shape has no empty string, so its construction check was corrected before running any query. |
| 2026-12-23 | The [balanced order check](benchmarks/results/goal/balanced47.md) covered every engine permutation four times per query. v47 reached 2.92× geometric and 2.21× summed against DuckDB, up 9% geometrically from v46. Summed time was close between versions. [System-wide paging](benchmarks/results/goal/balanced47-paging.md) varied sixfold across orders. | Keep all four runs as a separate diagnostic. [Installed v47](benchmarks/results/goal/v47-installed.log) after the source and guest checks, retaining v45 and v46. Track Q15, Q6 and Q9 as recurring misses. |
| 2026-12-23 | The [Apple guest](benchmarks/results/goal/pages48-apple.log) exposes no transparent huge page directory and has no reserved huge pages. [Docker](benchmarks/results/goal/pages48-docker.log) enables automatic promotion for private anonymous pages but selects `never` for shared memory. [Linux policy](https://docs.kernel.org/admin-guide/mm/transhuge.html) distinguishes those mappings and explicit collapse. | Leave both policies alone. A shared promotion hint cannot be relied on here. Forced copying of already touched pages misses the cost of the first writes. |
| 2026-12-23 | [Before the allocator change](benchmarks/results/goal/gap47-control-profile.md), Q6 spent 11% of interrupted samples at the padding write. [Without that write](benchmarks/results/goal/gap47-profile.md), 7.1% landed at the first vector copy at the end of the value. The [minor fault medians](benchmarks/results/goal/gap47-faults.md) were 193,778 and 193,756. [All three variants](benchmarks/results/goal/gap47-large.log) accepted 27M keys and rejected 28M before output. | Treat the profile as evidence of first-touch costs. Decide on the allocator by paired latency. |
| 2026-12-23 | [Two directory walks](benchmarks/results/goal/gap47-summary.md) over six suite cases and 14 independent inputs ran 24 rounds each. Their suite subsets reached 0.995× and 0.984× v46, 1.83× and 1.81× DuckDB. [Closing each reservation once](benchmarks/results/goal/seal47-summary.md) reached 1.018× the faster cursor variant and 1.84× DuckDB but won none of the six cases in both orders. Q13 lost in both. | Keep writing each padding length. The replacement passes the [boundary](benchmarks/results/goal/gap47-corners.log) and [rank](benchmarks/results/goal/gap47-spans.log) checks but adds complexity without a reliable speedup. |
| 2026-12-23 | [First measure counts](benchmarks/results/goal/first48-tallies.md) saved a mean 6,143,423 of 10,947,996 Q14 entries after adjacent suppression, 93.74 MiB. Q11 avoided just 207 of 1,429,407 entries. [Equal row counts](benchmarks/results/goal/first48-degrees.log) with different group sizes hit 0.02%, 12.50%, 50.00% and 99.99%. The sentinel, NULL-only groups, empty key, complete 64-bit values and short logs matched DuckDB and independent construction. | Time ordinary and preliminary reads separately. Admission must be sound across changing workloads. |
| 2026-12-23 | [First measure](benchmarks/results/goal/first48-summary.md) beat v47 by 6% and 12% on full Q14 over two orders and 5% in both at eight shards. At full scale it reached 2.29× DuckDB. All [6,019,102 groups](benchmarks/results/goal/first48-all.csv) matched. [Q14 faults](benchmarks/results/goal/first48-faults.md) fell from 272,589 to 240,200. The 256-group test fell to 0.897× and a skewed test to 0.94×. Reading before the exclusive helped the former but cost Q14 its win. | Hold the change. Test skipping the first region of allocations using the immutable record address. A key must take the same route on every lookup. |
| 2026-12-23 | The [overflow distribution check](benchmarks/results/goal/overflow48-spread.csv) uses 1,048,576 independent keys per layout. With four bytes, grow-span gave 79,175 starts in little-endian order and 44 in big-endian order. Grow-seven gave 1,034,113 and 1,029,632. Both pass the [record limit tests](benchmarks/results/goal/seven47-dense.log) but placement took far longer with grow-span. | Reject high-bit scaling alone even if other timings look favorable. Check a third layout that mixes the initial position into the scaled range. |
| 2026-12-23 | [Two orders on 31 shapes](benchmarks/results/goal/seven47-summary.md) confirmed the [hash distribution failure](benchmarks/results/goal/overflow48-spread.csv). At 25M distinct values, scaled high bits took 12.74 and 13.28 s, seven banks 636 and 693 ms, DuckDB 394 and 493 ms. Seven banks also lost against v46 on eight-shard URLs and titles. Both [rejected exhausted arenas](benchmarks/results/goal/seven47-dense.log). | Stop high-bit scaling. Compare the low-bit blend before closing the overflow investigation. |
| 2026-12-23 | [Wider comparisons](benchmarks/results/goal/strings47-summary.md) ran in 24 pairs on 27 inputs. Comparing four vectors helped full Q15 by 6% and 3%, exact URL by 3% and 4%, Title by 2% and 2%, but lost 12% and 1% on Referer. The 21 extra cases averaged 0.996× v47. [Mutations](benchmarks/results/goal/long48-bytes.log), [arena limits](benchmarks/results/goal/long48-large.log) and [late truncation](benchmarks/results/goal/long48-guard.log) matched. | Keep the one-vector loop. Profile time specifically in the payload comparison. |
| 2026-12-23 | [Active cache](benchmarks/results/goal/active48-summary.md) gained 1.94× over v47 on the taxi pair test, 1.29× on refresh and 1.11× on shuffled pairs, with every group checked in [three full reports](benchmarks/results/goal/active48-all.csv). Taxi improved to 1.18× DuckDB and [minor faults](benchmarks/results/goal/active48-faults.md) dropped from 183k to 72k. Quantity lost 5%. Q9–11 and Q14 averaged close to v47. | Keep the cache experimental. Avoid reopening it each page and charging the initial empty blocks as misses. |
| 2026-12-23 | [Repeated pairs](benchmarks/results/goal/span48-summary.md) compared raw offsets and skipping four equal pairs after a known duplicate, 24 pairs over 14 inputs. Q11 gained 5% and 4%. Q9 swung from +7% to −7%. Grouped taxi remained 0.59× DuckDB and lineitem quantity 1.01×. [Boundaries](benchmarks/results/goal/active48-adjacent.log) and [forced paths](benchmarks/results/goal/active48-route.log) confirm both 64-bit values and offsets must agree. | Skip the standalone change. Investigate why even the repeated-run control had little benefit before combining it. |
| 2026-12-23 | [Payload comparisons](benchmarks/results/goal/long48-share.md) took 1.33–1.56% of v47 samples on full Q6, Q13 and Q15 and 4.56–10.56% on exact Referer, URL and Title. | Extend the short repeated-key controls and target lookup work outside equality. |
| 2026-12-23 | [Worker phase events](benchmarks/results/goal/phases48.md) over eight repetitions show Q9 taking 122.5 ms scanning and 57.9 ms reducing 339 MiB claimed, with mean waits of just 1.34 and 2.11 ms. Q15 spread was 12.1 ms across 441 ms. Q37 spread reached 20.2 ms across 23 ms. | Test memory setup for paired values before changing normal scheduling. Investigate short selective scans separately. |
| 2026-12-23 | [First value follow-up](benchmarks/results/goal/late48-summary.md) ran 40 pairs on 20 inputs. The original trial lost 2% and 6% against v47 on full Q14, with small gains on eight shards. Neither delayed admission nor a prefetch made the change reliable. [Faults](benchmarks/results/goal/late48-faults.md) fell by about 32k for both. [All groups](benchmarks/results/goal/late48-all.csv) matched including both Q14 schedules. | Keep v47. A repeat is necessary before trusting the single-value-per-group gains, particularly given [system-wide paging](benchmarks/results/goal/late48-paging.md). |
| 2026-12-23 | [Compact slots](benchmarks/results/goal/slots48-summary.md) ran 40 pairs over 22 cases with [forced collisions](benchmarks/results/goal/slots48-clash.log), [full replay](benchmarks/results/goal/slots48-reduce.log) and [kernel measurements](benchmarks/results/goal/slots48-faults.md). Two million primary positions gained 8% on Q15 at eight shards and 7.7% on the 19 extra inputs, but lost 18–21% on composite-wide. Four million gained 16–17% there and 7% on eight shards. Neither showed reliable full-scale improvements. | Keep four million for integration trials. Investigate the wide-key crossover. |
| 2026-12-23 | [Helper pilot](benchmarks/results/goal/helper48-pilot.md) on original Q37 and Q38 found 4 of 325 groups survived. Q37 helpers processed 34 of 82 primary V1 page entries. The 55.9 ms of helper lifetimes overlap 116.7 ms of aggregate released time. | Measure both file orders. Compare v47 to disabling helpers, extending them to smaller chunks and requesting spare capacity immediately after a successful launch. |
| 2026-12-23 | [First composite count](benchmarks/results/goal/claim48-summary.md) gained 3.9% on Q15 over 24 pairs, 1.70× DuckDB. Extending it to overflow records gained 13% on mix-many yet lost 2.2% on Q15. [Unused and singleton keys](benchmarks/results/goal/claim48-corners.log), [rank limits](benchmarks/results/goal/claim48-ranks.log) and [303 damaged dictionaries](benchmarks/results/goal/claim48-ids.log) passed. [Minor faults](benchmarks/results/goal/claim48-faults.md) were unchanged. | Carry the initial byte-key count to integration checks only. Do not change overflow counts. |
| 2026-12-23 | [Saturating offset conversion](benchmarks/results/goal/offset48-summary.md) matched [every group](benchmarks/results/goal/offset48-exact.log) and ran 24 pairs on 30 inputs. Four lanes gave 1.00× and 1.08× v47 on Q11, 1.01× and 0.97× on Q14. Eight lanes fell to 0.84× and 0.93× on Q14 with [almost identical fault counts](benchmarks/results/goal/offset48-faults.md). | Keep v47. The shorter arithmetic does not buy a repeatable panel gain. |
| 2026-12-23 | [Direct dictionary references](benchmarks/results/goal/byteid48-summary.md) gave 1.17× v47 and 2.84× DuckDB on full Q11 with the half-page admission test. Q14 lost 9%. Always converting up to 65,536 entries improved Q11 by 13% and Q14 by 2–5%, but Q15 fell back in one order. [Q11 minor faults](benchmarks/results/goal/byteid48-faults.md) fell from 34,750 to 31,160. [112 combinations](benchmarks/results/goal/byteid48-refs.log) matched on three schedules and all 303 corruptions were rejected. | Recheck on independent dictionaries and measure the cost of rebuilding references for each page. |
| 2026-12-23 | Withdrawn [first cache rotation](benchmarks/results/goal/window48-withdrawn.md). [Full outputs](benchmarks/results/goal/window48-all.csv) agreed, including the cases affected by an alignment error. The [initial detector](benchmarks/results/goal/window48-gates.log) expected quantity to resume. [Both schedules](benchmarks/results/goal/window48-events.log) finished without a resume there. | Repeat with alignment guards, then profile the original active-cache under changing hit rates. |
| 2026-12-23 | **[Withdraw window48](benchmarks/results/goal/window48-withdrawn.md)**. The initial status and timing checks missed a one-byte cursor bias on page entry in active-page and active-probe. A guard immediately before the cursor load exited 2 on pairs-runs. Removing that bias matched v47 without a guard failure. v47 and active-cache have no such hook. | Exclude the full comparison. Run only guarded reproductions of the old code, verify score and cursor addresses, and repeat all three candidates under cycle48. |
| 2026-12-23 | [Consecutive slot checks](benchmarks/results/goal/bank48-summary.md) ran 40 pairs on 23 inputs with [capacity checks](benchmarks/results/goal/bank48-dense.log). Checking the tags before acquiring potential matches gained 4–7% on Q13 and 7–10% on Q15 over v47. It lost 5–7% on Q14, 3–7% on eight-shard Q15 and 4% on Title exact. Combining three tag rejections gained 21–25% at 28,311,562 keys, yet was only 0.45× DuckDB. | Keep v47 for now. Distinguish long probe chains from the cost of admitting small sets. |
| 2026-12-23 | [Direct PLAIN offsets](benchmarks/results/goal/stream48-summary.md) gained 13% in both orders on full Q14 over v47 and reached 2.31× DuckDB. [All 6,019,102 Q14 groups](benchmarks/results/goal/stream48-keys.csv) matched. Also skipping four more empty strings helped on eight-shard Q14 and Q15 by 3–8%. Neither improved the five panel cases as a whole. Even unaffected Q13 varied from 0.80× to 1.06×. | Price the noise floor with identical readers before interpreting the apparent Q14 gain. Keep the [independent page and detector checks](benchmarks/results/goal/stream48-cases.log). |
| 2026-12-23 | The [integer measure inventory](benchmarks/results/goal/measure48-rows.csv) counted 93,936,353 dictionary IDs for UserID. Q11 uses 5,285,034, Q14 uses 11,712,469, Q9 uses every one. Q15 keeps 13,172,392 of its 99,997,497 SearchEngineID values, all 3–6 bits. RLE covers 61,745,463 of those inputs with only 1,451,163 runs. | Test the sparse lookup idea against the cost of losing reuse in RLE, including a wide-ID trial for the 46.64M UserID rows above 16 bits. |
| 2026-12-23 | [References into immutable pairs](benchmarks/results/goal/index48-summary.md) matched [all groups](benchmarks/results/goal/index48-group.csv). Four-byte references raised Q9 to 2.15× DuckDB with a 15% gain against v47. [Q9 minor faults](benchmarks/results/goal/index48-faults.md) fell by 24,698. Q14 lost 4.4% in both orders. [Load](benchmarks/results/goal/index48-b-load.csv) passed 500 while [Mac swap-outs](benchmarks/results/goal/index48-paging.md) exceeded 5 GiB combined. | Retain all samples and repeat before deciding. The unchanged-binary diagnostic is also registered. |
| 2026-12-23 | The direct ID group and selective measure experiments both passed synthetic hybrid fixtures, including 606 invalid files in each suite. The selective paths triggered on real Q9, Q11, Q14 and Q15 shards under both schedules and returned DuckDB's exact top ten. Validation continued during unusually high host load. Timings remain separate. [Synthetic cases](benchmarks/results/goal/measure48-hybrid.log) · [Eight-shard probes](benchmarks/results/goal/measure48-probes.log) |
| 2026-12-23 | Both retired cache sequences failed the guarded alignment check before touching the cache in both schedules. All four corrected guards passed on seven workloads in each schedule. [The reproducer](FIXED.md) now covers page changes and reactivation. Independently, [11 dictionary layouts](benchmarks/results/goal/once48-dictionaries.log) verified ID lookup reuse across multiple pages and invalidation across chunks, including shuffled dictionaries, 65,537 entries, sparse and alternating pages. |
| 2026-12-23 | Added [672 historical grouped DISTINCT pairs](benchmarks/results/goal/grouped8-replay.md) from v20 and [168 composite pairs](benchmarks/results/goal/composite8-replay.md) from v27. On the eight-shard data all three grouped DISTINCT medians moved from behind DuckDB in v43 to ahead in v44. Q15 took 143.85 ms in v27 and 46.28 ms in v47, 0.40× and 1.29× DuckDB. The historical view opens from the selected query when available, with a separate control for original release scores. |
| 2026-12-23 | Auditing the first [617 combinations](benchmarks/results/goal/candidate-evidence.md) across 12 local campaigns and 68 inputs found 61 ratios at least 1.05× in both orders and 20 below its reciprocal in both. Those counts are a snapshot. A Q6 loss on a bypassed path and a failure to repeat the Q14 first-measure gain show why those cutoffs are descriptive only. The refreshed table keeps each trial and every case separate, including controls. |
| 2026-12-23 | [Repeat measurements](benchmarks/results/goal/v47-repeat-audit.md) gave a 503.2 ms shortfall on core, 15.9% of its ZeroLang time. Expanded cleared 2× by 74.0 ms. Inside that same expanded comparison the 14 common queries scored 2.596× summed and the four additional queries 1.401×. See the dashboard’s same-run chart. Q6 had [19 of 20 pairs with no guest block reads](benchmarks/results/goal/v47-variation.md) in the slower core run. Host paging, guest CPU and position warrant attention even when guest reads stay at zero. |
| 2026-12-23 | The [16 grouped checkpoints](benchmarks/results/goal/grouped100-replay.md) and [14 composite checkpoints](benchmarks/results/goal/composite100-replay.md) add 496 matched 100-shard pairs to the 840 eight-shard and 304 filtered pairs. The archive now has 3,520 pairs. v44 passed DuckDB on Q9, Q11 and Q14 at both scales. Q15 improved from 1,387 ms to 368 ms from v27 to v47, leaving 80 ms to halve DuckDB’s median in that replay. Keep the large host-load differences visible. |
| 2026-12-23 | The desktop and 390-pixel mobile dashboard checks passed with 17 replay choices at 3,520 measured pairs. The full archive date axis, IQR bands, prior and next steps, 2× margin and all 14/4/18 splits were checked. Eligibility showed v3 handles all three extended aggregates. Q2, Q8, Q21 and the three nonempty string counts first accept the unchanged count-only output in [v18](benchmarks/results/goal/history-eligibility.log). |
| 2026-12-23 | [Complete sweeps](benchmarks/results/goal/sweep47.md) verified every answer with each engine running the full list first in six rounds, last in six. Forward and reverse each cleared 2× four times. Median of 12 complete ratios 2.33×, ratio of summed medians 2.23×, geometric 2.39×. For all 18 about 405 ms inside the half-time budget. 14 shared queries contribute 413 ms, four additional collectively miss by 8 ms. Q15 consumes 132 ms beyond its own half-time budget. SF10 shows guest reads in all 12 calls for each engine with a 1.23× speedup despite much lower CPU. Keep access pattern and per-query results visible. |
| 2026-12-23 | [Carrying the producer hash](benchmarks/results/goal/carry48-summary.md) retained 16-byte pairs but needed relative addresses. Across 24 pairs per input and 20 inputs, the three full reports took 0.987× and 0.972× relative to v47, or 2.05× and 2.09× relative to DuckDB. The same relative layout without a saved hash reached 0.979× and 0.980×. [Separate faults](benchmarks/results/goal/carry48-faults.md) on full Q9 were similar for all three readers. Neither fixed the taxi or quantity losses. Keep the v47 layout. |
| 2026-12-23 | [Second sweep order](benchmarks/results/goal/sweep47-b-stats.csv) saw Q6 take 1,368 ms, 10,334 ms of guest CPU, no guest reads and no major faults in the slowest call. The slowest SF10 instead took 489 ms, 405 ms of guest CPU and read 283 MB. The same speedup shortfall can reflect different costs. Measure reclaim and CPU split before assuming more prefetch will fix both. |
| 2026-12-23 | [Mixed hash for overflow](benchmarks/results/goal/blend48-summary.md) compared against v46 and seven banks. Both orders improved 17M grouped keys (1.33× and 1.23×) and 25M distinct (1.23× and 1.16×) but remained 0.74× and 0.50× DuckDB on those inputs. Exact URL on eight shards fell to 0.84× and 0.91× v46, and the Q15 improvement reversed. [All 3,145,738 revisited groups](benchmarks/results/goal/blend48-switch.log) matched and both [full-arena queries](benchmarks/results/goal/blend48-dense.log) failed without partial output. Keep the old route. Test per-region occupancy next. |
| 2026-12-23 | [Full URL search](benchmarks/results/goal/substring-replay.md) finished the [archive](benchmarks/results/goal/history.md). All 17 sampled versions ran on the same 100 shards in both orders. From v32 to v34, Q21 dropped from 1,247 to 570 ms and DuckDB moved from 1,254 to 1,218 ms. All later sampled versions cleared 2× in each direction. Across all 26 selections, the [dashboard](PROGRESS.html) now contains 5,912 verified pairs. Keep the replays separate from original scores. |
| 2026-12-23 | [Pressure snapshots](benchmarks/results/goal/press47.md) around a separate 12 passes put the summed result at 2.08× but the median of actual passes at 1.93× with five of 12 at 2×. On Q6, A5 recorded 1,096 ms with 193,924 faults against a median 193,928. Guest user CPU rose to 6,894 ms with zero guest reads. The slowest Q9 read 215 MB, reclaimed 198,187 pages and spent 4,745 ms in kernel mode. Q15 spent 1,640 ms with only 9 MB read. DuckDB also slowed to 3,358 ms on one Q15. This guest exposes no pressure stall files. Test fixed-work variability next. |
| 2026-12-23 | [Local read-ahead](benchmarks/results/goal/read48-summary.md) ran 24 pairs on 15 cases. The mount-only change appeared 22% faster on local Q6. That branch is inactive on the local block device. On [mounted files](benchmarks/results/goal/host48-summary.md), neither change improved any of the eight cases in both orders. Preparing page tables slowed Q37 and Q38 in both orders. On [cold local files](benchmarks/results/goal/cold48-summary.md), summed speed for the candidates fell to 0.81× and 0.85× v47. [Both advice failure paths](benchmarks/results/goal/read48-calls.log) preserved the answers and all 12 late rejections. Keep v47 advice. |
| 2026-12-23 | The [dashboard](PROGRESS.html#queries) now shows the 18 query times for each of 24 individual passes and for each experiment’s medians. [Independent checks](tests/check_progress.py) recomputed times, totals, wins, speedups and distances from 2× using the raw rows. Desktop and phone checks covered both orders, all passes, the 26 history selections, sorting, tooltips, reload and v6 gaps. |
| 2026-12-23 | [First string index probes](benchmarks/results/goal/starts48-summary.md) ran 24 paired rounds on all 21 inputs. A single initial probe reached 1.081× v47 by summed medians on the six panel queries but 0.969× geometrically and 1.86× DuckDB. None of the six improved in both directions. Q37 lost 16–17% on both. Two probes helped 17M groups but lost on Q6 and exact URL. Keep four as the default. [All groups](benchmarks/results/goal/starts48-keys.csv) and [collision controls](benchmarks/results/goal/starts48-corners.log) agreed. |
| 2026-12-23 | [Per-pass budgets](benchmarks/results/goal/pass-budget47.md) ask how much ZeroLang time must fall if DuckDB remains fixed. Reaching 9 of the original 12 standard passes would take 4.42% less time across all queries, or 8.21% off Q6, Q13, Q14 and Q15. The instrumented series gives 6.24% and 13.41%. These are illustrative thresholds on measured passes. The [interactive version](PROGRESS.html) supports 1 through 12 and any single query. |
| 2026-12-23 | [Second-range prefetch](benchmarks/results/goal/ahead48-summary.md) ran 24 pairs on 21 inputs. With two initial probes, 8M–27M controls improved 19–24% at the pooled median, but eight-shard Q6 and Q13 fell to 0.895× and 0.880×. On the six full panel cases its summed gain was 3.4%, reaching 1.99× DuckDB. Four probes plus prefetch gained 6.4% by summed time and reached 2.04×. Repeat on independent distributions. The [route witness](benchmarks/results/goal/read48-route.log) confirmed both Q6 schedules returned 6,019,103 locally without taking either new hint branch. Both detected the branch on mounted files. |
| 2026-12-23 | [Fixed-work probes](benchmarks/results/goal/work47.md) checked all 3,072 arithmetic results surrounding 192 measured calls on six expensive queries. Slower loops tended to accompany slower queries on both engines. The timing varied far more inside queries. On Q13 the slowest ZeroLang call took 1,839 ms versus 243 ms at its fastest. The probes moved from 1.41 to 1.58 ms. The pre/post rank correlation on ZeroLang Q6 was only 0.03. Leave the release times intact. |
| 2026-12-23 | [Retained workspace pilot](benchmarks/results/goal/pilotspace47.md) measured 20 paired repeats after a first call per block. Retaining record pages cut the eight-shard Q6 median from 28.82 to 23.99 ms and Q13 from 32.66 to 28.20 ms. Retaining 128 MiB more for slots gained under 1 ms more for either query. The [replacement test](benchmarks/results/goal/session48-change.log) checked each reply against fresh DuckDB answers while changing data at the original paths, plus directory overflow, poison, cleanup and terminal faults. |
| 2026-12-23 | The [identical controls](benchmarks/results/goal/noise48-comparison.md) differed by 0.1% on summed medians of eight included queries, with individual 12-round blocks from 0.920× to 1.079×. In 48 paired rounds, writing group references directly beat the original on Q14 by 7.5% and its duplicate by 2.9%, reaching 2.26× DuckDB. On Q15 the gains were 6.6% and 4.0%, reaching 1.69×. Guest CPU ratios followed the elapsed ratios, with zero swap-outs in either order. Keep direct offsets for combined trials. |
| 2026-12-23 | For [changing arguments](benchmarks/results/goal/channel48-control.log), each of five readers handled 75 queries over two input generations without mapping growth. Split writes and a one MiB request succeeded. All 90 malformed or late-error tests stopped after the preceding valid response. The first harness compared the extended aggregate with only the first three fields. The corrected oracle checks min, max and the exact fraction as well. A second run copied read-only `/proc` permissions, so the harness now saves just the text. [Static checks](tests/check_channel.py) and [experimental build](benchmarks/results/goal/trials48-channel.log) passed. |
| 2026-12-23 | [All 21 workspace comparisons](benchmarks/results/goal/space47.md) passed in both orders. Q6/Q13/Q14/Q15 repeats summed to 1,291 ms on v47 (1.67× DuckDB), 1,296 ms in a fresh resident query, 1,190 ms retaining records (1.81×) and 1,130 ms retaining slots too (1.90×). The latter kept 638 MiB after each result. When only a few keys repeat, clearing 128 MiB on each call cost 20% versus v47 and the first call was over 3× slower. The retained-key variant passed all [5,435 definitions and 612 mutations](benchmarks/results/goal/session48-fixtures.log). Keep release scores separate. |
| 2026-12-23 | [Rebuilding ranking pointers for winners only](benchmarks/results/goal/head48-summary.md) saved about 46 MiB worth of [minor faults](benchmarks/results/goal/head48-faults.md) on Q13. At 1.050× v47 in order A and 0.933× in B the saving did not consistently reduce time. Q37 and Q38 also changed direction. Repeated spread groups lost in both orders. The only 100-shard case to win twice, Q15, uses the unchanged composite path. Keep the existing record layout. [All cutoffs](benchmarks/results/goal/head48-rank.log) matched. |
| 2026-12-23 | The corrected [producer counts](benchmarks/results/goal/cycle48-counts.md) matched submissions, all 64 reservation totals and DuckDB over three calls per input. On Q9 and Q14 the cursor policy hit only 0.02% of pairs. On taxi the page policy absorbed 70.14% of 41,021,641 pairs. On quantity all 64 partitions filled, leaving 26.39–26.43 million failed reservations after 33,554,432 successful appends. Even the first-block policy charged the suspension counter repeatedly after failure. [Short and long controls](benchmarks/results/goal/cycle48-events.log) and [complete groups](benchmarks/results/goal/cycle48-all.csv) passed, including 6,019,102 groups for Q14. Check a permanent stop on exhausted private cursors. |
| 2026-12-23 | The corrected [cache comparison](benchmarks/results/goal/cycle48-summary.md) covered 40 pairs on all 23 inputs. Original recent-pair reuse ran at 2.170× v47 on taxi (1.16× DuckDB), with [minor faults](benchmarks/results/goal/cycle48-faults.md) falling from 177,946 to 74,038. All three filters improved shuffled and taxi pairs in both orders. No filter helped Q9, Q11 or Q14 in both directions. Holding the choice between pages gave 0.889× v47 on quantity. Excluding the initial reservation still gave 0.948×. Leave disabled and check the full cursor independently. |
| 2026-12-23 | In the [second 24 pairs](benchmarks/results/goal/repeatindex48-summary.md) across the same 20 cases as the [first](benchmarks/results/goal/index48-summary.md), four-byte log references improved Q9 by 6.5% (previously 14.9%) and shuffled pairs by 10.5% in both tests. Q14 changed from 0.956× to 1.110× v47, with guest CPU ratios of 0.96× and 1.13×. There were 5/4 disk-reading calls on the repeat and 2/0 before. Quantity moved from 0.976× to 1.024×. The [host](benchmarks/results/goal/repeatindex48-paging.md) recorded zero swap-outs, down from [5,228 MiB](benchmarks/results/goal/index48-paging.md). On Q9, Q11 and Q14 the repeat reached 2.33× DuckDB by summed time. The eight-byte alternative did not win both orders on any of the three. Keep four-byte entries for the third comparison with tagged partitions. [Forced single-hash and replay cases](benchmarks/results/goal/index48-bounds.log) matched. |
| 2026-12-23 | The [third comparison](benchmarks/results/goal/stamp48-summary.md) reached 2.45× DuckDB by summed time on Q9, Q11 and Q14 with a four-byte index, 2.42× with partition tags and 2.30× with tags plus clearing. Across [88 paired rounds over six orders](benchmarks/results/goal/index48-repetitions.md), the ordinary four-byte layout won every order on Q9, Q11 and shuffled pairs, with median order speedups of 1.131×, 1.017× and 1.097× v47. Q9 saved 24.91 ms with zero guest disk reads and a 1.130× CPU ratio. Q14 split three ways in six orders (0.982× v47) and quantity was even. [Minor faults](benchmarks/results/goal/stamp48-faults.md) fell by 24,245 on Q9 vs v47. [Stale scratch, spills and growth](benchmarks/results/goal/stamp48-check.log) were detected. Test the four-byte index in combination and skip the additional tags. |
| 2026-12-23 | [Changing requests](benchmarks/results/goal/channel48-fixtures.log) matched 4,333 consecutive valid commands and 1,102 terminal failures. Of 612 mutations, 342 stopped and 270 matched v47 between valid controls. All three layouts [survived switching](benchmarks/results/goal/channel48-dense.log) between small and 28.3-million-key inputs for eight calls before failing on capacity without another reply. [The five-query pilot](benchmarks/results/goal/mixedpilot47.md) checked 720 measured outputs. The CLI and fresh process-reuse control differed by 1% at the median of complete lists, with about 0.1 MiB retained by all four resident layouts. Continue with all 18. |
| 2026-12-23 | The [combined build](benchmarks/results/goal/trials48-integrated.log) verified the hand-authored direct offsets, four-byte pair reducer and optional prefetch together with collision and capacity variants. [The wider skip](tests/check_absent.py) passed all 256 lane masks at nine representative offset values, with tail counts from 1 to 32. [Raw time checks](tests/check_factors.py) caught a redundant conversion of milliseconds before any combined results were published. Corrected the comparison and verified the unit and direction against individual CSV rows. |
| 2026-12-23 | Across [24 mixed lists](benchmarks/results/goal/mixed47.md), v47, fresh sessions and sessions retaining up to 639 MiB reached 1.828×, 2.300× and 1.927× DuckDB on median whole-list ratios. The sessions retaining 511, 527 and 639 MiB were slower than fresh sessions in both orders despite reduced page faults. Q15 benefited from the first 16 MiB of reusable slots, Q21 went the other way. All 2,592 calls matched. | Keep v47 as the release control. Separate process reuse from memory reuse and revisit the former with fewer competing readers. Host swap-outs exceeded 1 GiB in the second order. |
| 2026-12-23 | [Paired changes](benchmarks/results/goal/mixed47-legs.md) favor the session with a fresh workspace in 18/24 lists vs v47. Keeping 16 MiB of slots gave 1.231× in one order but 0.838× in the other vs keeping only records. Shutdown rose from 0.2 ms for a fresh workspace to 23 ms with full retention. | Skip the retention variants. Recheck the session alone and measure differences between two copies of v47. |
| 2026-12-23 | The last eight files, [14 new questions](benchmarks/results/goal/alternate-control47.md), two byte-identical v47 executables and DuckDB gave 1.60× and 1.74× summed, 1.64× and 1.68× median pass. The first reader needs 139 ms out of 702 ms to reach 2× summed. [The independent oracle](benchmarks/results/goal/alternate47.log) checked both schedules, 256 groups across four complete reports, 40 winners with no cutoff ties and six scalar results. | This is a separate test of query transfer. Prioritize original URL and search engine counts, distinct URLs, distinct titles and alternate composite counts. |
| 2026-12-23 | The [six-query identical copy](benchmarks/results/goal/listpilot47.md) won 8/12 short lists with a median gain of 6.5%. A [fresh resident session](benchmarks/results/goal/freshpilot47.md) won 7/12 by 3.2% on a separate run. Both directions verified identical answers at every call. | Complete matched lists and repeat before attributing small gains to a process or algorithm change. |
| 2026-12-23 | [Verified the branch targets](tests/check_publish_first.py) for first-count publication, length presence flags, lost reservations and forced failed exclusive stores. The new [mixed input](tests/publish_data.py) has 243 dictionary keys, four physically present values and one of the 239 unused values selected on a PLAIN shard. Expected cardinality after joining the lists is 22 nonempty keys and 23 with the empty key included. | Exercise each ordering, both worker schedules and single-thread mode. Check every frequency, the scalar result and the winners before timing any change. |
| 2026-12-23 | The [direct-offset × prefetch test](benchmarks/results/goal/offsets48-factors.md) checked 40 pairs on each of 33 inputs and all 6,019,102 Q14 groups. The seven panel queries took 1,517 ms summed on v47 and 1,401 ms together, with DuckDB at 2,913 ms. Q14 and Q13 gained in each order. Q15 was 1.141× and 0.997× v47, at 1.75× paired over DuckDB. The 26 additional inputs reached 0.80× DuckDB by summed time. | Keep the smaller index combination separate. [Four prefetch orders](benchmarks/results/goal/ahead48-repetitions.md) include the earlier comparisons. Continue through full passes and different columns. |
| 2026-12-23 | The first [forced retry test](benchmarks/results/goal/publish48-edges.log) used a witness that rejected **any** failed exclusive store. It fired on a dictionary-only scan that never entered the forced path. Isolating the failure immediately after CLREX [passed 1,026 outputs and 21 negative checks](benchmarks/results/goal/publish48-claims.log), including a deliberate leaked count. The ordinary readers keep retrying on both kinds of failure. | Keep the narrower witness and the original diagnostic. Check the frequency table with a full walk as well as top K. |
| 2026-12-23 | The [37-input trial](benchmarks/results/goal/combined48-steps.md) verified 40 comparisons on every input. The eight release queries measured 1,644.5 ms on v47, 1,645.4 ms with direct offsets, 1,581.0 ms adding the compact reducer, and 1,512.4 ms adding prefetch. DuckDB took 3,129.7 ms. The 29 controls were nearly even overall with DuckDB and with v47. The compact index improved Q9, Q14 and shuffled pairs in each order. Q9 [minor faults](benchmarks/results/goal/combined48-faults.md) fell by 24,628. [Eight orders](benchmarks/results/goal/direct48-repetitions.md) of direct offsets alone improved Q14 seven times, at a median 1.077×, but Q15 only five times. | Compare the two combinations against identical reader copies, using all queries and columns on the additional shards. |
| 2026-12-23 | [Adjacent equals](benchmarks/results/goal/adjacent48.md) account for 15.0% of selected PLAIN search phrases across 100 files and 20.0–24.8% on four text fields across the last eight. Checking length alone reduces the comparison candidates to 16.1% and 21.8–26.7% respectively. No PLAIN data pages occur for BrowserCountry or UserAgentMinor on those shards. | Test one guarded comparison within a private queue and keep independent equal-length misses, collisions and ordered counts. |
| 2026-12-23 | The [path diagnostics](benchmarks/results/goal/paths48.md) gave the same answer in both directions for all 32 queries. Four reach direct offsets, eight use the compact index and eight issue the extra prefetch. Of 14 entering the queue, six only reach the guard. Q9 never prefetches. Q6 and Q13 never touch the other two changes. Q15 never uses the grouped DISTINCT reducer. | Use these groups in [paired reports](benchmarks/results/goal/matched48.md). Keep apparent changes on inactive queries visible. |
| 2026-12-23 | In [v47](benchmarks/results/goal/combined48-v47-profile.md), [the smaller index](benchmarks/results/goal/combined48-direct-index-profile.md) and [both with prefetch](benchmarks/results/goal/combined48-direct-index-next-profile.md), Q9 reducer samples were 24.4%, 15.4% and 16.2%. On [other columns](benchmarks/results/goal/alternate47-profile.md), original URL DISTINCT had 39.9% in record reservation and copying with 34.9% on the padding store. [Probes](benchmarks/results/goal/alternate47-banks.md) reached the second range for only 0.1% of lookups. Two identical v47 copies had [about 105,400 minor faults](benchmarks/results/goal/alternate47-faults.md) there, with 185 vs 370 ms of kernel CPU. | Probe work is unlikely to explain this gap. Test the small exact-key layout separately and keep CPU comparisons as diagnostics. |
| 2026-12-23 | On the other 14 queries the [compact reducer with direct offsets](benchmarks/results/goal/alternate-direct-list48.md) reached 1.723× summed against 1.767× for the matched control. [Adding prefetch](benchmarks/results/goal/alternate-prefetch-list48.md) gave 2.005× geometric, 1.755× summed and 1.668× on the median actual pass. It needed 67.8 ms off 553.4 ms to cross 2× summed and reached 2× on 3/24 passes vs 7/24 for v47. Title ranking improved in both orders but Title DISTINCT lost in both. Original URL and search engine took 99.58 vs 104.04 ms. | The [partitioned results](benchmarks/results/goal/matched48.md) use the same coverage sets for all three comparisons. Defer integration while full passes run. |
| 2026-12-23 | Two [identical v47 binaries over 24 complete lists](benchmarks/results/goal/controllists47.md) reached 1.942× and 2.077× summed DuckDB time. The installed copy needed 119.7 ms off 4,106.3 ms, the other cleared by 147.8 ms. Median actual pass ratios were 1.888× and 2.075×, with 11/24 vs 13/24 reaching 2×. The median paired difference between identical copies favored the second by 6.8%. Q15 changed from 1.024× in one order to 0.431× in the other. | Require improvements to show up in the operations that changed and in multiple independent comparisons. Track the full range for v47. |
| 2026-12-23 | [An independent queue audit](tests/check_adjacent_group.py) exposed a documentation error. The direct destination array reserves bytes 256–511, with eight-byte pointers at a 16-byte stride. The last one occupies 496–503. The previous text ended at byte 383 despite the [original packed check](tests/check_stream_direct.py) already verifying 512. | Corrected the [map](engine/MEMORY.md) and asserted the exact sequence and last byte. No binary change was needed. |
| 2026-12-23 | [Direct offsets and smaller reducer](benchmarks/results/goal/directlists48.md) finished the 18 queries in 3,982.0 ms summed against DuckDB at 8,233.7 ms, 2.355× geometric and 2.068× summed. Median paired pass speed was 1.969×, 62.9 ms short of 2×. It reached 2× on 11/24 passes against 8 for v47. The median speedup over v47 was 1.045× with 15/24 wins. Q9 improved in both directions. Q14 improved in A and was even in B. | Q13 never executed either change. Treat its large gain as an indication of variability. Compare the additional prefetch and another identical copy before drawing conclusions. |
| 2026-12-23 | With [prefetch added](benchmarks/results/goal/prefetchlists48.md) the 18 queries reached 2.735× geometric, 2.300× summed and a 2.391× median pass. Both orders exceeded 2× summed. Complete passes reached 2× on 17/24 attempts against 10/24 for v47. Matched medians favored the reader by 1.214× on total time and 1.265× on guest CPU. Yet the [12 queries outside the three changes](benchmarks/results/goal/matched48.md) improved 1.268× too. The index-only subset improved 1.456×, Q6 and Q13 together by 1.269×. | Do not attribute the full improvement to prefetch. Keep the 1.755× result on different columns beside this one. Repeat the comparison with the three changes selectively disabled and the same code placement before deciding. |
| 2026-12-23 | [Position analysis](benchmarks/results/goal/positions48.md) of the first 72 complete passes gives 1.166× over v47 on the six changed queries when the trial ran before v47 and 1.212× after. It won 9/12 times in each position. On the other twelve queries the result swung from 0.877× to 1.535× and guest CPU ratios from 0.936× to 1.822×. Identical readers on those twelve measured 1.100× and 1.232×. | These are balanced observations. Keep the original totals. Check both positions again in an independent repeat. |
| 2026-12-23 | On [24 more lists](benchmarks/results/goal/freshlists47.md), one process per list releasing all per-query storage took 4,121.5 ms summed (2.144× DuckDB) next to v47 at 4,385.8 ms (2.015×). Median complete passes reached 2.076× vs 1.955×, with 14 vs 10 at 2×. The fresh session reached 1.792× summed in A and 2.499× in B. Q14 lost time while Q2, Q8 and Q21 improved in both orders. | The median paired 490.4 ms gain is too large to label as saved executable launches without timing the launch itself. Keep the changing-query protocol experimental. |
| 2026-12-23 | In [two independent shard samples](benchmarks/results/goal/copy48.md) adjacent short Snappy commands both fit in 16 logical bytes in 95.0–95.9% of search phrase pairs, 81.6–85.8% on Title and 59.9–73.0% on URL. Repeating the same two-byte distance accounted for 0.01–0.41%, 4.54–4.86% and 3.77–7.44% respectively. Logical source overlap with the previous result was only 0.47–0.51% on phrases and 0.58–2.58% on URL. | Skip special handling for repeated distances. Test the paired command fetch and store order first. A possible fast path should price one decision over both decoded lengths, with independent per-command fallback. |
| 2026-12-23 | [Pooled baseline](benchmarks/results/goal/distance48.md) across 96 full v47 lists measured 2.470× geometric, 1.904× summed (205.04 ms short) and 1.808× median pass. It met 2× on 39/96 passes. Reaching 2× at that median requires 9.6% less time. On other columns it met the target on 13/60, with 1.766× median and 11.7% left. The biggest gaps in all four 18-query comparisons were Q9, Q13 and Q6. On the 14 other queries OriginalURL grouped with engine was 55.4 ms over budget. | [Dashboard](PROGRESS.html) now shows the percentages, counts and budgets and rebuilds the pooled breakdown. Both the timing and resource logs match. Verified seven comparisons at 1380, 390 and 320 px, including 42 readings, 42 table selections and 7 links per size, with no browser errors. |
| 2026-12-23 | [Scalar layouts](benchmarks/results/goal/marker48-summary.md) across 40 pairs on each of 31 inputs show that reducing page faults only partly translates to lower latency. On Q6, putting presence in the length reduced [minor faults](benchmarks/results/goal/marker48-faults.md) from 193,719 to 170,478, but gained just 3% in both orders, reaching 1.63× DuckDB. Smaller records for short strings changed direction on Q6. On 17 million generated keys the dense layout cut faults from 207,329 to 102,794, gained 19% and 13%, and still reached only 0.60× DuckDB. All three passed [corruption and collision checks](benchmarks/results/goal/marker48-logic.log), [full distinct and ranking](benchmarks/results/goal/marker48-keys.csv) and [capacity](benchmarks/results/goal/marker48-arena.log). | Continue testing publication with the first selected occurrence included. Keep the large synthetic gain separate from the much smaller effect on full phrases. |
| 2026-12-23 | The [first custom layout check](benchmarks/results/goal/publish48-logic.err) asked for a control binary it had not copied. The check now exercises the empty selection on every reader passed to it. The [repeat](benchmarks/results/goal/publish48-markers.log) matched all three schedules, forced a tag collision and rejected 303 bad ID streams for each reader. | Preserve the failed setup and the successful rerun separately. |
| 2026-12-23 | [Publishing the first selected count](benchmarks/results/goal/publish48-summary.md) gained 0.5% summed over v47 on the five panel cases, reaching 1.76× DuckDB. Q6 gained in neither direction. Q13 changed direction. The [mixed-input checks](benchmarks/results/goal/publish48-claims.log) gave 1,026 matching answers and caught all 21 deliberate faults. The [dense control across four orders](benchmarks/results/goal/dense48-repetitions.md) saved 4.4 ms on Q6 and 34.6 ms on generated 17M keys with 1.63× and 0.59× against DuckDB respectively. | Leave eager counting disabled. Test the 32-byte minimum without an extra admission counter. The larger synthetic gain does not justify changing the default. |
| 2026-12-23 | [Launch controls](benchmarks/results/goal/calls48.md) on the full argument vectors took 10.139 ms for 18 immediate exits, 5.325 ms parsing frames and 6.458 ms including the child. The paired 3.519 ms saving is far smaller than the earlier 490.4 ms on complete passes. On 18 small Parquet queries v47 took 8.893 ms, a fresh session 4.663 ms and DuckDB 17.553 ms with median paired speedups 2.039× and 3.735×. All answers and invalid frame checks passed. | Treat small repeated reads as a separate use case. Launch overhead alone cannot account for the analytical timing difference. Keep process lifetime unchanged for release comparisons. |
| 2026-12-23 | [One instruction on or off](benchmarks/results/goal/quiet48-comparison.md) isolates prefetch while leaving its address calculation and all other instructions fixed. Over 40 pairs it sped up the four affected reads 1.064× summed, 1.081× in A and 1.029× in B. The other 14 came to 1.002×. Full 18 repetitions reached 2.320× DuckDB with prefetch and 2.24× without. Copies of v47 differed by 1.6%. [Across four orders](benchmarks/results/goal/prefetch48-repetitions.md), the combined reader beat v47 in all four on Q9, Q14, Q6 and Q13. The latter two still reached only 1.68× and 1.65× DuckDB. | This is evidence for a modest prefetch benefit. Do not credit it with the entire improvement on earlier complete passes. Repeat on the 14 other queries and the complete 18. |
| 2026-12-23 | [Verified locality comparison](benchmarks/results/goal/locality48.md) for 40 repeats vs 96 complete lists. In the former, v47 reached 2.175× summed, 200 ms under budget. On complete lists it reached 1.904×, 205 ms over. Q21 accounts for 249 ms of the 405 ms difference in gap. For that query v47 recorded guest reads on 0/40 repeats and 96/96 lists, median 1,029 MiB on lists, with effective cores 7.82 vs 5.96. DuckDB recorded reads on 1/40 and 96/96, median 2,292 MiB on lists. Q9 accounted for another 116 ms of the gap change. | Both order and system conditions differed between studies. Compare within a controlled study and retain both results. Linux guest counters cannot identify host disk reads. |
| 2026-12-23 | [A second 24 lists on other fields](benchmarks/results/goal/alternate-again48.md) gave the combined reader 2.072× geometric, 1.807× summed and 1.862× at the median pass, reaching 2× in 8/24 passes. Matched v47 scores were 1.970×, 1.642× and 1.669×. The trial saved 45.2 ms at the paired median. Original URL grouped with engine gained 1.164× and 1.092× yet still missed by 46.2 ms. [Without the prefetch](benchmarks/results/goal/alternate-quiet48.md) it was 1.741× summed and 1.755× median, a 6.6 ms paired saving on all 14. | These were separate studies. Use the one-instruction crossover for attributing causal effects. Retain all four comparisons of different fields and both controls. |
| 2026-12-23 | Pooled [48 complete passes on different queries](benchmarks/results/goal/transfer48.md) of the direct offsets, compact reducer and prefetch gave 2.026× geometric and 1.786× summed. All eight leave-one-rotation-out summed scores were 1.767–1.809×. Only 11/48 passes reached 2× versus 13/48 for v47, with a 1.735× median pass and a remaining cut of 13.3%. It won 27/48 head to head, gaining 1.029× at the paired median, while distinct titles lost in each of four orders. | Keep these data separate from the release suite. Measure the one-instruction and identical-copy differences on these queries in the same study. |
| 2026-12-23 | [Independent 18-query repeat](benchmarks/results/goal/prefetchagain48.md) with the compact index, direct offsets and second prefetch measured 2.70× geometric, 2.30× summed and 2.16× median whole pass. It beat v47 in 16/24, reaching 2× in 15/24. [Across both studies](benchmarks/results/goal/target48.md) it reached 2.710×, 2.300× and 2.349×, meeting the goal in 32/48. Matched v47 was 2.601×, 1.996× and 1.971× with 22/48. | The [twelve unchanged queries](benchmarks/results/goal/positions48.md) lost when the trial ran first (0.877×, 0.935×) and gained when v47 ran first (1.535×, 1.393×). The equal copy also gained on these twelve. Keep the measured result, withhold a causal claim and verify against DuckDB alone before promotion. |
| 2026-12-23 | The [dashboard](PROGRESS.html) includes v47 complete-pass results above the chart. [Raw control checks](benchmarks/results/goal/distance48.md) cover 120 original and 108 alternate passes. v47 reached 1.906× and 1.753× at the medians with 4.7% and 12.4% remaining. Repeated queries and complete passes show [different access patterns](benchmarks/results/goal/locality120.md). | Independent recomputation, ten study links, 60 readings and 60 query table selections passed at each of 1380, 390 and 320 px with no browser errors. Keep both workloads and all three measures visible. |
| 2026-12-23 | [Two-byte key sweep](benchmarks/results/goal/lanes48-buckets.md) found that for some positions two adjacent varying bytes at the end of a long fixed-width record place 4,096 values in 128 initial slots, with up to 32 in one. Both the serial and split accumulators have this pattern. In most other positions the same inputs occupy nearly all 4,096 slots. | Test a long-key final shift that covers the high bits, keeping the small-string operations and exact comparisons intact. Added NumPy to the test environment to run this distribution check. |
| 2026-12-23 | The [preceding-engine check](benchmarks/results/goal/prior48.md) verified 288 transitions across four studies. In the two prefetch comparisons the median full list after DuckDB took 1.102× as long for v47 and 1.143× as long for the trial as it did after the other ZeroLang reader. With two identical copies the corresponding ratios were 1.011× and 0.801×. DuckDB took 1.170× as long after v47 as after the prefetch reader. | The differences include time-varying host conditions. Each transition appears exactly three times in a block, independently checked from the resource records. Keep the full measured scores, avoid an inferred adjustment and run the two-engine controls. |
| 2026-12-23 | The [neighbor tests](benchmarks/results/goal/neighbor48-runs.log) matched 1,334 outputs, verified 332 controlled exits and detected both broken comparisons. On [43 inputs with 40 pairs each](benchmarks/results/goal/neighbor48-summary.md) checking every key sped up the high-reuse count 1.32× and 1.30× but lost on 27M distinct keys at 0.89× in both directions. Reusing only from 16 bytes gained 2–3% on Q13, lost on Q6 in both orders and reached 1.66× DuckDB summed over four panel queries. [Q6 minor faults](benchmarks/results/goal/neighbor48-faults.md) stayed around 193,700. | Keep v47 behavior. The separate grouped-measure test still has to preserve every selected position when measure values change. |
| 2026-12-23 | The [dashboard](PROGRESS.html) can now compare a trial to its own v47 control after two full independent studies on each workload. The combined reader has 48 paired passes on each list. The default keeps v47 across all studies. Near 2× it uses an extra decimal to keep 1.996× from displaying as a pass. | All 232 entries, 47 versions and individual readings passed the raw-data audit. At 1380, 390 and 320 px all four pooled rows, both trial filters, the reset control, 60 comparisons and 60 detail selections worked. No console errors or horizontal page overflow. |
| 2026-12-23 | The [expanded first-slot study](benchmarks/results/goal/fold48-buckets.md) includes 2,390 two-byte cases and 4,476 four- or eight-byte cases. Changing the final shift from 8 to 16 reduced the largest two-byte load from 32 to 3 and raised minimum occupancy from 128 to 4,026. Peak loads on repeated four- and eight-byte patterns were 3 and 2. The block change alone is not isolated. | [Instruction checks](tests/check_fold.py) cover the short-key threshold and all 64 product bits. Keep both versions under test on the six new binary controls and ordinary queries. These distributions say nothing yet about time to answer. |
| 2026-12-23 | On [four shards and five byte fields](benchmarks/results/goal/fragments48.md), sharing the previous distinct key’s best fixed prefix would save 4.23% of record bytes for original URLs, 1.16% for titles and 0.50% for search phrases. Flexible widths through 256 bytes raised these to 7.74%, 2.83% and 0.84%. Finding the best earlier original URL for free would save up to 14.51% with those widths. | Keep complete byte records. Even the optimistic numbers omit the lookup, extra decoding, concurrency and equality costs. The small local savings do not justify changing the stored representation. |
| 2026-12-23 | The [composite counter check](benchmarks/results/goal/counter48-cache.log) passed 502 outputs and three controlled exits, catching both missed increments. At 1,024 pairs of counters the [minor version query](benchmarks/results/goal/counter48-events.md) cut shared writes by 86% and improved 1.32× over v47. Country saved 69% of writes for 1.07×. Q15 saved 3% and [changed direction](benchmarks/results/goal/counter48-summary.md) between orders. The reverse order included a one-minute Mac load above 100. On [24 alternate lists](benchmarks/results/goal/alternate-counter48.md) the trial beat v47 11 times, with 0.990× median and 1.660× DuckDB. | Keep the current counter path. An extra location after full lookup does little on original URLs and lost on a high-cardinality control in both directions. Measure reuse before the lookup. |
| 2026-12-23 | On [40 crossover rounds of each alternate query](benchmarks/results/goal/fieldhint48.md), prefetching the next slot compared to calculating just the address took 423.92 vs 417.51 ms across the four affected queries. In one order the ratio was 0.981× and in the other 0.955×. Distinct titles split wins 20–20 for 0.995×. The combined reader reached 1.716× summed DuckDB time over all 14. | The prefetch did not explain the earlier loss on titles. Check it separately from the offsets and reduced index. The gain on six original queries has not transferred to this workload. |
| 2026-12-23 | [Two readers compared to DuckDB separately](benchmarks/results/goal/solo48.md) over 32 passes each. The combined trial ran at 2.563× geometric, 2.117× summed and 2.282× median pass with 20/32 at 2×. The v47 control reached 2.263×, 1.968× and 2.088× with 17/32. For the trial, pooled forward summed medians missed by 11.9 ms and reverse cleared by 533.7 ms. The added four alone scored 1.922× summed and Q15 had the largest gap at 171.4 ms. | The trial is promising with only one reader on the main list. These independent rounds use separate DuckDB measurements. Avoid inferring the improvement between readers from these alone. Keep the unrelated 14 queries separate and continue on the remaining expensive paths. |
| 2026-12-23 | The [standalone pass view](PROGRESS.html) keeps 32 rounds per reader in four distinct sections. It can plot a single query, show all 18 measurements for a chosen pass and retain the selection on refresh. The [study](benchmarks/results/goal/solo48.md) and dashboard agree on pooled and directional figures. | Verified 64 passes and 1,152 pairs against raw rows. Checked all 18 query controls, selected points and restored views at widths of 1,380, 390 and 320 pixels without console errors. |
| 2026-12-23 | [First and immediate repeat](benchmarks/results/goal/twiceprefetch48.md) of each query in the 18-query sequence measured 1.914× and 2.254× summed on the combined trial. Charging both reached 2.000× with only 1.31 ms of margin on 7,613.87 ms, median 2.203× and 8/12 hits. [Two unchanged copies](benchmarks/results/goal/twicecontrol48.md) differed by 808.44 ms on 36 calls. [Repeated subtotals](benchmarks/results/goal/repeat-effects48.md) sped up 1.461× for the trial versus 1.368× for DuckDB. Trial read volume fell from 1,689 to 270 MiB, including 1,207 to 95 MiB for Q21. | The independent recalculation first mixed forward and reversed column positions. Re-keying by query and preserving attempt order reproduced all raw totals, geometric means and hits without editing any report. Do not attribute the difference between copies to engine changes. Track first calls separately. |
| 2026-12-23 | [Presence bit and record stride](benchmarks/results/goal/presence48-summary.md) compared three layouts for 40 rounds on 31 inputs each. Publishing the first scalar count with the record reduced the sum on the five main queries by about 4%. Q6 improved in both orders, Q15 did not. Dense records helped the generated 17-byte case by 1.09× and 1.13×. On [the alternate list](benchmarks/results/goal/alternate-sign48.md) the minimum stride with first publication took 534.5 vs 562.5 ms for v47 and 936.9 ms for DuckDB. | At 1.753× summed and 1.691× median pass this won only 13/24 against v47, both reached 2× in 5/24. Keep it as an experiment. Check the effect on the combined layout before recommending it. |
| 2026-12-23 | The [alternate scheduling trial](benchmarks/results/goal/fieldschedule48.md) crossed file and query orders over 24 calls per schedule and query. File-first took 539.22 ms summed, shared row groups 580.67 ms, DuckDB 911.61 ms. Workers opened eight files vs 64 on both original URL queries. The end-of-scan idle fraction rose from 15.6% to 22.5% on composite groups and from 17.9% to 20.6% on scalar DISTINCT. | Keep the file-first scheduler. Smaller assignments did not reduce these tails, and the minor-version gain reversed with input order. Test sharing a large page from an already open file with available workers. |
| 2026-12-23 | [Splitting the byte allocation samples](benchmarks/results/goal/record-work48.md) across v47, direct offsets with a smaller reducer, and that combination with prefetch found 17.4–23.6% at the unused tail store on composite original URLs and 22.7–26.9% on scalar distinct original URLs. The vector copy loop accounted for 2.8–4.8%. [Earlier experiments](benchmarks/results/goal/gap47-profile.md) moved the cost to a different store when omitting the tail. | Do not project savings by removing one instruction. Check actual page faults and elapsed times. Compare immediate discard with retained and reclaimable private pages under changing arguments, separate from fresh-process queries. |
| 2026-12-23 | On [38 inputs](benchmarks/results/goal/fused48-summary.md), the [scalar additions](benchmarks/results/goal/fused48-effects.md) took the six real DISTINCT times from 642.47 to 629.98 to 626.60 ms against 989.69 ms for DuckDB. Combined Q6 [minor faults](benchmarks/results/goal/fused48-faults.md) fell from 193,710 to 170,471. The final variant won Q6 20/40 and eight-shard URL 28/40. The 20 generated cases slowed in both orders, with 695.05 vs 674.33 ms pooled. [All 6,019,102 Q14 groups](benchmarks/results/goal/fused48-all.csv) and [33 failure witnesses](benchmarks/results/goal/fused48-witness.log) checked. | Retain direct-index-next as the comparison build. The full set of nine panel cases in this trial reached 2.14× summed before the scalar additions and 2.12× after both. Variation on unaffected queries is large relative to the gain. |
| 2026-12-23 | [Grouped DISTINCT writes](benchmarks/results/goal/append48-summary.md) | Retain v47. Q9 gained 2–3% across orders with ordinary write hints, Q14 gained 3–6% with streaming hints, and no variant won both on both orders. All three lost on the independent quantity case (7–14% more time with ordinary hints). [Fault and CPU counts](benchmarks/results/goal/append48-faults.md) show no reduction in touched pages. 32 boundary results, 16 deliberate failures, full output verified. |
| 2026-12-23 | [Idle workers on scalar DISTINCT](benchmarks/results/goal/lend48-summary.md) | One helper sped up eight-shard URL, Title, Referer and phrases in both orders and gained 4% and 9% on full Q6. [Up to three](benchmarks/results/goal/lendfields48.md) improved distinct original URL by 14% and 20% on the other eight shards, titles by 6% and 3%. Summed times on 14 repeated queries were 623.55 ms for v47, 596.91 for one, 587.27 for three, 585.50 for an earlier offer and 1,096.82 for DuckDB. Earlier offers lost 14% paired on reverse titles. [Page counts](benchmarks/results/goal/lend48-work.md) showed about 4% of first original URLs with helpers, and [kernel time](benchmarks/results/goal/lend48-faults.md) increased on full Q6. [821 answers, 33 rejections, two missed subtotals detected](benchmarks/results/goal/lend48-split.log). The first fixture mixed optional and required fields. The corrected fixture also tests rejection of that mix. Compare one and up to three at a common threshold with the combined reader. |
| 2026-12-23 | [Other 14 standalone](benchmarks/results/goal/otherSolo48.md) | All 896 paired results checked. On 32 independent passes with each reader, v47 reached 2.040× geometric, 1.736× summed and 1.759× median, with 10 hits. The trial reached 1.919× geometric, 1.743× summed and 1.705× median with 13 hits. The first and last v47 observations spanned 1.998–1.517× summed as host load rose sharply. Each has separate DuckDB observations. Keep all four studies and repeat on a steadier host. Inspect the load of a complete direction on the dashboard before interpreting a single pass. |
| 2026-12-23 | [Other 14 repeated](benchmarks/results/goal/standalone48.md) | The repeat started after one-minute load fell below 30, then unrelated iOS simulator activity coincided with load over 300. All 1,792 pairs across the two series are checked. The trial reached 1.682× summed and 1.604× median, v47 1.661× and 1.716×. Both had 18/64 passes at 2×. Original URL with search engine exceeded the budget in 8/8 directions for each reader. Its +71.23 ms accounts for most of the trial's net +121.1 ms. The two individual series, guest resource use, host load and dates remain available. This is not a quiet-host confirmation. |
| 2026-12-23 | [First grouped helper failure](benchmarks/results/goal/share48-first-split.err) | A lost first claim wrote the owner's page-end pointer into the child's row cursor. A trace on generated data identified store 12119. One run returned wrong counts and others rejected with a failed helper. Rebased X14 together with the cursor in the grouped and combined readers. The [forced loss and stale-end tests](benchmarks/vm/share_check.sh) now precede timing. [410 results matched, 56 stopped, two bad totals detected](benchmarks/results/goal/share48-split.log), with [static checks](benchmarks/results/goal/trials48-cursor-fixed.log). v47 and the earlier scalar results are unchanged. |
| 2026-12-23 | [Grouped page sharing](benchmarks/results/goal/share48-summary.md) | After the cursor fix, one helper gained 5–6% on eight-shard Q14 and 9–11% on Q15. At full scale Q14 split by order, Q15 gained 3% and 10%. [Work counters](benchmarks/results/goal/share48-work.md) put three helpers at a median of zero rows on Q15 under file scheduling. On [the other fields](benchmarks/results/goal/sharefields48.md), one helper gained 5–7% for original URLs with search engine, just 0.6–2.6% on the sum of 14 medians. Three slowed country and OS by 7–8% in both orders. Retain scalar help for the combination study and leave grouped sharing out for now. |
| 2026-12-23 | [Three local campaigns](benchmarks/results/goal/v47-pooled.md) with [all positions and load](benchmarks/results/goal/v47-three-variation.md) | Third core 2.483× summed, expanded 2.227×. Over all six directions per query, core 2.346× summed, expanded 2.131×. Full script comparison caught an addition of two synthetic branches. The original and current archived checksums are explicitly verified before comparing all code outside those branches. Complete-pass and unrelated-query scores remain separate. |
| 2026-12-23 | [Deferring long keys](benchmarks/results/goal/deferred48.md) | A single-page reference for keys ≥32 bytes could save at most 280 of 339 MiB on original URLs on the last eight shards. Even assuming no false matches, resolving exact duplicates would re-decode 85% of the column. For titles, saved 55% and replayed 93–94%. For original URLs ≥1 KiB, 81 MiB saved for 9% replay, while the four other fields saved at most 4.4% apiece. Keep the one-pass approach. Both DuckDB counts and 252 small test layouts were checked. |
| 2026-12-23 | [Long-key dispersion](benchmarks/results/goal/vector48-buckets.md) | At 4,096 distinct keys, the vector design reduced the worst starting-slot load from 32 to 4 across 6,158 structured inputs. On 48 inputs, distinct strings still produced identical full hashes. Exact equality stays mandatory. Test a second finalizer before choosing any of the vector readers. |
| 2026-12-23 | [Reclaiming record pages](benchmarks/results/goal/reclaim-pressure48.md) across [18](benchmarks/results/goal/reclaimMain48.md) and [14](benchmarks/results/goal/reclaimOther48.md) queries | All 4,608 calls matched. In this separate six-reader study installed v47 reached 2.158× summed and 2.263× at the median of 24 passes on the main list, 1.733× and 1.732× on the other list. Keeping the record pages instead of immediate discard reduced faults by about 518k per two main passes in 11 valid pairs, but guest read volume grew by a median 675 MiB for 12 pairs and only 5 ran faster. On the 14, saving 359k faults saved only 4 ms at the median. Excluding final block B5 would flip reclaimable vs immediate discard from 1.079× to 0.883× on the main list. Keep the full results and leave the release alone. |
| 2026-12-23 | [Guest counters](benchmarks/results/goal/fault-check48.md) | Four inconsistent fault deltas among 363,355 archive records in 514 files, including derived tables and warmups. Three occur in memory experiments, one in an older diagnostic. The paired report omits only the affected fault metrics and includes every elapsed time. Future worker-width runs require cumulative readings and retry the counter snapshot outside the timed region. [Thirty controls](tests/check_crew_counters.py) and the [paired report checks](tests/check_reclaim_pressure.py) passed. These are guest telemetry issues across engines, with no evidence of a DuckDB defect. |
| 2026-12-23 | [Worker inheritance](benchmarks/results/goal/idle48.md) | On the next DISTINCT scan, running the previous filter with separate workers instead of serially added 87,172 minor faults on original URLs and 46,008 on titles across eight pairs each. Excluding the idle workspace from separate processes reduced those differences to −11 and +24. Resident memory remained about 341 MiB. The restore and exclusion failure controls both returned exact results. Test throughput in the changing-query driver. |
| 2026-12-23 | [Post-query resident pages](benchmarks/results/goal/areas48.md) | Each of 32 queries matched DuckDB twice. The first six-case check had to be repeated after the diagnostic shell loop used a label overwritten by a column name. The output mismatch guard caught it. At offsets 32, 160 and 288 MiB a total cap of 96 MiB covers at most 225 MiB of repeated pages on the other 14, against 226 MiB with twice that cap. The same caps cover 185 vs 204 MiB on the main 18. This is an upper bound on overlapping residency. Test byte initialization and actual time before any retention. |
| 2026-12-23 | [Parallel scaling](benchmarks/results/goal/crew48.md) · [launch checks](benchmarks/results/goal/crew48-check.log) | Keep eight workers. In both directions together against fixed DuckDB 8, four, six and eight reached 1.502×, 1.944× and 2.260× summed on the main 18, and 1.264×, 1.577× and 1.799× on the other 14. Six workers used 17% less CPU on the latter and took 14% longer. Even though four reached 1.816× against DuckDB 4 on the other fields, that measures a slower reference. Only four queries favored six over eight in both orders and none favored four twice. Counted launches, 480 correct results and 144 clean failures. Rechecked 4,608 timings and rejected four damaged reports. |
| 2026-12-23 | [Exact top ten with a missing observation](benchmarks/results/goal/topk48.md) | Withhold at most the first eligible PLAIN row per bucket. Recover candidate counts using the exact bytes and measure. The 2²¹ bucket model at 32 B saves 179–180 MiB net of an 8 MiB directory on OriginalURL + SearchEngineID (last eight shards). Replay 9 rows and 6.46–8.20 MiB of pages. On the mixed sample it saves 148–150 MiB at 7.05–7.26 MiB replay. Title + OS also benefits. SearchPhrase and short countries give little or negative savings. This is a storage bound only. All 120 model cases check complete ties against exact counts, all 10 rankings match DuckDB, the original URL result also agrees with the VM digest and 330 independent small cases pass. Investigate simpler exact certification before building arbitrary page replay. |
| 2026-12-23 | [Idle memory](benchmarks/results/goal/idle48.md) · [other 14](benchmarks/results/goal/idleOther48.md) · [high-load 18](benchmarks/results/goal/idleMain48.md) | On the other 14, excluding idle records reached 1.941× summed and 1.874× by median pass. Median savings were 86,284 child faults and 87.25 ms per two-list session versus retaining records, but the matched no-op advice control split 6/12 at 0.996×. Peak RSS near 341 MiB. On the main 18, peak load reached 364, v47 and idle reached 2.825× and 2.661× at the median. Preserve and repeat per item 188. Passed 4,333 consecutive answers, 1,102 terminal errors, mutation controls, 75 changes per reader and both 28-million-key capacity exits. Both complete session matrices and pilot total 5,328 checked replies. |
| 2026-12-23 | [Exact top K without locators](benchmarks/results/goal/proof48.md) | All 18 reference rankings agreed with DuckDB. At 256 bytes the model dropped the first eligible row per bucket. It could certify 94 of 120 changed top K results. The other 26 needed a second read of 2,537 MiB of compressed data across attempts. For K=10, it would save 157 MiB for original URLs on the last eight shards but rebuild 167 MiB of title records on the same sample. A 512-byte minimum still needed retries for K=32 and 63. Keep this offline. Avoid a second full scan on failure. |
| 2026-12-23 | [One extra worker](benchmarks/results/goal/blend-helper-effects.md) · [other columns](benchmarks/results/goal/blendfields48.md) | On seven real string DISTINCT cases one helper lowered summed time from 684.07 to 639.44 ms in the combined reader, 1.589× DuckDB. On the other set the Mac reached a load of 124.50 in the reverse direction and swapped out 4,546 MiB. Keep and flag the run. Repeat before deciding. |
| 2026-12-23 | [Idle workspace repeat](benchmarks/results/goal/load48.md) | Same 18 queries and six engines, all 5,184 answers in the original and repeat checked. Peak Mac load fell from 364.03 to 35.78. With idle pages excluded from unrelated forks the median paired pass was 2.485× DuckDB (20/24 at 2×), down from 2.661× (19/24). Summed rose from 2.547× to 2.589×. Median wall times increased for DuckDB, v47 and the idle reader. Against discarding, the idle session gained 1.553× in order A but lost at 0.876× in B. Keep both series, with the smaller [other queries](benchmarks/results/goal/idleOther48.md) still short. Compare two live processes in isolation. |
| 2026-12-23 | [Quieter comparison](benchmarks/results/goal/blend-repeat-effects.md) of one helper on the other 14 queries | Peak Mac load fell to 16.51 and 16.39. In 40 fresh paired observations, adding one helper to the direct reader improved both orders on original URLs (1.036× and 1.061×) and titles (1.082× and 1.056×). Summed medians on these two fell from 170.46 to 156.67 ms. The other 12 cost 7.28 ms more and the combined reader reached only 1.721× DuckDB. On [the original run](benchmarks/results/goal/blend-helper-effects.md) these two gained 1.051× but the whole set slipped 1.4% vs direct. Compare three helpers before committing to whole passes. |
| 2026-12-23 | [Startup](benchmarks/results/goal/pool48-reserve.log) and [first split checks](benchmarks/results/goal/pool48-paths.log) | The guest refused 5,248 MiB in one request. Eight requests succeeded and the checkout trap fired. A separate-address-space worker then failed to start on the very first parallel prefix or substring query. The clone diagnostic preserved syscall 220 and errno 12 before waiting, which otherwise replaced the error with ECHILD. Serial and shared-address-space queries still matched. Keep these readers out of timings. Test excluding the scratch areas and clearing their private pointers on fork with full rollback on either advice failure. |
| 2026-12-23 | [One or up to three helpers](benchmarks/results/goal/many-helper-effects.md) | In 40 pairs the extra helpers changed summed medians on seven real scalar DISTINCT queries from 665.19 to 660.71 ms and on the other 14 from 531.01 to 529.18 ms. Original URLs and titles together were 0.26 ms slower. On nine generated inputs the ordering reversed with query direction. Advance the one-helper combination for simplicity. Recheck under changing requests where reusable memory may affect the trade-off. |
| 2026-12-23 | [One helper across complete passes](benchmarks/results/goal/helper-passes48.md) | The combined CLI won 13/24 passes on each workload. On [18](benchmarks/results/goal/main-lend48.md) it measured 2.178× summed and 2.210× median pass (14/24 at 2×), versus 1.958× and 2.040× for v47. Q14 improved 1.38× paired despite using no scalar help. Q6 improved 1.071× overall but regressed sharply in A. On the [other 14](benchmarks/results/goal/alternate-lend48.md), 1.766× summed and 1.711× median (4/24) still leave 65.0 ms by sum. [Boundary](benchmarks/results/goal/blendhelper48-bound.log), [result and error cases](benchmarks/results/goal/blendhelper48-exact.log) and [independent fields](benchmarks/results/goal/blendhelper48-alt.log) passed. Retain all observations and repeat. |
| 2026-12-23 | [Fork diagnostics](benchmarks/results/goal/pool48-fork.log) and [300 replies](benchmarks/results/goal/pool48.md) | Eight 656 MiB private scratch reservations merged with other memory into one charged 6,689,792 KiB area. A private worker failed at clone with ENOMEM on a guest with 5,185,620 KiB and zero swap. Four reservations worked. Excluding all 5,248 MiB on fork and wiping just the pointer-directory page preserved both worker modes and recovered from both forced advice failures. Poisoning 96 MiB of old bytes kept exact results. The 24 and 96 MiB limits reduced median minor faults per ten requests by 5.1% and 6.1% relative to reset. Measure latency before drawing conclusions. |
| 2026-12-23 | [Protecting repeated lengths](benchmarks/results/goal/length48.md) | All 18 rankings agreed with DuckDB. A stronger proof checked the upper count of every uncertain group. At a 256-byte minimum, keeping a key when its length repeated on the same page cut full retries from 20/120 to 2/120. The optimistic space gain on original URLs fell from 157 to 35 MiB. A one-byte length index prevented retries but lost space overall. A 512-byte test without protection passed here yet lost memory on titles and the separate original URL sample. Flat inputs can force a full retry. No general implementation. |
| 2026-12-23 | [Grouped DISTINCT storage](benchmarks/results/goal/log48.md) | All 220 replies passed, including poisoned blocks, different schedules, forced capacity, fallback and malformed input after success. On the second Q9 the new log had 115,410 child minor faults compared with 201,800 when discarded, at a cost of 341.47 MiB kept in the log. Only elapsed time will tell whether the memory is worth retaining. [Changing requests with idle helpers](benchmarks/results/goal/borrow48-work.log) also passed 792 replies and 24 terminal failures. All four forced stops required a genuine first occurrence by a helper. |
| 2026-12-23 | [Pooling decoder memory](benchmarks/results/goal/pool-changes48.md) | All 4,608 full workload calls verified, plus the [pilot](benchmarks/results/goal/poolPilot48.md). Against identical virtual reservations with no retained contents, the larger pool won 8/12 two-pass sessions on the other 14, but just 3/12 on the 18. It avoided about 72k and 61k child minor faults per pass and added 51 and 49 MiB to the median post-reply peak. Full-list speed over DuckDB was 1.712× on the [smaller workload](benchmarks/results/goal/poolOther48.md) and 2.222× on the [larger](benchmarks/results/goal/poolMain48.md). Keeping virtual space alone helped on the 18 but split by order on 14. Keep the normal disposable scratch. |
| 2026-12-23 | [One helper, two independent comparisons on the 18](benchmarks/results/goal/lent-main48.md) and [the other 14](benchmarks/results/goal/lent-other48.md) | The combined CLI won 25/48 paired passes against v47 on each workload. It reached 2.245× summed and 2.398× median pass on the 18, 1.747× and 1.754× on the other 14. On each workload the effect reversed with query order. Compare directly to the version with the same grouping changes and no helper. |
| 2026-12-23 | [Host activity across 372 passes](benchmarks/results/goal/orders48.md) | On the 18, v47 took 4.95 s at lower host load and 5.68 s at higher load, yet its median of paired order speeds went from 1.857× to 2.055×. On the 14 the direction reversed, 1.754× to 1.688×. The third reader, cache and time of day also vary. Keep all load levels, absolute times and counts. The [pooled pass medians](benchmarks/results/goal/distance48.md) remain 1.979× and 1.713×. |
| 2026-12-23 | [Memory inheritance and grouping](benchmarks/results/goal/resident-changes48.md) | Across 4,608 checked replies, excluding idle memory in the combined reader saved 42,288 minor faults per pass and won 10/12 sessions on the other 14. On the 18 it saved 196,102 faults and won 7/12. The combined reader scored 2.209× summed and 2.060× median pass on the 18, 2.048× and 2.021× on the other 14. It beat reuse alone in 5/12 and 7/12 sessions respectively. Reuse alone cleared summed 2× in all four directions and won one more or two more individual passes at that threshold. Compare both on a second independent run with the two helper counts. |
| 2026-12-23 | [One helper or three with record reuse](benchmarks/results/goal/borrow-changes48.md) | The four [contribution checks](benchmarks/results/goal/borrow48-work.log) saw real work. Both [one](benchmarks/results/goal/borrow48-lend.log) and [three](benchmarks/results/goal/borrow48-pages.log) passed 4,333 consecutive requests and 1,102 terminal cases. One helper won 9/12 sessions against the grouped reader without help on the other 14, 1.253× for the two helped fields and 2.336× summed against DuckDB overall. It won 4/12 on the 18, 2.561× summed, 2.289× on a median pass. The largest slowdown was on the 17 queries without observed contributions, with an additional 5,435 ms of guest CPU time. Check both readers with one long-lived DuckDB. Do not infer a gain for three helpers. |
| 2026-12-23 | [Reusing the grouped DISTINCT log](benchmarks/results/goal/log-changes48.md) | Against reuse of key records alone, retained pairs saved 91,620 minor faults per 18-query pass but raised resident memory by 338.7 MiB, added 416.9 MiB of guest reads and lost 9/12 sessions. The 18 ended at 1.890× DuckDB summed and 1.876× at the median pass. The other 14 reached 2.393× and 2.447× at a cost of 83.0 MiB. Keep this log temporary. All 4,608 calls passed. |
| 2026-12-23 | [Four changing requests](benchmarks/results/goal/session-example48.log) | Running [the example](examples/session.sh) from a second working directory produced four complete replies, the 50,160-byte grouping reader matched its archived digest and DuckDB 2.0.1 confirmed both scalar predicates, the tied CA and US distinct groups and the repeated first request. Use one caller with trusted inputs. This is a smoke test. |
| 2026-12-23 | [Pooling all two-pass sessions that retained only idle records](benchmarks/results/goal/session-pool48.md) | Over five 18-query studies, summed 2.382×, median pass 2.525× and 85/120 at target. Four other 14 studies reached 2.059×, 2.054× and 55/96. The median pass stayed above target when omitting each study once, but the lower summed result on the other 14 was 1.975×. The corresponding CLI ratios were 2.382× and 1.817× summed. Compare steady-state connections separately. |
| 2026-12-23 | [Direct CLI comparison](benchmarks/results/goal/help-compare48.md) | On the 18 adding the helper won 11/24, slowed the typical pass by 199 ms and shifted summed speed from 2.083× to 2.115× DuckDB, with medians of actual passes at 1.901× and 1.826×. On the other 14 it won 17/24, saved 48 ms per pass and raised summed speed from 1.725× to 1.863×. The previously helped queries gave 1.096× on Q6 and 1.148× on the two other fields. The remaining twelve also changed by 1.082×. This direct comparison adds no v47 observations. Keep the worker experimental while testing the direct reader on other optimizations. |
| 2026-12-23 | [Connected warmup stopped on URL](benchmarks/results/goal/connection-labels48.md) | Q37 and Q38 each overwrote an earlier reference in the harness. All 18 original reader answer digests matched in sequence. Scoped the column name locally and retained the incomplete warmup. Rechecked the two complete studies against the original scripts, both synthetic control sets with the corrected driver and 32 distinct case labels. This is a benchmark error. |
| 2026-12-23 | [CLI](benchmarks/results/goal/sample48-selection.json) and [session](benchmarks/results/goal/sample48-open-selection.json) choices frozen at 19:14 UTC | Keep v47 installed. Direct offsets, the compact reducer and prefetch beat v47 on 35/48 passes of the [18 queries](benchmarks/results/goal/target48.md), but only 27/48 on the [other 14](benchmarks/results/goal/transfer48.md). [Complete outputs](benchmarks/results/goal/combined48-exact.log), [pair tests](benchmarks/results/goal/combined48-pairs.log), [ties](benchmarks/results/goal/combined48-ties.log) and [damaged input](benchmarks/results/goal/combined48-direct.log) passed. Keep that CLI opt-in. Pick record reuse without extra helpers for the open session. Changing host load can reverse the apparent winner. Park the remaining variants. |
| 2026-12-23 | [Open processes, 18 queries](benchmarks/results/goal/warm-expanded48.md) and [other 14](benchmarks/results/goal/warm-other48.md) | Reusing record pages reached 1.947× summed and 1.994× median pass on 18 (12/24), then 1.990× and 2.162× on the other 14 (14/24). Relative to each run’s DuckDB, [release on 18](benchmarks/results/goal/open-full48.md) measured 2.031× and 2.142×, [release on 14](benchmarks/results/goal/open-other48.md) 1.699× and 1.637×. Timing the 18 with reuse, the sum changed from 2.295× when ZeroLang went first to 1.720× when DuckDB did. Record retention was about 511 and 341 MiB after replies. No universal 2× result. |
| 2026-12-23 | [CLI on the two additional file lists](benchmarks/results/goal/sample48.md) | Each set has 8,000,000 rows. v47 measured 1.547× summed and 1.528× median pass on adjacent shards, 1.883× and 1.863× on spaced ones. The frozen CLI gave 1.690× and 1.739× on adjacent (4/24 at 2×), 1.851× and 1.866× on spaced (9/24 at 2×). It beat v47 in 17 and 12 passes. Keep the existing default and both orders. Different inputs in one dataset cannot demonstrate generalization to another host. |
| 2026-12-23 | [Session on adjacent shards](benchmarks/results/goal/sample48-live-adjacent.md) and [spaced shards](benchmarks/results/goal/sample48-live-spaced.md) | The fixed reader measured 1.971× summed and 2.052× median pass on adjacent (12/24 at 2×), 1.859× and 1.890× on spaced (7/24). Referrer contains reached 3.347× and 3.569×. Grouping by URL and search engine fell from 1.512× to 0.812×. Verified 1,456 replies including warmup, both directions, all input digests and the two CLI schedules. Session peaks after replies were 409 MiB and 159 MiB. Stop local tuning. |
| 2026-12-23 | [Installed build](benchmarks/results/goal/consolidated-layout.log), [experiment checks](benchmarks/results/goal/consolidated-trials.log), [CLI](benchmarks/results/goal/frozen-cli.log), [session](benchmarks/results/goal/frozen-example.log) and [dashboard](benchmarks/results/goal/consolidated-dashboard.log) | The three selected digests matched. The layout checks rejected the historical overlap and each incorrect allocation path. Both CLI caches, a missing column, tied results and the four-request example passed. Verified 303 dashboard entries and all 47 historical version positions with the v6 gap preserved. Checked six file comparisons and 96 connected passes in Chrome at 1380, 390 and 320 pixels, including the 0.06 MiB idle reading. Local study closed with v47 installed. |
| 2026-12-23 | [ZeroLang proofs](verification/README.md), [receipts](benchmarks/results/verification/receipts.jsonl) and [emulation](benchmarks/results/verification/results.json) | 25 specifications produced 27 verified receipts for two complete kernels, 14 shared ranges and two experimental index ranges. 4,678 independent emulations passed. The missing ELF stack declaration and the SIMD decoder gap remain open. No reader bytes or performance scores changed. |
| 2026-12-23 | [SQL prompt and GitHub examples](README.md#query-parquet-files-hosted-on-github) | The two synthetic shards cover 100,000 rows. A threshold crossing the file boundary returns 49,756 qualifying rows and a sum of −1,285. Downloads finish and pass verification before the reader starts. |
| 2026-12-23 | [Additional proofs](verification/README.md#counting-and-literal-search) and [verification audit](publication/evidence.py) | Totals are 34 successful receipts, 13 refuted controls and 8,966 emulator executions. The new proofs cover run counting, a bounded store, search positions and the suffix loop. They retain the original ELF limitations. |
| 2026-12-23 | [Measurement audit](publication/method.md) and [answer checks](publication/replay.json) | All 18 answers matched. Q21 accounted for 38.4% of summed time saved. In each of three campaigns, the summed score fell below 2× for DuckDB-first pairs and exceeded 2× for ZeroDuck-first pairs. Preserve all 864 pairs and change the schedule only in a future independent test. |
| 2026-12-23 | [Read-only SQL](engine/sql/README.md) and the [original statements](benchmarks/results/sql/archive.tsv) | Completed the SQL frontend and analytical SELECT milestones. All 18 execute in a 57,008-byte ZeroLang image with no external query engine. The public prompt and one-shot launcher passed all 72 checks over both ways to name the input. |
| 2026-12-23 | [Q9 worker comparison](benchmarks/results/sql/change.csv) and [page traces](benchmarks/results/sql/plan-trace.log) | Retaining a possible NULL group disabled two optimizations. Check the all-defined premise on each page and preserve the predicate endpoint when copying a worker frame. With the first fix already active, the worker change reduced Q9 medians from 493 to 285 ms. Both SQL builds matched DuckDB. |
| 2026-12-23 | [SQL proofs](benchmarks/results/sql/release-proofs.json) and [generated shards](benchmarks/results/sql/release-fixtures.json) | Seven local proofs, 28 solver checks and 1,308 bounded executions of the same snippets. Both page rules were refuted without the required premise. Five seeds gave 1,180 matching SQL calls and 260 expected rejections. The ELF scan still stops at inline data at byte 976. |
| 2026-12-23 | [SQL vs DuckDB](benchmarks/results/sql/README.md), [six engine orders](benchmarks/results/sql/release-cross.csv) and [the other 14](benchmarks/results/sql/other.csv) | With SQL text on both sides, 864 release pairs scored 2.063× summed and 2.697× geometric. Q21 accounted for 37.8% of the savings. Three engines gave SQL 2.305× and v47 2.281× against the same DuckDB calls, then 1.971× and 2.159× for the complete-list medians. All 14 additional answers matched but summed speedup was 1.812×. Keep the comparison fixed and expand expression support next. |
| 2026-12-23 | [Read SQL capabilities](engine/sql/CAPABILITIES.md) and [example results](benchmarks/results/sql/capabilities.json) | The same 38 DuckDB-valid examples gave one match on the v47 SQL prompt and 14 on the current reader. Docker and the Apple guest agreed. The rest are explicit boundaries for future phases. Keep this list separate from the 18-query timing target. |
| 2026-12-24 | [Packed sizes](benchmarks/results/sizes/history.csv) and [dashboard](PROGRESS.html#size) | Measured eight prototypes, v1–47, five SQL builds and five separate experiments. SQL added 8,268 bytes over v47 (+16.96%). The DuckDB 2.0.1 Linux ARM64 CLI is 1,325× as large as the 57,008-byte SQL reader on disk, or 1,000× by file bytes in load segments. The shell and feature sets differ. |
| 2026-12-24 | [Whole-reader checks](verification/reader/README.md), [site report](benchmarks/results/verification/reader.json) and [receipts](benchmarks/results/verification/reader-receipts.jsonl) | Separated 19 literal pools and preserved all 18 SQL results. ZeroLang 0.17.0 still blocks the proof. Static inventory found 37 decoder and 210 proof policy refusals. Even the first SQL call has no model. Five alternate reductions proved locally, an unbounded count was refuted and 2,593 emulator executions passed. |
| 2026-12-24 | [Count timing and traces](benchmarks/results/verification/aggregate/README.md) | Only six queries reached the substitutions. Q14 and Q15 accounted for 85% of a misleading full-suite gain with neither reaching a changed site. Retest of those six gave 112.339 ms on release, 112.128 ms on the trial and 297.435 ms on DuckDB. Removing the aggregate vector loop took 21–74% longer. Keep the loop and unchanged release. |
| 2026-12-24 | [ZeroLang #847](https://github.com/vercel-labs/zerolang/pull/847), [proofs](verification/reader/PAIRWISE.md) and [remaining work](#whole-reader-verification-roadmap) | Two fresh runs agreed on all 11 local proofs and 32 conditions. The new model covers 16 original instruction sites. The decoder still rejects 21 positions and policy rejects 210. The next separate-layout refusal is `SSHLL` at PC 4573. Keep the release unchanged and the end-to-end proof gate closed. |
| 2026-12-24 | [Aggregate inner joins from SQL](engine/sql/README.md#inner-joins) matched 400 DuckDB queries at each of two seeds. The [full-table test](FIXED.md) caught a lost NULL group at the cap. | Bind a single dimension or self-join one fact file. Carry exact multiplicity through a signed 128-bit sum. Check [both entry points](benchmarks/results/sql-joins/join-cli.log). |
| 2026-12-24 | [Five join builds](benchmarks/results/sql-joins/README.md#where-time-went) moved from 0.95× to 1.58× summed against DuckDB. Range checks improved nine joins 1.62× and direct group lookup improved seven joins 1.56× versus their predecessors in the same trials. | Choose by the selected dimension keys and multiplicity. Preserve worker state across file claims. Use hashing when the stronger conditions fail. |
| 2026-12-24 | [Removing one key](benchmarks/results/sql-joins/README.md#keeping-holes-in-the-lookup-table) forced a full hash probe. Keeping a zero in the map for a missing key improved all six affected queries, 1.47× summed, for 112 additional bytes. | Keep the existing span bound. Compare two readers in the same trial to distinguish improvements from changes in host load. |
| 2026-12-24 | [Single-table controls](benchmarks/results/sql-joins/README.md#effect-on-single-table-reads) on the join reader measured 2.28× summed on the original 18 queries and 1.60× on the other 14. Median complete passes were 2.19× and 1.62×. | Keep the earlier results tied to the frozen image. Both solvers agreed on 59 conditions in [24 local join proofs](verification/README.md#sql-inner-joins). The reports reproduced from a clean source tree. |
| 2026-12-24 | [Instruction profiles](benchmarks/results/footprint/README.md) reached 2.63% of DuckDB's available instruction positions across 22 statements. Its 18 joins dispatched 1.90× as many instructions as ZeroDuck and took 1.58× as long on the separate native clock. | Track file size and performance independently. The new join kernel never ran on the four single-table controls. On the unique-key taxi join DuckDB dispatched fewer instructions but took longer. Check native cycles, stalls and worker balance before attributing that difference to a specific bottleneck. |
| 2026-12-24 | [Native profiles](benchmarks/results/sql-join-profile/profile.md) placed 87.5% of supplier worker samples in Snappy. Sharing row groups cut finish spread from 106 to 2.6 ms. [Two instruction changes](benchmarks/results/sql-join-profile/combined/) took 18 joins from 1.56× to 2.50× against DuckDB in the same run. | Test the decoder separately. Use whole-file claims when many paths already supply enough parallelism. |
| 2026-12-24 | [Scheduling, decoder and output buffer](benchmarks/results/sql-join-profile/README.md) measured 2.48× and 2.62× with unchanged size. Excluding short controls gave 2.40× and 2.55×. [Adaptive grouping](benchmarks/results/sql-join-profile/switch/) cut grouped lineitem from 128 to 79 ms but cost 1–5% on sorted keys. | Keep the CLI unchanged. Prioritize the first two changes, batch large results and keep the adaptive path experimental. Both scalar rewrites regressed the sweep. |
| 2026-12-24 | [Twelve extra queries](benchmarks/results/sql-join-profile/check-extra/) measured 2.55×. The missing supplier case improved from 0.72× to 1.44×. [Decoder alone](benchmarks/results/sql-join-profile/decoder-only/) reached 2.12× on the original 18. | Adopt decoder reuse first when preparing a release. The gain held with both schedules. Keep the machine-dependent policy separate. |
| 2026-12-24 | [Worker accounting](benchmarks/results/sql-join-balance/README.md) agreed on a more even distribution for DuckDB than the current CLI on nine of ten longer joins. Without probes the experimental reader and DuckDB used 7.67 and 7.66 busy CPUs. The candidate used 60% less CPU time, finishing in 644 versus 1,612 ms by summed medians. | Expect about 0–2% more from load balancing on this mix. The 20% projected-idle rule saved 8.6% and 4.9% on two eight-CPU layout runs but cost 1.4% at four. Keep the CLI unchanged. |
| 2026-12-24 | [Two clients](benchmarks/results/sql-join-balance/README.md#when-two-queries-compete) with four workers each narrowed finish gaps from about 5% to 1–2% for both engines. Burst rates rose 3.3% for the candidate and 8.3% for DuckDB. | Compare worker counts before pinning workers. Pinning alone changed candidate throughput by +9.0% and −2.8% in the two orders. The guest cannot establish physical cache sharing. |
| 2026-12-24 | [Buffered reader promoted](benchmarks/results/sql-promotion/README.md). The same 82,576 bytes cut join time by 37.3% in a matched run. The repeat gave 2.62× vs DuckDB, the primary single-table panel 2.04× and the additional 14 queries 1.62×. Five seeds passed. An initial 14.7% single-table loss did not repeat in the swapped-name comparison. All 64 diagnostic answers matched. The previous CLI remains selectable with `ZERODUCK_SQL_READER=baseline`. |
