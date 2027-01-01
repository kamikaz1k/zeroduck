# Indexed analytical SQL on four workers

The [capacity audit](../../analytics/CAPACITY.md) compares the indexed
reader, DuckDB and Iceblood on the same local files. See the [original
58 cases](boundaries/before.json) and [expanded results](boundaries/current.json).
All 58 now match. The network and timing numbers below describe earlier
builds with explicit 4 MiB partial and 8 MiB output limits.

31 December 2026 · [SQL and limits](../../../engine/sql/analytics/README.md) ·
[Plan](../../analytics/PLAN.md) · [Trials](paired.json.gz) ·
[Offline audit](../../analytics/qa_report.py) · [Instruction checks](proofs.json)

The [January text study](strings.md) compares Zstandard, Snappy,
grouping and local SF1 controls against DuckDB. Its [follow-up on text
filters](strings.md#checking-text-membership) compares three ZeroDuck
versions on the same files.
The [four-worker LINEITEM study](lineitem.md) covers Q1 and Q6 at SF1.
The [local single-CPU study](local.md) repeats both queries and adds
Q12 on two tables. The following sales and CELLxGENE timings belong to
the earlier 12,288-byte build.

ZeroDuck took **1.56 s** and DuckDB 2.0.1 took **2.32 s** when adding the
median times for the eight different statements that read data. ZeroDuck
had the lower median on all eight. The six synthetic sales queries gave
2.26× by summed time. The two CELLxGENE queries gave **1.12×**. They
accounted for 92% of Parquet traffic and 68% of ZeroDuck time.

These are warm-pool comparisons on a single Mac with an isolated Linux
HTTPS server. They measure the whole query inside that pool. They do
not establish multi-host scaling, cloud latency or a universal speedup.
The default reader and earlier fixed-shape workers are separate programs.

## End-to-end measurements

Four repetitions per engine, alternating order and rotating the first
statement. Times are medians in ms. GETs include the index. Each row
used identical file versions, row groups, columns, byte ranges and
assignments on both engines. The Parquet column shows data bytes alone.

| SQL | Groups | GETs | Parquet bytes | ZeroDuck | DuckDB | DuckDB / ZeroDuck |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Revenue by region and category | 8/64 | 13 | 718,764 | 76.6 | 152.8 | 2.00× |
| Two keys and eight measures | 8/64 | 13 | 718,764 | 87.6 | 195.9 | 2.24× |
| Text and quantity filters | 8/64 | 21 | 892,503 | 84.5 | 196.2 | 2.32× |
| Five scalar measures | 8/64 | 21 | 562,032 | 78.2 | 165.0 | 2.11× |
| First 50 projected rows | 8/64 | 29 | 978,301 | 92.6 | 217.1 | 2.34× |
| Top accounts | 8/64 | 21 | 827,708 | 83.5 | 208.7 | 2.50× |
| Two sparse features | 6/16 | 10 | 14,738,533 | 349.9 | 393.7 | 1.13× |
| Top cells | 16/16 | 21 | 39,475,734 | 706.8 | 786.5 | 1.11× |
| Control · absent key | 0/64 | 1 | 0 | 17.5 | 91.1 | 5.20× |
| Control · top accounts with 256 group slots | 8/64 | 21 | 827,708 | 97.7 | 198.0 | 2.03× |

The summed ratio uses the total time for one pass. The geometric mean
gives every speed ratio equal weight. Both exclude the miss and the
repeat of top accounts with forced ZeroDuck spill.

| Independent round | Summed ratio | Geometric mean |
| --- | ---: | ---: |
| [Initial](initial.json.gz) | 1.547× | 1.976× |
| [Cancellation fix](cancellation.json.gz) | 1.465× | 1.858× |
| [Separate index formats](paired.json.gz) | **1.485×** | **1.886×** |

The initial round preceded the bypass controls and saving individual
averages. The last round includes the package fix described below. The
native programs, data and budgets were the same throughout. In the last
round, DuckDB won two of 40 individual pairs. It took 235 ms to ZeroDuck’s
251 ms on the first top-accounts pair and 385 ms to 393 ms on the last
sparse-feature pair. The dashboard shows all three rounds separately.
The detailed table uses the final round.

## Same limits and a separate correctness check

* Four dedicated readers and one coordinator, each limited to one CPU,
  256 MiB and no swap. Per-query scratch was 200 MiB split five ways.
  The mirror had a shared 64 MiB/s budget and no artificial delay.
  Each engine ran alone. Creating the index and starting containers
  were outside the clock. The timer includes binding, planning, lookup,
  worker program startup, reads, computing partials, merging and rendering
  CSV. It excludes returning the final CSV to the benchmark client.
* The shared scheduler binds the statement and selects ranges for both.
  ZeroDuck executes the SQL in three ZeroLang programs. For the comparison
  the harness stages only the chosen chunks in a temporary sparse file
  with a projected footer. It runs stock, single-thread DuckDB CLIs for
  worker and merge SQL, exchanging typed CSV. The [equivalent statements](../../analytics/qa_cases.py)
  are specific to the comparison. CSV is a harness choice. Timings include
  this adapter. An embedded API or a different distributed plan could
  change the result.
* A separate DuckDB connection executes each original SQL statement over
  **all** input files without the index or the distributed rewrite.
  Every output row, NULL and exact value must match. Ranked answers keep
  their order. The tolerance for AVG is 1e-14 relative or 1e-15 absolute.
  The [receipt](paired.json.gz) retains the exact-cell digests and the
  averages. All 80 timed answers, two resource profiles and four bypass
  checks passed. No trial with a failed output or unmatched range counts.
* The Mac load guard pauses between queries. All timed starts had at
  least 99 GiB free, zero swap-out growth over the preceding minute and
  load below 70% of logical CPU count. Memory pressure was elevated on
  46 of the 80 starts. See the [guard](../../platforms/capacity_host.py).

## What moved and what was written

One pass over the eight main queries per engine used **110 data GETs**
(58,912,339 bytes) and **39 index GETs** (580,727 bytes). Summing the
median bytes sent by compute and storage interfaces, including protocol
overheads, gives 61.43 MB for ZeroDuck and 61.26 MB for DuckDB. Counting
all 40 timed executions per engine including controls gives 684 GETs and
241,635,740 storage bytes each. Total transmitted traffic was 251.30 MB
and 250.06 MB respectively. Interface traffic includes worker messages
and the mirror's responses. Do not add storage bytes again.

* **Object storage.** Zero query writes, checkpoints or uploads. A separate
  setup step built the immutable data and index objects. The Linux volume
  held 54 objects totalling 55,652,102 bytes. The compute processes
  could only access these through the read-only service. No R2 bill was
  incurred by this test.
* **Local temporary writes.** The top-accounts stress case wrote 3,216,960
  bytes in the readers and 2,390,720 in the merger. The same result with
  4,096 slots used no spill. Keeping these groups in memory saved 5.61 MB
  and about 14 ms here. The DuckDB harness staged 836,516 bytes in both
  cases. Its own internal spill is unknown. DuckDB retained its normal
  group implementation and the same CPU, RAM and scratch limits.
* **Linux block writes.** The timed intervals reported zero bytes for both
  engines. Cached writes can be discarded or flushed later.
  These counters cannot replace the logical counts above.
* **Worker traffic.** Top accounts had 2.39 MB of uncompressed binary
  partials versus 0.25 MB of CSV. Compression reduced the total interface
  difference to about 176 kB. Each task still has a 4 MiB uncompressed
  reply cap. Intentionally exceeding a cap returns an error without a
  partial answer. Large outputs need streaming between these stages.

A separate forced-spill run sampled all five cgroups every 5 ms. Combined
memory peaked at 157.9 MiB and 235.4 MiB in samples. The maximum number
of open descriptors seen together was 85 and 72. The oldest sample was
13 ms and 9 ms respectively. Eight of 141 and 33 of 294 process samples
missed some descriptors while processes were changing. These are sampled
observations. Short peaks can be missed. The CLI reserves handles during
admission and relies on deployment limits for memory enforcement.

## Additional checks

The original [Linux tests](../../analytics/qualify.sh) exercised 51 binding and
rejection cases and compared 316 complete results. The 158 direct
executions include reversed files and forced spill. Another 131 use
local indexes or bypass them, including NULLs, hash collisions, unknown
coverage and keys that reach group 64. The remaining 27 run over HTTP
socket pairs using the actual endpoint with a simulated storage service.
The publisher also rejected a deliberately incorrect native posting.
The expanded suite now has 98 binding checks plus the
[date and decimal regressions](lineitem.md#additional-validation).

An early attempt to share the two root validators changed the digest
of the historical scatter worker. Two archive checks caught this. The
new catalog now has its own format-specific validation and still shares
the bounded page traversal. The S13 package is byte-identical to its
archived version again. Cross-format pins, mismatched schemas, missing
coverage, bad inventory bounds and exhausted page allowances must fail
before any data read.

In this earlier build a 12 MiB message budget let a two-reader query
run one task at a time. At 8 MiB the fixed reply reservation stopped
the query before it contacted any worker. The [A06 protocol](../../analytics/CAPACITY.md)
now streams native responses when the old envelope will not fit.
The earlier fault cases rejected
incorrect plans, stale responses, wrong GET or byte counts and a lost
peer. A late reply to a closed connection originally produced a broken
pipe at the endpoint. The handler now recognizes this cancellation.

The [instruction proofs](../../../verification/README.md#analytical-sql-on-pinned-columns)
cover 312 bytes across 34 fragments in the expanded reader. Whole-reader
correctness remains open. The release packages were also checked in isolation without the
benchmark controls or a DuckDB binary.

## Index coverage and smaller reads

Sales used 524,288 synthetic rows in eight files (15,861,129 bytes).
The region list produced 16 index hits in eight groups. Reading each once
cost 718,764 data bytes versus 5,864,782 without pruning, an **88%**
reduction for the same answer. A missing key needed a single 474-byte
index GET versus 2,581,265 data bytes without pruning. The full-read
controls are for correctness only.

CELLxGENE used the first four groups from each of four real files,
14,998,952 rows in 39,484,087 bytes. The original pages were retained.
The initial pair of rare identifiers was absent from this slice. Before
timing we chose the first two IDs in numeric order present in exactly two
files, 87 and 115. We kept a second pair, 1805 and 16383, that touched
every row group. The sales miss remains a separate control.

The [page model](../../analytics/qa_pages.py) uses observed page boundaries,
row overlaps, headers and dictionary bytes in these same files. It assumes
an index already knows every feature page with a hit. The second estimate
also reads gaps up to 64 KiB to combine adjacent requests within a group.

| Key matches | Measured data bytes / GETs | Estimated pages only | Estimated with gaps |
| --- | ---: | ---: | ---: |
| 8 rows in 8 feature pages | 14,738,533 / 6 | 798,837 / 28 | 930,753 / 25 |
| 184 rows in 166 feature pages | 39,475,734 / 16 | 9,659,653 / 424 | 13,611,303 / 165 |

At 64 MiB/s the smaller transfers would free about 206 and 385 ms of
link time. The extra 19 and 149 requests can consume that saving. The
[saved layout](layout.json.gz) supports offline recalculation. No new
page index has been deployed. Its size, maintenance costs, additional
index reads, request concurrency and latency still need measurement.

## Reproduction

Run the receipt and negative tests offline from the repository root.

```sh
python3 -B -S benchmarks/analytics/qa_report.py --check-dashboard
python3 -B -S benchmarks/analytics/test_receipt.py -v
bash engine/sql/analytics/build.sh
bash benchmarks/analytics/qualify.sh
```

The first two commands need only Python. The others use the [workspace
tools](../../../workspace/README.md) and the ARM64 Linux guest. To run
the historical study with its pinned image, use revision `0c357f4`.
Prepare the [offline mirror lab](../../platforms/README.md#lightweight-local-comparisons-on-a-mac)
and the CELLxGENE snapshot in `.build/census/stage-large1/closed`. Use
fresh fixture and output paths. Run only one lab at a time.

```sh
source benchmarks/platforms/env.sh
export PYTHONPATH="$PWD/benchmarks/analytics:$PYTHONPATH"
study=benchmarks/analytics/qa_study.py
work=$(mktemp -d .build/sql-study.XXXXXXXX)
.venv/bin/python -B "$study" prepare --fixture "$work/input"
.venv/bin/python -B benchmarks/platforms/laboratory.py start --mirror-only
.venv/bin/python -B "$study" run --fixture "$work/input" --reps 4 --output "$work/pairs.json.gz"
.venv/bin/python -B benchmarks/platforms/laboratory.py stop
python3 -B -S benchmarks/analytics/qa_report.py "$work/pairs.json.gz"
.venv/bin/python -B benchmarks/analytics/qa_pages.py "$work/input"
```

If the timed study stops early, stop the private lab manually and retain
the partial log. The strict report expects the complete, pinned dataset.
For a smaller sales-only test, use `--quick` during preparation and omit
the final two analysis commands.
