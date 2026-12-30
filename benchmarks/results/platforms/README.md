# Local scatter/gather and worker sizing

30 December 2026 · S14, S12, S15, S16 and S17 · [Run it](../../platforms/README.md) · [Chart data](summary.json) · [Trial receipts](measurements.json.gz) · [Audit](../../platforms/evidence.py) · [Shared capacity model](../../../verification/scatter/README.md#shared-capacity)

**Four slots are a reasonable starting point for this local pool.**
With a Linux coordinator and the Lambda runtime emulators, the median
indexed query took 49 ms for ZeroDuck and 103 ms for DuckDB 2.0.1 at
four slots. Automatic sizing used 29% less mean ZeroDuck worker time
and raised median latency to 80 ms. Sharing four slots between queries
helped short requests much more than raising the slot count did for
an isolated request. The busier workload still missed short deadlines.

The primary set contains **2,702 timed indexed answers**. The separate
[ledger study](#what-survives-a-restart) adds **896**. Every timed answer
matched and made zero object writes. The primary set also covers 14 recovery and fault checks plus two
paired node interruptions. These are development tests on a single
Apple Silicon Mac. They give no AWS latency or dollar estimate.
[Real R2 timings](../elastic/README.md) used a different transport.

| Experiment | Timed answers | What changed |
|---|---:|---|
| Portable worker | 64 | SQL case, runtime and engine |
| Burst calibration | 144 | 1, 4 or 16 fresh and warm Lambda runtime emulators |
| Isolated scheduling | 1,176 | Two coordinators, two runtime types, seven held-out queries, deadlines, engine and cap |
| Shared queue | 1,280 | Four overlapping queries, four policies, two mixes, two engines and two runtimes |
| Large directory | 38 | Indexed reach, page size and worker cap over 1,953,125 logical file entries |

## What the comparison measures

- Both engines use the same pinned index, task boundaries, range grants,
  thread limits and response protocol within a paired trial. ZeroLang
  handles SQL planning, partial and final aggregation for ZeroDuck.
  The DuckDB control runs a restricted SQL projection per batch and a
  final SQL merge in separate one-thread CLI processes. It shares the
  ZeroDuck range planner. It is an indexed control inside this system.
  The independent oracle runs original SQL over the source data or
  uses a separately enumerated repeated-file reference. The control
  makes no claim about a native distributed DuckDB feature.
- The [holdout generator](../../platforms/population.py) created 97
  unique Parquet objects, 388 row groups, 1,683,133 rows and 11,658,813
  bytes. It includes NULLs, negative keys, large groups, skew, misses,
  one-file hits, a scattered sum and grouped counts. Aggregates match
  a separate DuckDB scan of the originals. No remote full scan was run.
- Local components used the ARM64 AWS Lambda Python image, AWS Emulator
  storage and EKS Distro v1.34.12-eks-fad04b7 under kind. Each worker
  had a one-CPU limit, 640 MiB memory and a 340 MiB scratch mount or
  volume limit. The native coordinator used a two-CPU limit, 960 MiB
  memory and 600 MiB scratch. Docker Desktop exposed 10 CPUs and about
  7.65 GiB to the entire lab. Sixteen workers compete for those CPUs.
- The timer covers SQL binding, index selection, signing, task delivery,
  GETs, worker startup inside the runtime, execution, partial replies,
  merge and final CSV verification. It excludes image creation, SDK and
  pool setup, and client download. The Mac drives the planner and merger
  via the Apple VM. The Linux coordinator runs both directly. Shared
  query timings include admission and queueing in a prepared pool.
  Median is p50. p95 uses the nearest rank with at least 20 samples.
- Worker time is the mean per query of summed handler elapsed time.
  Overlapping handlers can add up to more than wall time. It excludes
  provider overhead, interrupted attempts without a reply and coordinator
  work. A cost cap separately reserves attempt time. Traffic adds observed
  index and Parquet payloads to serialized tasks and responses. HTTP
  headers, transport overhead and the final client download are excluded.
  Lost attempts require separate conservative accounting.
- The [archive](measurements.json.gz) stores counters, digests and
  references. It excludes grants, credentials, full output and object
  paths. Re-run `python3 -B -S benchmarks/platforms/evidence.py --check-dashboard`
  from the project root to recompute the summary and check the chart.

## S17 · One query at a time

A separate 128-occurrence workload calibrated the two profiles. The
scheduler only sees the current wave and its configured profile. It
estimates elapsed time from independent tasks, bytes, range count, queue
age, warm capacity and a merge allowance. It considers the least estimated
worker time that meets the remaining target. The 350 or 1,000 ms
target covers the entire query. The model cannot see later waves.

Each row contains 42 answers from seven queries, two targets and three
repetitions. Policy order is shuffled with a fixed seed. The comparison
uses identical task windows within each block. A cap limits concurrency.
The default CLI also adjusts the window to the configured pool size.

| Coordinator and workers | Engine | Cap | Median | p95 | Misses | Mean worker time |
|---|---|---:|---:|---:|---:|---:|
| Linux → Lambda emulator | ZeroDuck | 1 | 86 ms | 331 ms | 1 | 84 ms |
| | ZeroDuck | 4 | 49 ms | 140 ms | 0 | 116 ms |
| | ZeroDuck | 16 | 54 ms | 200 ms | 0 | 249 ms |
| | ZeroDuck | Auto | 80 ms | 292 ms | 0 | 82 ms |
| | DuckDB | 4 | 103 ms | 425 ms | 1 | 342 ms |
| | DuckDB | Auto | 219 ms | 732 ms | 3 | 318 ms |
| Linux → EKS Distro pods | ZeroDuck | 4 | 62 ms | 321 ms | 1 | 137 ms |
| | ZeroDuck | Auto | 86 ms | 305 ms | 0 | 93 ms |
| | DuckDB | 4 | 186 ms | 506 ms | 6 | 368 ms |
| | DuckDB | Auto | 218 ms | 886 ms | 7 | 338 ms |
| Mac + VM → Lambda emulator | ZeroDuck | 4 | 306 ms | 755 ms | 8 | 167 ms |
| | ZeroDuck | Auto | 359 ms | 939 ms | 11 | 129 ms |
| | DuckDB | 4 | 476 ms | 1,004 ms | 17 | 469 ms |
| | DuckDB | Auto | 491 ms | 1,059 ms | 16 | 519 ms |

The Mac path missed three additional targets with auto. The 29% worker
time saving belongs to the first Linux comparison. **Auto remains opt-in.**
Engine speed ratios vary materially by cap, query, coordinator and runtime.
See `policy` in [the summary](summary.json) for every width and target.

## S17 · Four queries and four slots

Each batch starts a 17-task query. Three more requests are released
roughly 3, 6 and 9 ms after its first dispatch. The light mix adds a
one-file read, a miss and a five-file aggregate. The busy mix adds a second
17-task query and two reads of the same SQL on different snapshots.
Both snapshot winners must be correct. All policies use the same specs
within each shuffled block. There are ten repetitions per cell.
The shared allowance is 64 attempts, 512 object GETs, 8 MiB of reads
and 4 MiB of assigned Parquet ranges at a time.

| Local Lambda emulators, light mix | Short p50 | Short p95 | Short ≤100 ms | Large p50 | All four done, p50 |
|---|---:|---:|---:|---:|---:|
| ZeroDuck, one query at a time | 163 ms | 313 ms | 0/30 | 146 ms | 209 ms |
| ZeroDuck, first waiting task | 57 ms | 149 ms | 27/30 | 177 ms | 178 ms |
| ZeroDuck, take turns | 55 ms | 80 ms | 30/30 | 165 ms | 165 ms |
| ZeroDuck, turns with auto | 33 ms | 86 ms | 29/30 | 302 ms | 303 ms |
| DuckDB, one query at a time | 426 ms | 636 ms | 0/30 | 335 ms | 518 ms |
| DuckDB, first waiting task | 107 ms | 258 ms | 12/30 | 367 ms | 368 ms |
| DuckDB, take turns | 108 ms | 360 ms | 10/30 | 409 ms | 409 ms |
| DuckDB, turns with auto | 72 ms | 133 ms | 25/30 | 666 ms | 666 ms |

The first large win came from concurrent admission. Under a shared pool,
a miss can finish after its index read while a larger query still has
tasks running. Changing dispatch order helped the light ZeroDuck tail on
the Lambda emulator. On EKS Distro, taking turns had a 76 ms short median
versus 70 ms with first-in, first-out task service. No policy won everywhere.

In the busy mix, taking turns gave ZeroDuck short medians of **179 ms**
on the Lambda emulator and **227 ms** on EKS Distro. Both missed 20/20
short deadlines. Auto reached 118 and 165 ms, missing 15/20 and 20/20.
The light batch read 1,035,463 bytes in 94 GETs. The busy batch read
1,851,537 bytes in 208 GETs. Scheduling changed the waits while the
requested data stayed fixed. Short and large requests use different
SQL and pins across mixes, so the two mixes also differ in work required.
The [dashboard](../../movielens/README.md#review-gaps-and-next-steps) shows
all engine, policy and runtime combinations and a measured timeline.

## S15 · Fresh and warm runtimes

The burst workload is synthetic. It repeats seven tiny Parquet samples
across 128 file occurrences and generates 16 tasks. Each cap and engine
had three fresh process sets and seven subsequent queries per set.
These are first invocations on newly started containers. The emulator
does not reproduce cloud provisioning or quotas.

| Engine | Slots | First p50 | Warm p50 | Warm p95 | Warm mean worker time |
|---|---:|---:|---:|---:|---:|
| ZeroDuck | 1 | 755 ms | 700 ms | 829 ms | 370 ms |
| ZeroDuck | 4 | 486 ms | 363 ms | 433 ms | 506 ms |
| ZeroDuck | 16 | 650 ms | 311 ms | 352 ms | 1,327 ms |
| DuckDB | 1 | 1,530 ms | 1,180 ms | 1,414 ms | 828 ms |
| DuckDB | 4 | 867 ms | 542 ms | 818 ms | 1,052 ms |
| DuckDB | 16 | 1,044 ms | 459 ms | 629 ms | 2,407 ms |

ZeroDuck's 16 warm slots saved 52 ms over four, while summed handler time
grew 2.62×. Provisioning the local containers took another 368 ms at four
and 1,416 ms at sixteen in the ZeroDuck runs. The burst used 136 object
GETs across all widths and about 447 KB of total payload per ZeroDuck query.

## S14 and S12 · Correct results and recovery

- 64 portable checks cover nulls, misses, negative keys, repeated files,
  mandatory groups, changed snapshots, exact grouped winners and spill.
  ZeroDuck's partial bytes agreed across runtimes for the same job.
  Two scalar SQL shapes have only an original-file DuckDB oracle. The
  distributed DuckDB control cannot represent those shapes.
- Both runtimes retried a lost reply and rejected a stale attempt without
  returning CSV. Killing the coordinator after four of six confirmed tasks
  and switching runtimes on restart required two new attempts and 1,440 of
  the original 78,818 Parquet bytes. Reopening a completed job read zero
  Parquet. Both directions used the original retained disk.
- On the Lambda emulator path the 1,048,577-group fixture sent 2.47 MB
  of ZeroDuck replies versus 3.18 MB for DuckDB. ZeroDuck took 2.25 s
  versus 1.63 s. Feeding partials and finishing the merge took 1.77 s
  versus 1.09 s. On the pod path the same fixture took 1.99 and 2.00 s.
  Each is one measurement. Adding workers cannot remove the serial merge.
- Outside the timed set, two fresh worker ZIP builds were identical at
  65,026 bytes. The Linux worker is 60,352 bytes. The ZIP adds Python
  transport and supporting files and excludes the runtime and DuckDB.
  The standalone coordinator and worker passed a miss, two snapshot
  winners and a 17-task sum. The SDK Invoke adapter and direct HTTP agreed
  on six more comparisons over two local emulators. The SDK test used
  unsigned loopback calls and stubbed throttling and refusal responses.

## S16 · What a lost reply costs

One EKS Distro node grew from one to four pods and shrank back to one.
A benchmark barrier held a completed result during a synthetic catalog
pointer change. Deleting that pod forced retries. ZeroDuck needed eight
extra attempts and DuckDB seven, including delivery failures. The first
wave completed 2.57 s and 3.02 s after requesting pod removal. A query
already in flight returned `42,48`. A new query returned `11,200`.
The pointer change simulated a publication. No actual Iceberg commit ran.

A fresh cluster used one control-plane node and two worker nodes, each
a container on that same Mac. A node-local Kubernetes service routed one
slot to each worker. We stopped one worker container after a test marker
confirmed it had computed a reply. The surviving reader retried exactly
one task. Both nodes served clean queries before and after this exercise.

| 12-task query | Uninterrupted | Lost node |
|---|---:|---:|
| Attempts | 12 | 13 |
| Charged object GETs | 29 | 31 |
| Index bytes | 9,144 | 9,144 |
| Confirmed Parquet bytes | 78,818 | 78,818 |
| Charged Parquet bytes | 78,818 | 154,562 |
| Object writes | 0 | 0 |

The retry covered 75,744 bytes, 96% of the original Parquet read. Unknown
work stays charged. The time from the intervention through a checked
result, including the stop command, was 1.57 s for ZeroDuck and 1.84 s
for DuckDB. These single fault drills validate behavior. The timings
cannot predict a failover on AWS.

Two coordinator slots can leave three remote attempts outstanding after
a timeout. The [shared-pool model](../../../verification/scatter/Shared.tla)
found that trace while checking 5,996 states. A conservative alternative
keeps both the slot and its bytes reserved after an uncertain reply.
It passed 828 states including a retry that completed both queries.
Both engines on each local runtime recovered with one slot held and
refused further work with two held. This option gives up availability
to keep the bound within the lifetime of one pool. Multi-host recovery
and provider-side cancellation remain open.

## What survives a restart

An optional [pool ledger](../../platforms/README.md#keep-a-read-budget-across-process-restarts)
stores cumulative charges on a private Linux volume. This is a different
feature from reusing query partials. No worker had access to the volume.
The [receipts](ledger.json.gz) contain two sets of 160 single-query
comparisons and 576 overlapping answers. The [audit](../../platforms/budget_trials.py)
checks the counts, query digests, write counts and all displayed timings.
A [repeat of the study](ledger-repeat.json.gz) also passed all 896
comparisons. The first run used a synchronous version for the single-query
control. The repeat used the final harness with a switch to force each
change to sync individually. The concurrent comparison used that switch
in both runs.

### One reply lost before verification

On each runtime and engine, a child coordinator read a real worker reply
and exited by SIGKILL before verification. The replacement opened the same
ledger, ran the original 12 tasks on its remaining slot and got `42,48`.
After a second restart it still refused a fourteenth worker call. The
refusal emitted no CSV. A new query was allowed to read its index before
finding that it needed unavailable worker capacity.

| Cumulative budget | Worker calls | GETs | Assigned bytes | Held slots |
|---|---:|---:|---:|---:|
| First reopen | 1 | 13 | 82,515 | 1 |
| Original query resubmitted | 13 | 42 | 170,477 | 1 |
| Another restart and request | 13 | 53 | 177,248 | 1 |

The lost assignment used 75,744 Parquet bytes and two GETs. The rest
of the first charge covered index pages. Each replacement ran on the
same host. No timing here measures host provisioning or managed failover.
The [finite model](../../../verification/scatter/README.md#retained-read-budgets)
covers one crash and assumes an intact, exclusive disk.

### What persistence costs

With 12 files, 10,125 synthetic rows and two slots, each normal query
read 9,144 index bytes and 78,818 Parquet bytes in 29 GETs. The ledger
occupied 373 bytes of file contents after the paired study. Each run
charged 15 index GETs and reserved and released a slot for each of 12 tasks.
Saving every change individually took 39 updates. Combining changes that
arrived during a disk sync took a median of 36 or 37. The table reports
the combined implementation and its paired in-memory control.

| Workers | Engine | Memory p50 / p95 | Disk p50 / p95 | Median paired overhead |
|---|---|---:|---:|---:|
| Lambda emulator | ZeroDuck | 82 / 97 ms | 135 / 171 ms | 52 ms |
| Lambda emulator | DuckDB | 244 / 304 ms | 293 / 336 ms | 47 ms |
| EKS Distro | ZeroDuck | 73 / 87 ms | 124 / 134 ms | 46 ms |
| EKS Distro | DuckDB | 349 / 392 ms | 383 / 421 ms | 32 ms |

Each row used 20 alternating warm pairs, excluding setup. Overhead is
the median of the 20 individual differences. The earlier per-change
control was a separate set of pairs. Its overhead ranged from 44 to
69 ms. Disk synchronization dominated the small file size. The default
remains in memory.

### Four concurrent queries on two slots

Each batch ran two top-key lookups on different pins, a sum and a
missing key. That last key had three candidates, so checking the absent
key still read 76,307 Parquet bytes. All four answers together needed
39 tasks and 100 GETs for 345,823 bytes. Six possible policy orders were
each used twice. These are median batch times, including queueing. The
last column counts rounds where combining changes beat individual updates.

| Workers | Engine | Memory | Individual syncs | Combined syncs | Faster rounds |
|---|---|---:|---:|---:|---:|
| Lambda emulator | ZeroDuck | 188 ms | 341 ms | 312 ms | 11/12 |
| Lambda emulator | DuckDB | 825 ms | 963 ms | 911 ms | 9/12 |
| EKS Distro | ZeroDuck | 195 ms | 363 ms | 307 ms | 12/12 |
| EKS Distro | DuckDB | 977 ms | 1,125 ms | 1,075 ms | 7/12 |

At this concurrency 133 individual ledger updates became a median of
95.5 to 104.5. Every caller still waits for its own reservation to become
durable. No extra delay is introduced to collect a batch. A ledger with
all slots held cannot dispatch more work. There is no evidence here for
reusing a slot on a timer or coordinating unrelated volumes.

The repeat measured 316 ms and 292 ms for the combined ZeroDuck batches
on Lambda emulators and pods respectively. The matching DuckDB batches
took 849 ms and 1,040 ms. In the two runs together, combining updates
beat individual syncs in 45 of 48 ZeroDuck rounds and 33 of 48 DuckDB
rounds. The in-memory pool had the lowest median for both engines in
every combination. Treat the relative effect of disk writes as specific
to this volume and workload.

## Directory size and reach

The 1,953,125 entries match a file count of 1 PB at 512 MB each, using
decimal units. They reference **39 physical files totaling 74,744 bytes**,
with repeated occurrences, 7,952,792 logical rows and about 3.66 GB of
logical Parquet. The index was actually built and read. There was no PB
upload, PB scan or performance extrapolation.

| Entries per leaf | Build | Index read | Index GETs | ZeroDuck | DuckDB |
|---|---:|---:|---:|---:|---:|
| 2,048 | 14.55 s | 39.25 MB | 968 | 7.07 s | 8.25 s |
| 512 | 33.08 s | 21.25 MB | 2,084 | 9.24 s | 11.29 s |
| 128 | 154.37 s | 6.46 MB | 2,174 | 9.86 s | 12.81 s |

Each row is a single four-slot run per engine with the same 2,048
scattered matches, 780,324 Parquet bytes and 256 tasks. At most 16 tasks
were live in one plan window. The narrowest leaves saved 84% of index
bytes but cost 2.25× as many GETs and 10.6× the build time. Build timing
includes local synthetic publication. With 2,048 adjacent matches and
large leaves the coordinator read only 88,669 index bytes in eight GETs.
The clustered query had different data ranges. It is a locality example,
not a matched time comparison. The default layout remains unchanged.

## Trial history and open questions

The first implementation repeatedly hashed the large DuckDB control
binary. This charged the control roughly 36 ms per task. The packaged
worker now checks that immutable executable once per process, and the
native coordinator once at setup. The Mac coordinator still validates it
per query. A local invocation that ran concurrently with block 71 of
the Mac experiment coincided with an emulator exiting with code 2. A
replacement also exited before serving a query. The cause is unresolved.
The harness added per-emulator leases, then resumed at the last complete
block. The archive contains complete paired blocks. It excludes the
interrupted block fragment, pre-fix runs and setup checks.

Two early recovery tests exposed implementation errors. Disk replay had
to identify the exact compressed envelope saved locally. Also, rapidly
retrying against a Kubernetes service during scale-in could repeatedly
reach a retiring pod. The coordinator now checks the saved envelope digest
and staggers bounded retries. The fault cases above were rerun.

The outstanding checks are independent physical machines, actual R2 range
grants, hosted IAM, region latency, controlled node drain, budget handoff
across volumes, deletion safety for pinned inputs and provider billing. A finite
protocol model and passing SQL comparisons do not prove the whole reader.
