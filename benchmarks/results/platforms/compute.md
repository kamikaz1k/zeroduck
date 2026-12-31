# Indexed reads, recovery and a shared worker pool

30 December 2026 · [Reproduce or audit](../../platforms/README.md#reproduce-the-direct-worker-tests) · [Earlier runtime trials](README.md) · [Real R2 through the Mac relay](../elastic/README.md) · [Protocol checks](../../../verification/scatter/README.md)

**The connection to storage changes which optimization matters.** With
a fast local store and four workers, the indexed top ten took **251 ms
in ZeroDuck and 311 ms in DuckDB**. Adding a simulated 25 ms per GET
and sharing 32 MiB/s brought both engines to **3.71–3.72 seconds**.
The extra two workers saved 798 ms for ZeroDuck over two workers, while
total active worker time rose by 4.03 seconds. Remote testing becomes
useful when those workers can get independent bandwidth or experience
different failure modes.

## What ran

All **8,916 timed indexed answers** matched. The 540 individual reads,
40 link trials, 5,200 mixed requests and 3,136 queue tests used unique
invocation IDs. Across those local measurements the store served
**125,724 GETs and 195.74 GB**, and worker messages added **1.29 GB
(0.66%)**. Queries made **zero storage writes**. These totals cover
the timed trials only. Warm-up and recovery checks are separate.
The [audit](../../platforms/compute_results.py) compares the plan,
file coverage, request counts and bytes across repeated queries. It
also checks that each engine produced the same partial results for a
query regardless of scheduling.

One Apple Silicon host ran an isolated Linux ARM64 coordinator and four
worker containers. Each got one CPU, 256 MiB RAM, zero swap, 340 MiB of
tmpfs charged against RAM, one thread per SQL execution and 48 MiB of
spill space per SQL stage. A separate service exposed the input over
HTTPS. The workers had no shared input mounts. The harness checked the
five containers' identities, limits and OOM counters before and after
each experiment. These are ceilings. Worker time sums elapsed time on
active tasks, including downloads. It can exceed user latency.

* Both engines use the same index, plan of selected ranges, compressed
  task protocol and scheduling limits. The coordinator reads the index.
  Workers fetch only assigned Parquet ranges and send counts directly
  to the coordinator. The final merger orders and limits the complete
  groups. Queries made **zero object writes**.
* In ZeroDuck, ZeroLang handles the supported SQL, range selection and
  aggregate execution. Python manages the store, transport, scheduler
  and optional disk journal. The comparison runs **DuckDB 2.0.1** for
  worker and final SQL in that same framework. It measures the cost of
  changing the SQL engine inside this pool. It cannot predict the speed
  of a stock DuckDB client with its own scan planner.
* Times include selection, SQL processing, reads, result verification
  and merging, with the containers already running. The local HTTPS
  service checks byte ranges and versions. It cannot establish R2
  authentication, cloud latency or provider billing. The network model
  adds fixed delay before every response and caps aggregate body bytes
  in 128 KiB chunks. It leaves the coordinator-to-worker link local.
* The 45 original CELLxGENE Parquet files contain **1,347,714,137 rows**
  in **3,603,055,378 bytes**. Every file hash and the index root were
  verified against the existing capture. The [input
  builder](../../platforms/direct_fixture.py) changes only the storage
  mode in the pin. These are physical data, separate from the logical
  petabyte file-count stress tests.

## S14 · Direct range reads

The [local](direct-local.json.gz), [delay](direct-delay.json.gz) and
[shared-link](direct-shared.json.gz) runs produced **540 timed correct
answers** across a miss, a rare hit and a top ten. Both engines ran in
alternating order for each setting. The verifier checks the full answer
against independent references and the planned ranges, task count and
byte totals against the [earlier physical run](../elastic/measurements.json).
The local mirror makes the workload repeatable without another remote
scan. The separate direct R2 run requires a bucket-scoped read-only
S3 signing key. [Six offline requests](../../platforms/check_direct_sdk.py)
checked the real SDK's request shape and the worker's exact range and
version headers using synthetic settings and simulated HTTP responses.
Provider acceptance remains untested.

```sql
SELECT cell_id, COUNT(*) n FROM t WHERE feature_id=2085
GROUP BY 1 ORDER BY 2 DESC, 1 LIMIT 10
```

Median end-to-end milliseconds for this query follow. Each cell gives
**ZeroDuck / DuckDB**.

| Storage service | Trials per cell per engine | 1 worker | 2 workers | 4 workers |
|---|---:|---:|---:|---:|
| Local HTTPS | 20 | 564 / 815 | 369 / 492 | 251 / 311 |
| Add 25 ms per GET | 5 | 1,964 / 2,240 | 1,234 / 1,365 | 800 / 882 |
| Also share 32 MiB/s | 5 | 7,242 / 7,239 | 4,514 / 4,576 | 3,716 / 3,712 |

At four workers, ZeroDuck spent 10.93 of 11.39 worker-seconds fetching
ranges on the limited link. The payload alone needs **3.02 seconds** at
32 MiB/s. Even eliminating every other cost could only make the 3.72 s
median about 1.23× faster at the same byte count. A miss needs no worker
and a rare hit uses just one. Additional slots do little in either case.
The dashboard shows p95 only for cells with at least 20 observations.

### Network cost

| Indexed case | GETs | Index bytes | Parquet bytes | GET cost per million queries |
|---|---:|---:|---:|---:|
| Absent key | 1 | 471 | 0 | $0.36 |
| Rare feature | 6 | 82,427 | 2,522,826 | $2.16 |
| Top ten | 48 | 259,075 | 101,013,714 | $17.28 |

The counts were identical for one, two and four workers. The estimate
uses [R2 Standard pricing](https://developers.cloudflare.com/r2/pricing/)
at $0.36 per million Class B operations before free allowances and
rounding. It excludes compute, storage, network services and retries.
**No R2 bill arose from these local runs.** The top ten returned a
90-byte CSV. At four workers, ZeroDuck's local task requests and replies
added about 559 KB, or 0.55% of the storage bytes. This counts application
bodies only. HTTP headers, TLS, connection setup, health checks and
transmission retries are outside these totals.

### Is a second machine worth testing?

**Yes, with independent storage bandwidth.** The [paired
experiment](links.json.gz) kept the same coordinator and four workers
alive. Two workers moved to a second simulated 32 MiB/s connection.
The first link kept the other two and the index reader. A 25 ms delay
per storage request applied in both conditions. The storage service
independently recorded 10 index and 38 Parquet GETs for each query.
The multiset of exact object paths and byte intervals matched across
all 40 runs. The top ten used 12 tasks over 40 groups in 23 files.

| Engine | One link | Two links | Median paired reduction | Split wins | Active worker seconds |
|---|---:|---:|---:|---:|---:|
| ZeroDuck | 3.758 s | 2.661 s | 29.3% | 10/10 | 11.51 → 7.31 |
| DuckDB | 3.779 s | 2.721 s | 28.6% | 10/10 | 11.66 → 7.50 |

Medians are calculated separately for time and for the within-pair
reduction. This passed the [test selection rule](../../../TPCH-PB-PLAN.md#when-to-use-a-second-machine)
of a 20% time reduction and eight wins per engine. The second connection
served 46.3% of the bytes in the median ZeroDuck split. Its busiest
connection still needed at least 1.62 seconds. Index lookups, per-GET
delay, task imbalance and merging remain after doubling the link budget.

The next comparison should use one dedicated ARM64 machine and then two
hosts with **the same total compute**, with two workers on each. Record
actual simultaneous throughput to the bucket and latency back to the
coordinator. Budget roughly **0–30% lower latency** if a new link adds
usable bandwidth. The observed headroom was about 1.1 seconds. A shared
upstream limit or added coordination time could make two machines slower.
Keep dedicated hosts for repeatable latency claims and independent failure
tests. All measurements above were on one physical Mac. No hosted
machines, managed AWS services or real second connection were used.

**How much added delay could we afford?** Add a constant cost to the
*whole* two-link query in every pair, leaving one-link times unchanged.
Only count work that cannot overlap useful computation or reads. At
300 ms extra, the median paired time savings are 21.3% for ZeroDuck and
20.7% for DuckDB. At 500 ms those fall to 16.0% and 15.4%. At 1.1 s both
engines are within a percentage point of breaking even. These are
sensitivity estimates. The experiment did not measure inter-host delay.
Record it separately from storage bandwidth on the next machine.

## S12 · Crash during a snapshot rewrite

[Two deterministic histories](../../platforms/rewrite_model.py) start
with 32,768 synthetic rows in a local PyIceberg table. Each appends
4,096 rows, compacts 18 files into six, substitutes some IDs and rewrites
the files to remove rows. The query pins the initial version. After a
lost reply, duplicate and stale deliveries and a crash during the second
merge wave, all **12 replacements** returned the original **12,011 row
IDs** in order. The substitution preserved the count of 13,598 in a
later version while changing which IDs matched. Checking the CSV caught
a discrepancy that counts alone would have missed. Another **40 small
local controls** compared both engines, with and without the index,
on all five versions.

| Slots | Restored batches of 16 | Repeated attempts | Extra Parquet bytes | Storage GETs | ZeroDuck clean / total ms | DuckDB clean / total ms |
|---|---:|---:|---:|---:|---:|---:|
| 1 | 2 | 3 | 28,999 | 31 | 118 / 1,769 | 613 / 2,496 |
| 2 | 4 | 5 | 48,404 | 33 | 88 / 1,815 | 314 / 2,120 |
| 4 | 8 | 9 | 88,744 | 39 | 61 / 1,722 | 206 / 2,047 |

Medians over two seeds per setting, suitable for diagnosis only. Clean
uses the ordinary query path. Total includes both attempts, child
startup, the private checkpoint and retry backoff, excluding the
deliberate pause to rewrite the table. Larger waves mean more work can
finish before the next durable checkpoint. The measurements include a
lost reply in addition to every uncommitted batch. ZeroDuck had 41,040
to 180,576 bytes in open spill files at interruption. There is no
equivalent DuckDB spill observation. Across the [drill](rewrite-drills.json.gz)
the coordinator peaked at 117.8 MiB and the busiest worker at 50.0 MiB.

The drill used an intact private disk, a local SQL catalog, file rewrites
and retained immutable input files. The local retention check rejected
a stale cleanup plan and respected the old pin until release and a grace
period. No object was deleted. This cannot establish safe remote garbage
collection, deletion sidecar handling, disk rollback recovery or recovery
on an unrelated machine.

### Interruptions before and after delivery

A [second test](boundaries.json.gz) used two workers and 12 small
synthetic batches. Each engine lost a real coordinator process at
eight points, from initializing the job to staging the full private
CSV before reporting success. It also lost two or three processes in
succession. **All 20 recoverable jobs delivered exactly one complete
52-byte answer.** Six more trials exceeded the retry allowance, hid the
job directory or damaged its durable head. They stopped without a byte
of CSV. Together these tests interrupted 34 child processes. Recorded
traffic included 908 local storage GETs, 2,547,582 storage bytes and
1,197,589 bytes of worker messages. No real disk was detached.

There is a difference between actual traffic and the read allowance.
At the cut just after reserving a wave but before dispatch, each job
kept **five GETs and 76,450 bytes** charged against its limit. Those
requests never reached storage. The replacement has no way to know
whether they ran. At every other cut the recovered accounting matched
the observed reads exactly. The network totals include actual transfers
only.

The [installed CLI](confirm.json.gz) read 87,962 bytes in 29 GETs on
the initial run. Reopening the completed job checked 9,144 index bytes
in 15 GETs, dispatched zero tasks and reread zero Parquet. The job ledger
therefore showed 97,106 bytes across 44 GETs. Reusing the directory for
a different launch or losing the index counter stopped the request
without publishing a result.

**Regression check.** Opening two index counters under one job lease
exposed a [stale reservation bug](../../../FIXED.md). Two equal charges
could consume one debit. The query runner opens one counter and shares it
across threads. The new check rejects a stale previous version even if the
next value is identical. The test also covers a failed sync before sending
and a lost response after sending. Durable counters require one process,
an intact volume and exclusive access.

We repeated the [snapshot rewrites](rewrite-repeat.json.gz),
[interruptions](boundaries-repeat.json.gz) and [completion
checks](confirm-repeat.json.gz) in fresh containers after the fix.
Both engines agreed with the first run on the 12 snapshot recoveries,
40 controls, 34 interrupted processes, repeated Parquet bytes and storage
request counts. The second run took place during heavy host activity.
It checks correctness only. The timing and memory table above retains
the original run.

### Recovering capacity

The [status exchange](confirm.json.gz) uses an optional ticket on a
trusted synchronous worker. A reply was lost just before acceptance.
After restarting, a **166-byte** status exchange freed one slot and
75,988 bytes of in-flight capacity. The original **32 GETs and 163,950
bytes remained spent** after another crash. Both engines returned the
reference answer. A missing or expired ticket retains the reservation.
[The finite model](../../../verification/scatter/README.md#confirming-completion-after-a-lost-reply)
checks delayed messages and eviction within explicit bounds.

## S17 · Sharing four available workers

The scheduler makes decisions inside an already running pool. Provisioning
or draining containers is separate work under S20. The
[workload](../../platforms/mix_design.py) holds out 14 present keys from
the calibration and adds an absent key. A seeded draw stratified by file
and row group counts gave 202 actual matching rows. An independent
DuckDB pass over the original local files generated the [answer
sheet](mix-reference.json). No remote full scan was needed. One key
required 21.9 MB from seven groups in a single file. Another needed
only 7.6 MB from three files. This is why a scheduler needs estimated
bytes and request counts alongside the number of files.

* **Paced** sends six requests over 140 ms. **Burst** sends seven in
  18 ms. Arrivals do not wait on earlier answers. Keys rotate on each
  round. Short and large targets are 125 and 1,000 ms on the fast
  connection and 500 and 6,000 ms under the modeled limit.
* A coordinator admits three active queries and queues up to four. The
  pool caps assigned ranges at 48 MiB in flight and each burst at 96
  calls, 192 GETs and 256 MiB fetched. Workers take two files at a time.
  The same caps apply to every policy and both engines.
* **Fixed 1, 2 or 4** caps the workers per query. **Auto** chooses a width
  for each wave using earlier isolated S14 calibration per engine.
  **Balanced** shares predicted slots and bandwidth among active queries
  and targets near-fastest completion for a full wave. Neither automatic
  option sees future arrivals or the benchmark's labels.
  All five choices use arrival order for admission and round-robin task
  dispatch across ready queries.
* Each setting runs 20 rounds per engine in alternating order.
  Throughput divides all completed requests by the sum of the batch
  durations. Each latency starts at the intended arrival time, including
  dispatch lag and queuing. The p95 uses nearest rank within the chosen
  request class. These are repeated workloads on one host. The tail
  observations within one burst are correlated.

### Timings

All **5,200 answers** matched across the [local](mix-local.json.gz)
and [limited](mix-shared.json.gz) runs. The table covers the seven-query
burst. Each cell gives **ZeroDuck / DuckDB**. A row contains 140 timed
answers per engine. Higher throughput is better. Lower p95, deadline
misses and worker time are better.

| Link | Policy | Queries/s | Short p95 ms | Missed targets | Worker ms/answer |
|---|---|---:|---:|---:|---:|
| Fast | 1 | 9.79 / 6.05 | 309 / 540 | 41 / 95 | 131 / 221 |
| Fast | 2 | 13.92 / 9.29 | 308 / 510 | 42 / 75 | 157 / 241 |
| Fast | 4 | 17.16 / 10.72 | 438 / 672 | 50 / 78 | 161 / 261 |
| Fast | Auto | 9.85 / 7.03 | 292 / 549 | 40 / 84 | 131 / 231 |
| Fast | Balanced | 12.31 / 7.74 | 315 / 584 | 42 / 77 | 142 / 242 |
| Shared | 1 | 0.83 / 0.80 | 3,495 / 3,694 | 61 / 88 | 1,889 / 1,943 |
| Shared | 2 | 1.16 / 1.13 | 3,887 / 4,171 | 60 / 87 | 2,416 / 2,423 |
| Shared | 4 | 1.28 / 1.25 | 4,645 / 4,545 | 55 / 76 | 2,733 / 2,742 |
| Shared | Auto | 1.00 / 0.98 | 3,529 / 3,653 | 60 / 82 | 2,101 / 2,115 |
| Shared | Balanced | 1.00 / 0.97 | 3,553 / 3,786 | 64 / 87 | 2,046 / 2,116 |

Four slots delivered the most answers per second. On the shared link,
Auto reduced short ZeroDuck p95 by 24% compared with four slots. It
also missed 20 of 60 large-query targets, compared with three at four
slots. The paced mix behaved differently. On the same link, one slot
per query missed 40 of 120 targets and four slots missed 57. All 40
short-query misses under ZeroDuck Auto in the burst were already late
at admission on each link. That motivated a separate admission test.

Each link setting used **34,200 GETs and 49,710,774,940 storage bytes**.
Worker messages added about 348.4 MB per setting, or 0.70%. The peak for
the shared-link driver was 194.1 MiB. The four workers each stayed below
83 MiB on that run. These are cgroup peaks across both engines.

**Sensitivity to other work on the Mac.** The one-minute load average
reached 21.23 on ten logical CPUs during shared round 19. Each of its
20 blocks can be matched to the same engine, requests, arrival pattern
and policy in rounds 1, 7 and 13. Against the median of those earlier
durations, the median change was +12.8%. Round 20 was −0.2% against
its own matched controls. This is an association. The trial cannot
isolate a specific cause. The primary report retains all measurements.
For comparison, four-slot burst throughput over the first 18 rounds was
1.291 / 1.256 queries/s, compared with 1.277 / 1.247 over all 20.
Close differences in tail latency need a dedicated machine to resolve.

### Queue ordering

The follow-up keeps the same seven queries, deadlines and network budget
within each pair. Three queries can run while four wait. The default
admits waiting requests in arrival order. The alternative prefers the
earliest deadline until an older request has been passed twice. It
never preempts running work. The order of the two policies alternates by
round. The second scenario shuffles the seven requests and adds seeded
gaps of one to eight milliseconds. This tests a different order of
arrival on the same inputs. The [offline tests](../../platforms/test_shared.py)
also check the pass limit across all 720 permutations of six distinct
deadlines, a threaded queue and equal-deadline ties.

The [local queue study](admit-local.json.gz) covered **2,240 answers**
in 20 pairs per setting. Each pair replays a burst once in each order.
The targets for short and large requests are 125 ms and 1,000 ms.
The table shows **arrival order → up to two passes**.

| Arrival pattern | Workers | Engine | Short p95 ms | Short misses / 80 | Large p95 ms | Queries/s |
|---|---|---|---:|---:|---:|---:|
| Original | Auto | ZeroDuck | 302 → 197 | 40 → 40 | 758 → 740 | 9.95 → 10.06 |
| Original | Auto | DuckDB | 545 → 394 | 73 → 71 | 1,048 → 1,099 | 6.79 → 6.98 |
| Shuffled | Auto | ZeroDuck | 227 → 186 | 33 → 18 | 773 → 847 | 9.21 → 9.17 |
| Shuffled | Auto | DuckDB | 528 → 325 | 65 → 67 | 1,128 → 1,066 | 6.63 → 6.77 |
| Original | Four | ZeroDuck | 370 → 313 | 49 → 48 | 419 → 513 | 17.99 → 16.35 |
| Original | Four | DuckDB | 657 → 533 | 74 → 76 | 736 → 749 | 11.34 → 10.90 |
| Shuffled | Four | ZeroDuck | 320 → 234 | 38 → 36 | 482 → 483 | 16.21 → 16.37 |
| Shuffled | Four | DuckDB | 508 → 427 | 69 → 64 | 797 → 721 | 10.19 → 10.16 |

In the original Auto burst the slowest short ZeroDuck request finished
sooner in all 20 pairs. Recomputing with each pair removed in turn
reduced short p95 by 32–35%. Short requests already late at admission
fell from 40 to 19, yet 40 still missed their target by completion.
With four slots, priority cost 9% of throughput and raised large-query
p95 by 22% in the original burst. With shuffled inputs the trade-off
changed. Every row and policy used the same 2,030 GETs per 140 queries.
In total the local queue tests used 32,480 GETs, 52,496,602,944 bytes
of storage responses and 333,638,335 bytes of worker messages.

The [shared-link follow-up](admit-shared.json.gz) covered **896 answers**
over eight pairs per setting. Short and large targets were 500 ms and
6,000 ms. Each row and policy used 814 GETs per 56 queries. In total
the test used 13,024 GETs, 21,070,878,336 storage bytes and 133,706,640
bytes of worker messages. No query wrote to object storage.

| Arrival pattern | Workers | Engine | Short p95 ms | Short misses / 32 | Large p95 ms | Queries/s |
|---|---|---|---:|---:|---:|---:|
| Original | Auto | ZeroDuck | 3,820 → 1,824 | 19 → 17 | 7,582 → 7,583 | 0.98 → 0.99 |
| Original | Auto | DuckDB | 4,294 → 2,394 | 27 → 28 | 7,497 → 7,774 | 0.95 → 0.96 |
| Shuffled | Auto | ZeroDuck | 3,504 → 3,646 | 25 → 26 | 8,250 → 8,728 | 0.92 → 0.85 |
| Shuffled | Auto | DuckDB | 3,969 → 3,357 | 28 → 27 | 8,436 → 8,436 | 0.88 → 0.91 |
| Original | Four | ZeroDuck | 5,053 → 3,146 | 23 → 23 | 6,645 → 6,036 | 1.17 → 1.25 |
| Original | Four | DuckDB | 4,708 → 3,565 | 29 → 29 | 6,139 → 6,571 | 1.23 → 1.23 |
| Shuffled | Four | ZeroDuck | 4,087 → 3,720 | 27 → 27 | 5,954 → 7,008 | 1.23 → 1.15 |
| Shuffled | Four | DuckDB | 5,378 → 4,345 | 29 → 28 | 7,887 → 6,730 | 1.07 → 1.16 |

**Why the shuffled result needs caution.** In the original Auto burst
priority lowered short p95 in both engines, even when omitting any one
pair. The reduction ranged from 49–53% in ZeroDuck and 40–51% in DuckDB.
With shuffled arrivals, the slowest short request in each of the eight
ZeroDuck pairs improved, yet overall short p95 increased. With 32 short
requests, nearest-rank p95 is the **second slowest**. Priority put the
two slowest requests in the first round at 3,657 and 3,646 ms. In arrival
order the two slowest took 3,719 and 3,504 ms in different rounds.
Leaving out one pair at a time produced a range from 21% lower to 8%
higher. This measures sensitivity to individual pairs. It gives no
confidence interval.

The shared Mac's one-minute load average ranged from 6.47 to 51.77 on
ten logical CPUs. The measurements retain the slowest burst of 13.06 s
in round four and the highest observed load in round seven. The local
HTTPS admission study had a lower range of 5.44–8.67. Use a dedicated
host for small differences. **Keep arrival order by default.** The
priority option moves work between requests and has no effect on the
number of storage reads. Test sustained arrivals on a dedicated host
before choosing a different default.
