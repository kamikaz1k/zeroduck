# Q12 on two local Parquet snapshots

31 December 2026 · [Native reader](../../../engine/sql/analytics/README.md#local-inner-join) · [Study driver](../../analytics/qa_join_study.py) · [Independent audit](../../analytics/qa_join_report.py)

The original TPC-H Q12 query joined 6,001,215 line items to 1,500,000
orders and matched both rows of DuckDB’s SF1 reference answer. The
earlier [worker study](lineitem.md) ran Q1 and Q6 only. There is no
official TPC-H score.

| Shipping method | High priority | Other priority |
| --- | ---: | ---: |
| MAIL | 6,202 | 9,324 |
| SHIP | 6,200 | 9,262 |

## Measurements

**DuckDB finished first in every paired run of the four filtered
queries.** Counting all shipments by priority was effectively tied.
ZeroDuck finished that one first in three of the five pairs.
All 50 timed answers and 10 warm-ups matched. Times below are medians
in milliseconds. The rightmost column divides elapsed medians. A value
above one means DuckDB took less time.

| Statement | Rows | ZeroDuck ms | DuckDB ms | ZeroDuck CPU ms | DuckDB CPU ms | ZeroDuck ÷ DuckDB elapsed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Q12 · shipping priority | 2 | 542.6 | 288.5 | 536.0 | 287.0 | 1.88× |
| 1996 · three modes | 3 | 640.7 | 265.9 | 636.1 | 264.8 | 2.41× |
| All shipments by priority | 5 | 483.4 | 481.7 | 475.2 | 479.6 | 1.00× |
| Q1 · price summary | 4 | 1060.4 | 488.2 | 1033.0 | 485.6 | 2.17× |
| Q6 · discount revenue | 1 | 409.0 | 265.5 | 386.6 | 264.7 | 1.54× |

The Q12 runs ranged from **526 to 1,028 ms** for ZeroDuck and **232
to 439 ms** for DuckDB. In the slowest pair both commands also used
about twice as much CPU as in the first. A fixed virtual CPU does not
control which physical core runs it. Mac memory pressure was at the
warning level on 49 of 50 timed starts. Every start met the same
preflight thresholds, with at least 95 GiB free on disk and at most
22,740,992 bytes of swap-outs in the preceding observation window.
Keep all five pairs in view. This short series does not measure
tail latency or establish how another machine will perform.

**Why did the Q1 and Q6 comparison change?** On the earlier four-reader
mirror, ZeroDuck streamed the ranges as they arrived. The control first
staged projected files and ran a DuckDB CLI for each task, then ran a
separate merge. Here DuckDB can plan the whole query in one process
over intact local Parquet. There is no shared network link. ZeroDuck
still pays for its driver, column checks and native process launches.
The CPU budgets, data path and ZeroDuck builds differ across studies.
Comparing those studies cannot isolate the cost of any one change.

## Where Q12 spends time

ZeroDuck's driver spent a median **401.4 ms** feeding six million line
items into the scanner, **57.2 ms** feeding the orders, and **2.7 ms**
opening both catalogs and binding the statement. Another **73.5 ms**
elapsed outside the driver interval, including Python startup, argument
handling and final output. Removing that entire outer interval could
save about 14% of the median. That alone would leave a large gap.
These intervals are separate medians. They exclude some final work and
need not add up. The feed intervals include waiting for the scanner
to consume data. They cannot isolate the CPU cost of hashing.

### Why filtering before the join is promising

The [native scanner](../../../engine/sql/analytics/exec.hex) looks up
the order for every defined shipment key. It has to check every entry
in that bucket to preserve duplicates, even after finding a match.
Only then does it apply the filter to each matching pair. The Q12 date
and shipping tests use only LINEITEM values. We could evaluate them
first without inspecting any order.

The [independent count](../../analytics/qa_join_work.py) grouped the
real order numbers by the same bucket expression as the reader. Only
**262,144 of 1,048,576 buckets** were occupied. Each occupied bucket
held five or six orders. The [record](join-work.json) contains one
row per chain length with that length, bucket count, all shipments,
Q12 shipments and alternate shipments. Multiplying each shipment count
by the length and summing gives the expected full-key comparisons.

| Work on the same input | Order lookups | Full key comparisons |
| --- | ---: | ---: |
| Current order of operations | 6,001,215 | 34,551,719 |
| Model with Q12 shipment filters first | 30,988 | 178,432 |
| Model with alternate filters first | 46,842 | 269,499 |

That would avoid **99.48% of Q12 lookups**. Reading and decoding the
projected columns, checking the filters and building the lookup still
cost time. The unfiltered join would save no lookups. These are work
counts derived from the files, with no measured timing for a new plan.
Any future planner change should require predicates safe to evaluate
on unmatched rows, preserve SQL NULL and error behavior, and recheck
mixed predicates after matching.

## What fits in memory

The eight LINEITEM files contain 207,667,045 bytes in 96 groups. The
eight ORDERS files contain 56,201,549 bytes in 24 groups. Both are
physical SF1 tables. The second input is read once per query. The
lookup is private to that scan and is discarded after it finishes.

| What Q12 reads in ZeroDuck | Bytes |
| --- | ---: |
| Order number and priority from ORDERS | 6,552,396 |
| Order number, three dates and delivery method from LINEITEM | 41,616,076 |
| Catalog and posting pages across the two snapshots | 184,863 |
| Total logical local reads | 48,353,335 |

All 120 groups were needed. The index on delivery method located the
groups but skipped none. Reading just the required columns gave the
savings. These logical reads do not measure physical disk traffic.
The independent DuckDB CLI chose its own ranges in the same files.
Its bytes read were not instrumented.

The five distinct priority strings occur 300,343, 300,091, 298,723,
300,254 and 300,589 times in priority order. Each row requires 12 bytes
for its key and chain link plus five bytes and the text for its defined
priority. The independent sum is **38,099,829 bytes (36.33 MiB)**.
A separate 4 MiB table holds the chain heads. With a row allowance of
32 or 36 MiB, the CLI failed without returning a row. At 37 MiB both
answers matched. All ordinary timing runs use the 64 MiB row limit.
This calculation excludes input vectors, grouping, output, transport
and the interpreter. It does not represent process RSS.

This local path preserves duplicates and skips NULL keys. The
[small differential suite](../../analytics/qa_join_guest.py) returned
90 complete answers for comparison. In nine of those comparisons the
index saved Parquet bytes against a full read. The suite also tests
mixed integers, unaligned strings, nullable payloads and missing keys,
reversed snapshots, explicit and comma joins, pruning versus bypass
and local spills at both aggregation stages. There is no build spill
or remote two-input support. The two snapshots must be chosen together
by the caller.

## How this comparison works

DuckDB 2.0.1 generated eight DBGEN partitions per table. Both use Snappy,
Parquet V1, groups of up to 65,536 rows and no external Bloom filters.
These are the same eight LINEITEM objects used in the worker study.
The original Q1, Q6 and Q12 statements and answers are checked during
setup against `tpch_queries()` and `tpch_answers()`. The other two
statements change the Q12 date and mode filters, or count all shipments
and sum quantities by order priority. They add no TPC-H coverage.

* Both commands ran in the same Linux ARM64 container on one Mac. The
  container had one CPU pinned to virtual CPU 0, a 512 MiB total memory
  limit, no swap, a read-only source volume and a 4 MiB temporary
  memory filesystem. Both engines disabled disk spill. The guest had
  only loopback active. It checked affinity, resource limits, read-only
  status and zero external interface bytes before and after every run.
  **Zero object reads or writes** took place during these local queries.
  Setup wrote the test data once to a temporary Linux volume and
  removed that volume on exit.
* Each timer starts before process launch and stops after collecting
  the entire result. ZeroDuck includes the Python driver, ZeroLang
  programs, SQL binding, index and column reads, merge and formatting.
  For a join a single native scanner consumes both inputs. Q1 and Q6
  use one local lane and start a scanner per file. DuckDB starts one
  CLI, defines views over the intact Parquet files and runs the original
  query. Both may reuse the kernel file cache. Neither keeps a query
  process running between statements.
* The [guest](../../analytics/qa_join_once.py) compares every typed value
  and every ordered row with a separate full-file DuckDB result. Averages
  allow relative error of 1e-14 or absolute error of 1e-15. Exact values
  must match. The independent [audit](../../analytics/qa_join_report.py)
  checks the recorded answers, source digest, projected reads, program
  identities, resource caps, host preflight and order of every pair.
  This is differential testing. The [instruction checks](../../../verification/README.md#analytical-sql-on-pinned-columns)
  cover selected operations within the programs.
* The experiment shuffles the five statements each round with a fixed
  seed. It alternates which engine runs first for each statement. The
  [host guard](../../platforms/capacity_host.py) pauses **between**
  commands under pressure. It can wait up to six five-minute windows
  for a quiet interval. Critical pressure or insufficient disk stops
  the study immediately. Background work and CPU scheduling can still
  affect the results. CPU is the Linux control group's usage
  over the command interval. The shared cumulative peak memory counter
  cannot attribute a peak to one engine.

### Excluded attempts

Two early starts stopped at host preflight. The network check then
rejected the names of inactive Linux tunnel devices even with Docker
networking disabled. The check now requires only loopback to be up
and counts all non-loopback traffic, including on inactive devices.
No network interface was enabled to make the test pass.

A subsequent run stopped after 31 of 60 executions when the Mac
remained busy for five minutes. Those samples are excluded. Extending
the **wait** before a trial lets the study finish after other workloads
end. The original load, swap, free memory and disk thresholds still
apply to every timed start. A regression test checks that critical
pressure and disk failures are never retried.

## Reproduction

The archived [receipt](local.json.gz) needs only Python for verification.
A fresh run uses the [local Mac lab](../../platforms/README.md#lightweight-local-comparisons-on-a-mac),
the offline Linux ARM64 image, the checked DuckDB 2.0.1 CLI at
`.build/elastic/duckdb` and its matching TPCH extension available to
the host Python package at `.build/tpch.duckdb_extension` or in its
local extension cache. Build with the pinned toolchain from the repo root.

```sh
python3 -B -S benchmarks/analytics/qa_join_report.py
bash engine/sql/analytics/build.sh
bash benchmarks/analytics/qualify.sh --example-join
(
  set -e
  source benchmarks/platforms/env.sh
  export PYTHONPATH="$PWD/benchmarks/analytics:$PYTHONPATH"
  export OPENBLAS_NUM_THREADS=1
  study=benchmarks/analytics/qa_join_study.py
  work=$(mktemp -d .build/local-join.XXXXXXXX)
  .venv/bin/python -B "$study" prepare "$work/input"
  .venv/bin/python -B "$study" run "$work/input" "$work/trials.json.gz" --reps 5
  python3 -B -S benchmarks/analytics/qa_join_report.py "$work/trials.json.gz"
  .venv/bin/python -B benchmarks/analytics/qa_join_work.py "$work/input"
)
```

Pass `--reuse path/to/the/lineitem/fixture` to `prepare` to hard-link
earlier verified LINEITEM objects on the same filesystem. The report
expects the exact SQL, file layout, binaries and host telemetry above.
A different machine or layout needs a separate comparison. A partial
trial log never supplies numbers to the dashboard.
