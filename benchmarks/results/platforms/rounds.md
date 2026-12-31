# S18 · Indexed SQL beyond 1,024 tasks

[Try it](../../../engine/sql/exchange/README.md#distributed-sql-on-pinned-tables) · [Dashboard](../../movielens/README.md) · [Earlier operator results](relations.md) · [Protocol model](../../../verification/scatter/README.md#staged-merges)

One coordinator assigns work to four existing workers. The same workers
merge the results. The [storage follow-up](mirror.md) tests serving
the same input from a private Linux volume. Once a batch is complete, each reducer keeps sorted
counts for its keys and the coordinator discards the old task records.
Joining, deduplication and ranking use the complete counts. A batch winner
can lose the final ranking.

**The revised build completed 102,425 tasks, keeping 256 active
task records at a time.** Both engines returned 409,700 distinct IDs.
An independent verifier checked all 819,400 rows from the 409,700
original files. The large run stresses file fragmentation. The
1.35 billion-row CELLxGENE study below tests a different workload.

| [Final large run](rounds-tree.json.gz) | ZeroDuck | DuckDB 2.0.1 control |
|---|---:|---:|
| Time, one query per engine | 12m 28s | 26m 43s |
| Storage GETs | 435,923 | 435,923 |
| Bytes returned by storage | 152.60 MB | 152.60 MB |
| Worker to worker | 27.62 MB | 25.99 MB |
| Coordinator requests and replies | 450.46 MB | 446.07 MB |
| Total application payload | 630.68 MB | 624.65 MB |
| Linux network traffic, including overhead | 2.024 GB | 2.042 GB |
| Of which storage link | 1.071 GB | 1.072 GB |
| Object-store writes | 0 | 0 |

The time ratio was **2.14×** for this one pair. The coordinator peaked
at 55.9 MiB and the largest reader at 53.5 MiB across both runs. Across
all 12 suites the respective maxima were 78.7 and 103.1 MiB. Peaks are
container-wide readings across an entire suite, including both engines.
They cannot be assigned to one engine. The original and revised
implementations together produced **344 checked answers in 92 cases**.
Of these, 316 answers in 84 cases used the revised implementation.
Controls include 22 executions with injected failures. Every completed
answer agreed with the independent SQL reference. No query wrote
anything to object storage.

## What the comparison measures

Queries execute in separate local Linux ARM64 containers on one Mac.
The coordinator and four workers each have one CPU, 256 MiB including
tmpfs, and no swap. This totals five CPU quotas and 1,280 MiB for each
engine. The 340 MiB filesystem limit per container sits inside its
memory quota, so a write to scratch can run into the memory limit first. Both engines use this same pool, read-only index,
physical Parquet, TLS routes and request limits. A reducer reuses a
worker slot. The storage emulator sits outside the compute budget.
The fixed pool uses two or four reducers, 48 MiB of spill space per stage,
8 MiB per partial, a 24 MiB raw run limit per reducer across both sides,
and two separate 64 MiB caps on final input and result. The tests raise
the query deadline to two hours and use 1 GiB of data reads, 256 MiB of
index reads, a million data GETs and 100,000 index GETs as hard ceilings.

The DuckDB 2.0.1 control runs its own SQL over Parquet and typed CSV
partials inside the same distributed harness. Both paths use the same
native SQL binder, routing convention, coordinator and final merge.
Timing starts at query execution, includes planning and finalization,
and excludes starting the pool, reference generation, instrumentation
outside the request and client delivery. The comparison measures
two distributed execution paths. A standalone DuckDB process would be
a different comparison.

Separate single-threaded DuckDB SQL checks the complete answer including
order, multiplicity, byte length, row count and SHA-256. The reference
reads original Parquet for the small inventories, CELLxGENE, skew and
emulator fixtures. For the two larger synthetic inventories, it reconstructs
every row from the independent generator after binding the physical file
inventory to a digest. Both timed engines read the actual selected files.

A separate [physical verifier](../../platforms/round_files.py) checks
each file digest and both rows, including the row that the predicate
excludes. It runs the original SQL against all the verified rows after
4,097, 40,970 and 409,700 files. The first verifier attempt exhausted its
own 128 MiB limit as the database cached metadata for new files. The
[smaller reproduction](../../../BUGS.md#observation--object-cache-in-the-independent-file-check)
shows the counter growing by 498 bytes per new file. Reopening the
verifier every 32,768 files limits that cache. The timing runs and their
resource limits are independent of this local check.

A 409,700-file test built from tiny synthetic files stresses the number
of tasks a query can execute. The full input is 276.14 MB. It provides
no evidence for petabyte throughput.

## Crossing the earlier limit

Each tiny file holds two rows. The test selects the positive ID from
every file. All distinct IDs survive to the end, so stopping early or
adding local distinct counts would be unsafe for general queries.
Every row in this table used at most 256 live task records. The two-input
join used separate snapshots. The early versions used a new connection
for each GET.

| Early build and query | Tasks | Runs per engine | ZeroDuck | DuckDB | Storage GETs each |
|---|---:|---:|---:|---:|---:|
| 4,096 files, exact distinct | 1,024 | 1 | 10.35 s | 18.42 s | 4,361 |
| 4,097 files, exact distinct | 1,025 | 3 | 11.01 s | 19.80 s | 4,365 |
| 4,097 files, top ten grouped counts | 1,025 | 1 | 12.98 s | 23.89 s | 4,365 |
| 4,097 plus 4,096 files, pair count | 2,049 | 3 | 23.30 s | 40.00 s | 8,726 |
| 40,970 files, plain messages | 10,243 | 1 | 1m 58s | 3m 45s | 43,596 |
| 409,700 files, compressed messages | 102,425 | 1 | 20m 48s | 37m 41s | 435,923 |

Repeated measurements are medians. Single runs demonstrate completion
and costs on one shared host. They cannot establish a stable speed ratio
or tail latency. [Boundary cases](rounds-edge.json.gz) ·
[10,243 tasks](rounds-large.json.gz) · [First large run](rounds-soak.json.gz) ·
[Independent physical results](rounds-files.json).

The 4,097 files cost **1.53 MB of storage reads** either way. Assigning
one file per task moved 15.23 MB in ZeroDuck and 14.99 MB in DuckDB.
Assigning four per task moved 6.72 MB and 6.66 MB. With four per task,
compressing the coordinator messages reduced ZeroDuck's share of those
messages from 10.56 MB to 4.92 MB. At the time, this only changed its
median query from 11.25 s to 11.01 s. Saving bytes and saving latency
are different outcomes.

### Why the repeated merges matter

The first large run kept one updated set of counts per reducer. The
revised version can leave old runs untouched until another range of
roughly the same size arrives. The decision uses task numbers, so a
particular value, filter or distribution need not be recognized.

For the 409,700-file test, 400 full batches covered the first 409,600
files. The last 25 tasks supplied the remaining 100 files. Every selected
key was distinct. The revised ZeroDuck run kept at most eight runs per
owner, and carried 5,068 unchanged runs across the barriers in total.
The [independent counter check](../../platforms/round_evidence.py)
uses the binary expansion of the batch number to predict which runs
must be read again. It matched the 50,932,160 bytes processed by the
intermediate merges. Under the old policy the **model** gives
1,333,734,208 bytes. The earlier version didn't record this counter.

| ZeroDuck on identical inputs | Earlier | Revised |
|---|---:|---:|
| Intermediate spill runs created | 10,706 | 112 |
| Intermediate scratch written | 3,387.40 MB | 26.22 MB |
| Intermediate scratch read | 3,387.40 MB | 26.22 MB |
| Peak scratch per intermediate merge | 3.28 MB | 2.10 MB |
| Time in intermediate merges | 30.60 s | 22.21 s |
| Application traffic | 626.76 MB | 630.68 MB |
| Whole query | 20m 48s | 12m 28s |

Why did scratch drop more than the amount of input? Small merges can
stay under the in-memory limit of 8,192 keys. Processing the entire
prefix repeatedly crossed that limit and caused extra spill passes.
Both final merges still peaked at 3.28 MB of scratch. Scratch here is
container memory used as a temporary filesystem. These are logical
bytes written, with no claim about physical SSD wear.

The earlier run also opened a fresh HTTPS connection for each range.
Combining batches differently saved only **8.4 seconds** inside those
merges. The full change was about **500 seconds**. The two long runs
cannot isolate the effects of connection reuse, changing host load or
other implementation changes. Use the [fixed-version comparison](#when-smaller-batches-help)
to evaluate the merge policy on its own.

## Correctness cases that would expose early pruning

- On one fixture, key 42 placed second in every physical file. Combining
  all the counts first produced 48 matches on each side of the self-join
  and 2,304 pairs. Discarding local runners-up would lose the winner.
  The held-out snapshot instead ranked key 11 first with 40,000 pairs.
- With equal counts, the minimum signed 32-bit key sorted ahead of the
  maximum. A list of distinct values contained one NULL. The distinct
  count excluded it. All-NULL and empty join inputs produced no matches.
- The same filter on both sides can still require two reads. Matching
  IDs to values gave 288 pairs. Matching values to values gave 6,529.
  Only identical keys and predicates on the same input can share counts.
- On 1,048,577 distinct keys, the top ten ranked join took **235 ms**
  for ZeroDuck and **401 ms** for DuckDB, medians of five runs each.
  They read 5.44 MB from storage and moved 6.93 MB and 7.59 MB in total.
  A separate test returned all 1,048,577 distinct matching keys in order.

[Column cases](rounds-emulator-columns.json.gz) ·
[Ranking](rounds-emulator-rank.json.gz) ·
[Join cases](rounds-emulator-joins.json.gz).

## Real rows and uneven joins

The [CELLxGENE study](rounds-real.json.gz) used a pinned, compacted
snapshot of 1,347,714,137 rows in 45 Parquet files (3.60 GB). The local
HTTPS mirror served the same bytes to both engines. The selective
distinct count for feature 2085 found **40 IDs**. It read 101.01 MB
of Parquet across 23 files, 2.80% of the snapshot's file bytes. Eight
additional index GETs returned 223 kB. Index and data reads, network
traffic within the pool and finalization are inside the timing.

| Indexed query | Answers | GETs | ZeroDuck | DuckDB | Application traffic, ZeroDuck / DuckDB |
|---|---:|---:|---:|---:|---:|
| Distinct cell count | 40 | 46 | 320 ms | 531 ms | 101.49 / 101.49 MB |
| Top values by self-join count | 3 rows | 46 | 329 ms | 495 ms | 101.49 / 101.49 MB |
| Rank by matching cell IDs between features | 0 rows | 179 | 1,194 ms | 1,698 ms | 454.35 / 454.34 MB |
| Rank by matching values between features | 1 row | 179 | 1,214 ms | 1,510 ms | 454.33 / 454.33 MB |
| Rank matching IDs with a synthetic second input | 10 rows | 83 | 514 ms | 841 ms | 103.11 / 103.24 MB |
| Synthetic skew, rank by match count | 10 rows | 74 | 371 ms | 994 ms | 3.19 / 3.49 MB |

All six rows show medians of five runs per engine. The original cell-ID
join between features 2085 and 16383 returned zero rows. We kept it and
[added three rankings](rounds-matched.json.gz) to exercise real output.
The value join used the same two filters. It found 4,557 pairs for one
shared integer value. This comparison tests query semantics, with no
interpretation of the underlying measurements.

The [uneven synthetic input](rounds-skew.json.gz) has 816,384 rows.
A single key accounts for 134,217,728 of 134,352,896 pairs. Ordering
the first 50 duplicate keys returned exactly 50 rows. Asking for all
distinct matches returned 131,073. That input also supplied a second
snapshot for the mixed tests in the table.

## When smaller batches help

The planner keeps the normal one-batch path when a query fits. On the
same million-key exact distinct query, forcing four batches cost an
extra 162 ms for ZeroDuck and 229 ms for DuckDB. Setting the window
to one is a stress test. The following pairs differ only in window
size (first two) or in how workers combine their inputs (last two).
All use the same 16 files. Each entry is a median of five executions.

| Tasks per batch | Merge policy | ZeroDuck | DuckDB | ZeroDuck writes in early merges | Peak per merge |
|---:|---|---:|---:|---:|---:|
| 256 | Finish in one batch | 175 ms | 334 ms | 0 | 0 |
| 4 | Similar sizes | 337 ms | 563 ms | 46.14 MB | 4.19 MB |
| 1 | Reprocess every previous count | 1,042 ms | 3,036 ms | 369.11 MB | 7.86 MB |
| 1 | Similar sizes | 704 ms | 1,975 ms | 79.70 MB | 4.19 MB |

The [merge comparison](rounds-emulator-merge.json.gz) processes adjacent
runs when the newer run reaches the older one's size class. Older runs
stay on their original worker until needed. Each of the 15 intermediate
merges still completes before the coordinator releases task records.
The amount of ZeroDuck input processed in those merges fell from
125.84 MB to 33.56 MB. The lower peak local usage and 78% reduction in
temporary writes cost about 23 kB more in messages. DuckDB's serialized
inputs went from 69.15 MB to 18.46 MB. The CLI doesn't quantify
comparable scratch writes. The harness alternates engine order within
each condition. Conditions run in sequence, so some host effects remain.

## Where the network traffic went

All four runs below selected **exactly the same 4,097 Parquet ranges
and 268 index pages**. Together those responses were 1.53 MB. Each
row is one observation per engine. MB here and throughout the tables
are decimal. The separate limits in MiB use powers of two.

| Per-task policy | Parquet connections | ZeroDuck time | DuckDB time | ZeroDuck Linux TX | DuckDB Linux TX |
|---|---:|---:|---:|---:|---:|
| 4 files, fresh connection per GET | 4,097 | 11.87 s | 23.55 s | 30.94 MB | 31.21 MB |
| 4 files, reuse connections | 1,025 | 8.49 s | 17.15 s | 20.48 MB | 20.67 MB |
| 4 files, reuse, plain control messages | 1,025 | 7.13 s | 16.32 s | 26.21 MB | 26.27 MB |
| 8 files, reuse connections | 513 | 4.83 s | 9.05 s | 14.34 MB | 14.47 MB |

Connection reuse within a task cut ZeroDuck storage-link bytes from
21.18 MB to 10.74 MB. Both request counts and response payloads were
unchanged. Each range still has its own grant and version check. The
storage link is part of the total. It includes requests as well as
responses. With four files per task and reuse, compressed control
messages saved about 5.7 MB on the network but took longer in this
single pair. A latency benefit from compression is still unproven.

The same connection policy mattered less for the 45 larger CELLxGENE
files. In three runs per setting, both engines used 38 data GETs and
eight index GETs. Reuse cut the number of Parquet connections from 38
to 12. It took ZeroDuck's median Linux traffic from 102.79 MB to
102.62 MB. Allowing eight files per task brought the connection count
to three and traffic to 102.49 MB. The time changed from 282 to 254 ms
for ZeroDuck and from 372 to 284 ms for DuckDB when moving from two
to eight files per task with reuse. Only three tasks remained for four
workers. This sample doesn't establish eight as a general default.

On the much smaller files, a ranked join used 2,049 tasks over two
snapshots. All 4,096 matches belonged to key 1. Both returned that key
and count after eight intermediate merges. The times were 14.89 s
and 32.78 s. The measured traffic was 40.90 MB and 41.24 MB. The
two engines shared the same 8,726 GETs.

## Failure cost

Every trial used the same four reachable endpoints. Losing a reply and
losing the data behind that reply have different consequences. If a
worker still has its merge receipt, it can acknowledge a retry without
counting again. If it confirms that state is gone, the normal behavior
is to stop. `--peer-replay` allows one full restart on the same pins.
The first attempt still counts against the query's limits.

The [metered test](rounds-interfaces.json.gz) removed one worker's saved
map data just before the final merge of a grouped top ten. Its 1,025
tasks had all completed. Each complete answer matched direct SQL.
Each row below is one run, including all attempts.

| Query | GETs | ZeroDuck | DuckDB | ZeroDuck Linux TX | DuckDB Linux TX |
|---|---:|---:|---:|---:|---:|
| No failure | 4,365 | 7.58 s | 15.44 s | 19.70 MB | 19.84 MB |
| Late loss and replay | 8,730 | 13.94 s | 32.21 s | 39.42 MB | 39.76 MB |

Across the study, 11 paired fault cases cover left and right map
replies, merge and cleanup acknowledgements, owner replies and lost
state. Five use replay. They test simulated state loss on a reachable
worker. Coordinator crash recovery with a retained volume belongs to
the separate [single-merger path](compute.md). The dedicated pool
cannot yet continue with a permanently missing endpoint. The new
protocol never writes checkpoints to object storage.

## Accounting

Storage payload includes every accepted range and index page. Worker
RPC includes messages in both directions, including final owner replies.
Peer payload includes inter-worker requests and responses. A partition
kept on its own slot needs no network transfer. The sum of these three
is observed application traffic. Uncertain transfers in a failed attempt
have a separate conservative budget. The metered suites also sample
Linux network interfaces in the six containers outside the timed request.
Summing transmitted bytes once includes HTTP and TLS, connection setup
and local bridge overhead. Adding received bytes again would double count.
The 512 MiB exchange allowance bounds the worker pulls and reserved owner
replies. The control channel has per-message limits. Neither limit is a
hard cap on the sum of TLS, headers, storage and coordination traffic.
In the long ZeroDuck run, 100.79 MB of Parquet plus 51.81 MB of index
payload expanded to 630.68 MB at the application level and 2.02 GB
across the Linux interfaces. The corresponding ratios were **4.13×**
and **13.27×**. On the 45-file selective query the network ratio was
only **1.014×**. These ratios use total bytes received from storage,
including index pages, as the denominator.

A check rejects other active links and large differences between total
received and transmitted bytes. This host also exposes idle tunnels.
The first setup rejected them before dispatch. After allowing only idle
extra links, the recorded runs used the same six Ethernet interfaces.
A separate reference setup stopped before timing because the DuckDB
client still had an open result. The verifier now drains that result
before registering the next table. Neither setup contributed timings.
These local measurements do not estimate cloud latency or a bill.

## Reproduce the audit

Run `python3 workspace/check.py rounds-protocol rounds-model rounds-report`
to replay the controls, TLC checks and [receipt audit](../../platforms/round_evidence.py).
The checks use saved results. Add `peer-guest relations` for the native
differential suite and the ten instruction contracts. The full procedure
is in the [workspace](../../../workspace/README.md#choosing-checks).

The [packaged CLI smoke test](../../platforms/peer_smoke.py) ran outside
these timings with no DuckDB executable in the public images. Its
[24 checks](rounds-cli.log) produced 16 exact successes and eight safe
refusals with empty standard output. The physical ARM64 suite covers all
54 operator and key choices on plain and dictionary-encoded Parquet,
including matching NULL behavior. It also crosses the old boundary on
both inputs in the same query. The bounded protocol model, instruction
checks and runtime comparisons have separate scopes.

For new timings, use the [prepared local lab](../../platforms/README.md#start-a-local-lab).
The [matrix](../../platforms/round_matrix.py) fixes the inputs, SQL,
limits, execution order, repetitions and failure injections. The
[runner](../../platforms/round_trials.py) refuses an existing output.
The three earlier archives (`edge`, `large`, `soak`) pin the previous
operator hashes. Running their queries now uses the current implementation.
The `emulator-merge` experiment holds the implementation fixed and changes
only the merge policy. The `interfaces` pairs independently vary connection
reuse and control-message compression.

The emulator suites use the lab's `pin1`, `pin2` and `million` fixtures.
The mirror suites also need the private CELLxGENE capture and the
[Iceberg writer fixtures](iceberg.md#reproduction-and-boundaries).
The commands below name the paths used by this study. Create only missing
fixtures in a fresh lab. The inventory creates over 400,000 files and
requires at least 36 GiB of available space. Do not run two timed
suites concurrently.

```sh
source benchmarks/remote_stream/env.sh
base=.build/iceflow
.venv/bin/python -B benchmarks/remote_stream/writer_fixture.py "$base/inventory" --files 409701
for n in 4096 4097 40970 409700; do
  .venv/bin/python -B benchmarks/remote_stream/writer_scale.py "$base/inventory" "$base/pub${n}" "$n"
done
.venv/bin/python -B benchmarks/remote_stream/writer_rewrite.py "$base/real3-src" "$base/real3"
.venv/bin/python -B benchmarks/remote_stream/writer_join.py "$base/join1"
```

With the planner and scatter images built, run the following from the
project root. The `tree` case runs 102,425 tasks per engine and may take
about an hour on this host. Keep the exact source files private.

```sh
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python:$PWD/benchmarks/census"
bash engine/sql/exchange/build.sh
out=$(mktemp -d .build/round-study.XXXXXXXX)
.venv/bin/python -B benchmarks/platforms/direct_fixture.py
.venv/bin/python -B benchmarks/platforms/peer_smoke.py
.venv/bin/python -B benchmarks/platforms/round_files.py "$out/files.json"
for suite in emulator-columns emulator-rank emulator-joins emulator-merge skew real matched interfaces tree; do
  .venv/bin/python -B benchmarks/platforms/round_trials.py "$suite" "$out/$suite.json.gz"
done
```

The local HTTPS mirror validates the granted path, expected version, range
and grant shape. It does not authenticate AWS signatures. The emulator
provides a separate storage implementation. Managed Kubernetes, physical
host loss, hosted Lambda and direct R2 were outside this study.
