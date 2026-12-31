# Adding and retiring readers while a query runs

[Worker protocol and CLI](../../platforms/MEMBERSHIP.md) · [Dashboard](../../movielens/README.md#review-gaps-and-next-steps) · [Earlier fixed-pool study](rounds.md)

**634 of 634 answers matched.** Across six experiments the two engines
made 241,906 GETs and **zero object writes**. The local HTTPS mirror
served 29.73 GB of index and Parquet data. Counting transport and
communication between containers brought the total to 31.03 GB sent.
Graceful removal cost no extra GETs. Batching helped most on tiny files.
One confirmed reader failure required 256 additional GETs.

ZeroDuck and DuckDB 2.0.1 used the same coordinator and worker protocol
on one host. Each of the five compute slots had one CPU, 256 MiB of RAM,
no swap and 340 MiB of scratch space. The Mac reported elevated memory
pressure before 545 runs. All passed the additional [resource checks](#controls-and-failed-attempts).
Treat small timing differences as tentative. These measurements establish
local behavior. They do not estimate cloud charges or independent host failures.

## S20 · A finished download can still be needed

The operator first stops new assignments. The retiring process keeps
serving its counts. Only after all relevant mergers acknowledge coverage
can the coordinator release it. A new process at the same address must
have a new identity. The authority to stop an old process never transfers
to its replacement.

A [bounded TLA+ check](../../../verification/scatter/README.md#reader-retirement)
covered 266 states and caught eight deliberately broken rules. For
example, letting a reader leave after only one of two owners checked
its counts violated coverage. The physical tests below use one owner.

We ran four changes on 257 small Parquet files. In each query one
container started reading, three new Linux containers joined, and all
three left. Each was still holding counts at withdrawal. We added
300 ms to the launch delay and verified a read-only volume on the
storage server. A separate server-side meter observed **265 GETs
and 93,300 bytes** each time. That includes eight index requests.
The 16 results matched the full reference. The independent range
fingerprint was the same for all 16 runs. There were zero object
writes and zero replayed tasks.

| When the three leave | ZeroDuck query | DuckDB query | ZeroDuck release | DuckDB release |
|---|---:|---:|---:|---:|
| During the first merge | 0.92 s | 1.81 s | 23 ms | 49 ms |
| With three reads outstanding | 1.06 s | 2.31 s | 43 ms | 104 ms |
| During final aggregation | 0.85 s | 1.68 s | 18 ms | 43 ms |
| Final aggregation after joining a later round | 0.86 s | 2.65 s | 16 ms | 43 ms |

Medians of two runs per engine and schedule. These are **protocol
checks**. In the first three schedules the original worker can continue
reading. The test controller checks readiness after task one and every
four tasks thereafter. At task 52 of 65 the experiment waits if needed
so all three new readers will hold results before retirement. In the
late-join schedule the controller starts them at the same time but
deliberately defers admission to task 52, after an earlier merge. None
of these test gates exist in the regular membership protocol.

No run had to wait at the final gate. In the first three schedules
ZeroDuck had completed **33–49 of 65 tasks** before admitting the
additional readers. DuckDB had completed **13–17**. That difference
matters to the operator. A short query that already has a fast first
worker can be close to done before new processes are useful.

The launch time includes the injected delay, process readiness, resource
checks and mount inspection. It was about 0.64–0.92 s across the medians.
Release runs from the coordinator observing withdrawal through receiving
confirmation that the process discarded its state. Actually stopping
the processes took another 0.66–0.77 s, sometimes overlapping the
remaining query. The worker-time meter includes this shutdown. The
query timer ends when the result and cleanup protocol are complete.
For the first schedule, median worker time was 5.39 s for ZeroDuck
and 9.08 s for DuckDB. Of that, only 1.40 s and 4.30 s respectively
were spent admitted to the query. Extra processes are costly for
subsecond reads, even with zero extra object requests.

### What if the extra processes are already warm?

The same 257 files and 65 tasks ran 20 times for each engine and
schedule. Four processes stayed deployed. One, four or a changing set
could receive work. The changing pool admitted three more readers after
task one, then withdrew them during the first merge. All 120 queries
returned 257, made 265 GETs, read 93,300 storage bytes and performed
zero uploads. None repeated a task.

| Engine and readers | Median | p95 | Queries/s | Over 2 s | Worker s | Admitted s | TX |
|---|---:|---:|---:|---:|---:|---:|---:|
| ZeroDuck · one | 847 ms | 1,065 ms | 1.13 | 0 | 3.42 | 0.83 | 1.172 MB |
| ZeroDuck · four | 441 ms | 509 ms | 2.17 | 0 | 1.79 | 1.69 | 1.231 MB |
| ZeroDuck · 1 → 4 → 1 | 443 ms | 555 ms | 2.17 | 0 | 1.80 | 1.56 | 1.230 MB |
| DuckDB · one | 2,805 ms | 3,169 ms | 0.35 | 20 | 11.24 | 2.79 | 1.171 MB |
| DuckDB · four | 986 ms | 1,110 ms | 0.98 | 0 | 3.97 | 3.87 | 1.235 MB |
| DuckDB · 1 → 4 → 1 | 1,046 ms | 1,145 ms | 0.94 | 0 | 4.21 | 3.69 | 1.236 MB |

Changing admission cost **9.0% at p95 for ZeroDuck and 3.1% for
DuckDB**, relative to four ready workers. Both met the 10% target in
this sample. ZeroDuck's median changed by just 0.6%. The changing
schedule won nine of the 20 matched ZeroDuck pairs. The median maximum
queue wait rose from 17 to 23 ms for ZeroDuck and 46 to 66 ms for
DuckDB. Median release time was 20 and 48 ms respectively.

ZeroDuck used 7.4% fewer admitted worker-seconds during the resize
than with four fixed readers. Deployed worker time rose by about 0.5%.
Turning that into a cost saving requires the operator to actually stop
processes between bursts. Ten quiet minutes at one replica and ten busy
minutes at four would consume 50 worker-minutes, compared with 80 if
four remained deployed. One extra minute each of startup and shutdown
on the three temporary workers would raise that to 56 worker-minutes,
**30% less in this model**. A constant coordinator adds 20 minutes to
both totals. The resulting whole-fleet saving is 24% at equal per-slot
prices. No cloud charges were measured.

## S17 · How much work belongs in a task?

Four files per task is the original default. The opt-in policy packs
whole selected files in order, stopping at eight files, eight projected
GETs or 8 MiB of projected ranges. It also checks the hard staging bound
on the full file sizes. A single file can exceed a scheduling target.
In that case it travels alone. More workers do not buy more bandwidth.
The lab limits the shared object server to 64 MiB/s. The coordinator
also reserves projected data bytes for each wave against one 64 MiB/s
allowance, including retries. The server and the coordinator measure
different parts of the read. The coordinator recorded no extra rate
wait in these trials. The mirror already paced the traffic. Separate
protocol tests exercise the coordinator's wait with a simulated clock.

| Physical source | Rows | Stored Parquet | Selected files | Expected result |
|---|---:|---:|---:|---:|
| Short files, new prefix | 1,282 | 432,030 B | 641 / 641 | 641 |
| Wider projection | 20,971,760 | 84,147,352 B | 80 / 80 | 80 |
| CELLxGENE | 1,347,714,137 | 3,603,055,378 B | 23 / 45 | 40 |

The short and wide fixtures are generated. The 641-file prefix changes
the task boundary but comes from the same family of tiny files we used
before. The other two inputs were also used in earlier studies. This
is a check on different task shapes, with limited evidence about unseen
datasets. The rule reads projected ranges and file sizes. It has no
dataset names, key values or SQL-specific thresholds.

### 641 short files

All 160 queries made **655 GETs for 231,626 bytes**. The 14 index
requests were identical. Changing from four files per task to automatic
packing cut Parquet connections from 161 to 81 and coordinator calls
from 175 to 90. This explains why network traffic can drop while the
request count charged by an object service stays the same.

| Engine | Files per task | Tasks | Median | p95 | Queries/s | Over 3 s | Worker s | TX |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ZeroDuck | 2 | 321 | 1,472 ms | 1,671 ms | 0.66 | 0 | 5.92 | 4.582 MB |
| ZeroDuck | 4 | 161 | 969 ms | 1,103 ms | 1.00 | 0 | 3.92 | 2.899 MB |
| ZeroDuck | 8 | 81 | 719 ms | 966 ms | 1.33 | 0 | 2.90 | 2.030 MB |
| ZeroDuck | Auto | 81 | 713 ms | 777 ms | 1.37 | 0 | 2.90 | 2.031 MB |
| DuckDB | 2 | 321 | 3,774 ms | 4,194 ms | 0.26 | 20 | 15.12 | 4.574 MB |
| DuckDB | 4 | 161 | 2,192 ms | 2,362 ms | 0.45 | 0 | 8.80 | 2.905 MB |
| DuckDB | 8 | 81 | 1,356 ms | 1,539 ms | 0.72 | 0 | 5.45 | 2.050 MB |
| DuckDB | Auto | 81 | 1,339 ms | 1,679 ms | 0.71 | 0 | 5.38 | 2.049 MB |

Relative to four files, the automatic rule saved **29.9% of TX for
ZeroDuck and 29.4% for DuckDB**. Both exceeded the 20% goal. The rule
won all 20 paired timings in both engines. ZeroDuck's median fell
26.4% and DuckDB's fell 38.9%. The median peak queue wait fell from
20.6 and 48.6 ms respectively to below 0.1 ms. The 81 tasks fit in
one 128-task window, avoiding an intermediate merge. Median cumulative
range time fell from 1.46 to 1.17 s and from 1.48 to 1.22 s.

Eight files and the automatic rule formed the same batches here.
Their median timings were close, but p95 differed by 189 ms in one
direction for ZeroDuck and 140 ms in the other for DuckDB. That
variation is a reason to treat small p95 differences with caution.

### 80 larger files

All 160 queries used 85 GETs for 84,119,650 bytes. At a shared
64 MiB/s, transferring that payload alone takes about 1.25 s. Seven
projections fit into a task before the next one would exceed 8 MiB.
Automatic packing cut coordinator message bytes by about 31% versus
four files per task, but overall TX fell by just **0.15%**.

| Engine | Files per task | Tasks | Median | p95 | Queries/s | Worker s | TX |
|---|---|---:|---:|---:|---:|---:|---:|
| ZeroDuck | 2 | 40 | 1,526 ms | 1,625 ms | 0.65 | 6.13 | 85.546 MB |
| ZeroDuck | 4 | 20 | 1,487 ms | 1,514 ms | 0.67 | 5.97 | 85.278 MB |
| ZeroDuck | 8 | 10 | 1,492 ms | 1,557 ms | 0.67 | 6.00 | 85.115 MB |
| ZeroDuck | Auto | 12 | 1,461 ms | 1,533 ms | 0.68 | 5.87 | 85.147 MB |
| DuckDB | 2 | 40 | 1,857 ms | 2,103 ms | 0.53 | 7.45 | 85.536 MB |
| DuckDB | 4 | 20 | 1,673 ms | 1,709 ms | 0.60 | 6.72 | 85.273 MB |
| DuckDB | 8 | 10 | 1,636 ms | 1,707 ms | 0.61 | 6.57 | 85.116 MB |
| DuckDB | Auto | 12 | 1,595 ms | 1,711 ms | 0.62 | 6.41 | 85.148 MB |

The automatic p95 came within **1.3% of the best fixed size for
ZeroDuck and 0.25% for DuckDB**. Both passed the 5% target. No run
exceeded three seconds. Median maximum queue wait was below 0.1 ms
in every setting. With the automatic rule, cumulative range time was
4.89 s in ZeroDuck and 4.83 s in DuckDB. Several readers were waiting
for data at the same time.

### CELLxGENE

The real input had **1.35 billion rows** across 45 files. The independent
DuckDB result for feature 2085 was 40 distinct cell IDs. All 160 indexed
queries returned 40. Eight index GETs and 38 Parquet GETs transferred
101,236,735 bytes in each case. Every request set matched the same
fingerprint. One selected file needed 11,743,531 projected bytes. It
traveled alone under the automatic rule.

| Engine | Files per task | Tasks | Median | p95 | Queries/s | Worker s | TX |
|---|---|---:|---:|---:|---:|---:|---:|
| ZeroDuck | 2 | 12 | 1,823 ms | 1,868 ms | 0.55 | 7.35 | 102.542 MB |
| ZeroDuck | 4 | 6 | 1,881 ms | 1,954 ms | 0.53 | 7.55 | 102.452 MB |
| ZeroDuck | 8 | 3 | 1,769 ms | 1,835 ms | 0.56 | 7.11 | 102.407 MB |
| ZeroDuck | Auto | 16 | 1,804 ms | 1,910 ms | 0.55 | 7.24 | 102.607 MB |
| DuckDB | 2 | 12 | 1,880 ms | 2,028 ms | 0.52 | 7.60 | 102.544 MB |
| DuckDB | 4 | 6 | 1,924 ms | 2,026 ms | 0.52 | 7.72 | 102.448 MB |
| DuckDB | 8 | 3 | 1,805 ms | 1,912 ms | 0.55 | 7.24 | 102.404 MB |
| DuckDB | Auto | 16 | 1,927 ms | 2,033 ms | 0.51 | 7.74 | 102.606 MB |

The best fixed setting was eight files. The automatic policy cost
**4.1% at p95 for ZeroDuck and 6.3% for DuckDB** relative to that
setting. DuckDB missed the 5% goal. Compared with the original four-file
default, the policy improved ZeroDuck p95 by 2.2% and cost DuckDB 0.4%.
Every setting stayed below the three-second threshold. The median of
the maximum queue waits was below 0.1 ms for every setting.

At the fixed link rate, the storage payload alone costs about 1.51 s.
The three-task setting beat automatic packing in 15 of 20 matched
ZeroDuck runs and 19 of 20 DuckDB runs. Going to 16 tasks increased
median cumulative range time from 4.37 to 5.66 s for ZeroDuck and 4.38
to 5.64 s for DuckDB. It increased TX by about 0.2%. More parallel work
competed for the same storage link. A separate comparison with
independent links would help distinguish that effect from connection
and dispatch overhead. Keep automatic packing opt-in.

The first audit assumed that admitting four workers always means four
workers read data. At eight files per task, the 23 selected CELLxGENE
files fit in three tasks. The fourth worker remained available and cost
worker time. The audit now checks the exact number of processes with
map receipts against the actual assignments. A regression test alters
the instance count in both directions and requires both to fail.

## S12 · One confirmed loss between waves

Consider 4,097 short files at four files per task. Just before task
1,025, three windows of 256 tasks had already reached the merger. The
next 256 results were still on four workers. The controller confirmed
the identity of the fourth reader and killed its process. This left 64
missing contributions. The other workers repeated just those tasks with
new attempt numbers. A replacement had to reproduce the original
result and partition digests before the coordinator replaced its
location. No previous index pages needed to move.

The comparison holds spill mode fixed. **Off** uses the same local
merge path as **Enabled**. Only the latter keeps descriptions of the
replaceable tail in coordinator memory. **Lost** enables the same
setting and removes one process. All trials use the same read and time
budgets. The forced loss includes the time to identify, meter and stop
the worker. It cannot predict how long a real failure detector will take.

| Engine | Retry | Median | GETs | Storage bytes | Network TX | Disk writeback |
|---|---|---:|---:|---:|---:|---:|
| ZeroDuck | Off | 6.49 s | 4,365 | 1,526,728 | 19.556 MB | 0 KiB |
| ZeroDuck | Enabled | 6.59 s | 4,365 | 1,526,728 | 19.557 MB | 0 KiB |
| ZeroDuck | Lost | 7.47 s | 4,621 | 1,589,704 | 20.639 MB | 56 KiB |
| DuckDB | Off | 14.23 s | 4,365 | 1,526,728 | 19.617 MB | 16 KiB |
| DuckDB | Enabled | 14.79 s | 4,365 | 1,526,728 | 19.642 MB | 8 KiB |
| DuckDB | Lost | 17.71 s | 4,621 | 1,589,704 | 20.752 MB | 24 KiB |

Three trials per setting and engine. All 18 returned 4,097. Keeping
descriptions available raised healthy median times by 1.6% for ZeroDuck
and 4.0% for DuckDB. The six forced losses each added **256 GETs
(5.9%) and 62,976 bytes (4.1%)**. All 268 index requests were unchanged.
Relative to healthy queries with retry enabled, the median rose by
13.3% and 19.7% respectively. A full restart of this input would need
4,365 additional GETs. Replacing just the lost tasks avoided about 94%
of that additional traffic by request count.

The coordinator held up to 639,571 bytes of serialized task descriptions
in memory in these runs, plus bookkeeping. Temporary Linux merge files
contained 131,264 bytes for ZeroDuck and 54,023 bytes for DuckDB in all
three settings. The last column measures writes reaching the block
device according to Linux cgroup counters. Delayed writeback can fall
in a different trial and temporary files can be deleted while still
in memory. A zero in that column does not mean there were no temporary
files. No recovery journal or object was written.

This is a narrow option for long reads. Losing an owner, losing the
coordinator, a second disappearance or an ambiguous in-flight failure can
still abort. The earlier [whole-query replay](rounds.md#failure-cost)
used a different failure scenario. It provides a reference for the
request count of a complete restart, not a paired timing comparison.

## How to interpret this comparison

* **One host.** The controller starts private Linux ARM64 containers.
  There is no real Kubernetes, EKS, Lambda or R2 in these trials. The
  object service uses an internal HTTPS network. A read-only Linux
  volume holds the objects. Workers have no dataset mount. The 64 MiB/s
  link is shared by all workers and the coordinator. The fixture adds
  no artificial per-GET delay. This measures actual container traffic
  on a local bridge. Internet latency and provider charges are outside
  this comparison.
* **Equal ceilings.** Each engine gets the same coordinator and up to
  four worker processes, each with one CPU, 256 MiB RAM, 340 MiB tmpfs,
  no swap and no OOM kills. The common object service separately has
  two CPUs and 512 MiB. The recovery comparison adds the same private
  192 MiB spill allowance per compute process. There is one stable
  merger on worker zero in these tests. It participates in reads.
* **One plan and one answer.** Each timed query includes binding, index
  selection, assigning work, SQL execution, merging and validation.
  Both engines use the ZeroDuck pool, signed selective reads, identical
  pins and the same SQL shape. The DuckDB 2.0.1 control executes the
  worker and reducer work in this harness. An independent physical
  DuckDB query supplies the reference answer. This measures the engines
  inside the same execution protocol. It cannot establish how a
  standalone DuckDB deployment or a cloud service would behave.
* **Bytes.** The storage meter counts the exact requested byte intervals
  before payload delivery. It adds hashes of the object path and interval
  modulo 2^256 to compare range multisets independently of response
  order. A separate per-process counter sums Linux interface TX once,
  including storage, HTTP, TLS, worker handoff and peer communication.
  It excludes the host's private test-control pipes. RX is checked
  separately for missing traffic. Wired bytes can include late ACKs
  and ordinary link housekeeping. File count, object GETs, payload
  and network bytes answer different questions.
* **Timing.** Modes rotate and engine order alternates at each setting.
  The benchmark excludes setup, reference checks and pauses between
  queries. p95 is the 19th fastest of 20 results. With this sample size
  one slow observation can change the ranking. Throughput divides
  completed queries by their total measured time. Queue wait is the
  maximum sampled age of an unassigned task in a four-task lookahead.
  Summed range wait across workers can exceed wall time. The controller
  separately measures total time for deployed workers, including standby,
  launch and shutdown. The coordinator is accounted for separately.
* **Writes.** The query performs no object uploads. The host first
  prepares a private local mirror and records the timing evidence.
  Optional local status files contain operator feedback. The physical
  lab carries that feedback through private pipes. Temporary reducer
  files on the Linux spill disk have a different purpose from a durable
  recovery journal. No new journal is written by this protocol.

## Controls and failed attempts

The first test of retirement during final aggregation returned 257,
but it had already folded 64 of 65 tasks. The last task ran on the
merger. No retiring reader still had counts. We rejected the test,
moved its boundary to 128 and **kept** the assertion that all three
readers held counts. The late-join test uses a separate 48-task
boundary. A separate early attempt stopped during setup on a Mac
memory warning. We stopped a four-result pilot while idle to add image
and trial-order checks. These pilots are excluded from the tables.

Docker reported an out-of-memory kill (exit 137) in the network-disabled
128 MiB **setup** process during the large CELLxGENE copy. The prior
16 cold, six warm and 16 packing checks were correct. We set them aside
to avoid mixing image versions. Large local copies now wait for disk
writeback every 8 MiB and at the end of the file, before the second
digest check and publication. This reduces dirty pages competing with
the importer. The kill alone does not identify which memory category
triggered it. An interrupted file is discarded and previously completed
content is verified before reuse. The importer finishes before timing
and has no access to remote storage.

An intermediate run of 46 queries passed the answer checks, but the
test controller blocked the first worker while the other three were
starting. One clock credited those workers for that interval before
they joined. A second clock omitted that interval from the queue wait.
Those results were set aside. A regression test delays authorization
and acknowledgement independently, then checks the sum of worker
times and the full wait. The archive also checks the first observed
four-reader assignment against the host's time of readiness and
confirmation of release.

The default guard waits for normal Mac memory pressure. The warning
persisted for over 20 minutes with the containers stopped. We kept
one successful CELLxGENE query under this guard separate and restarted
the matrix using the optional [Mac pacing checks](../../platforms/capacity_host.py).
Each query waits at least two seconds. A warning can qualify only after
at least 60 seconds of swap history. The runner requires at most
32 MiB swapped out over that interval, zero throttled pages, at least
3 GiB of file-backed pages, a reported memory-pressure free percentage
of at least 35%, one-minute load at most 70% of the logical CPU count
and at least 48 GiB of free disk. These are host signals. File-backed
pages and the percentage reported by `memory_pressure -Q` are not
guaranteed free memory. A critical reading at a check stops the group.
Five minutes without headroom also closes the deployment. A resume
requires the original snapshot, image fingerprints and pacing policy.

The archive includes host readings before each query. A warning can
still affect either engine during execution. Keep outliers and compare
the two modes in alternating order. Use a dedicated Linux machine to
confirm small differences or make deployment decisions.

## Reproduce

Run the archived checks without Docker, cloud credentials or the data.

```sh
python3 -B benchmarks/platforms/capacity_evidence.py --dump
.venv/bin/python -B workspace/check.py capacity-protocol capacity-report
```

To repeat timings use the [local platform setup](../../platforms/README.md#lightweight-local-comparisons-on-a-mac)
with the pinned native binaries, DuckDB 2.0.1 and the existing verified
physical inputs. The small fixtures use the first 257 and 641 entries
of the S18 physical inventory. The other fixtures use the original
80-file spill input, 45-file CELLxGENE snapshot and 4,097-file index.
The trial runner refuses changed file hashes. No R2 credentials are
required.

```sh
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/census"
mkdir -p .build/elasticity
.venv/bin/python -B benchmarks/platforms/laboratory.py start --mirror-only
.venv/bin/python -B benchmarks/platforms/direct_fixture.py
for study in cold burst small wide cells retry; do
  .venv/bin/python -B benchmarks/platforms/capacity_trials.py \
    "$study" ".build/elasticity/repeat-$study.gz" --resume --pace-mac || break
done
.venv/bin/python -B benchmarks/platforms/capacity_evidence.py --folder .build/elasticity --prefix repeat
.venv/bin/python -B benchmarks/platforms/laboratory.py stop
```

Omit `--pace-mac` on Linux or for the default guard on macOS.
Use `--through 1` to check a single repetition before completing a
series. Interrupted receipts stay in the neighboring `.partial` file.
Only a completed matrix is eligible for the archived report. The loss
test sends SIGKILL to its own labeled, disposable reader. The control
plane uses an internal bridge, and the only data volume it can remove
during teardown is the study's private temporary mirror.
