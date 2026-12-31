# S18 · Joining pinned inputs on the same four workers

**A million-key join returned counts for 13 keys in 298 ms in ZeroDuck
and 563 ms in DuckDB.** Both engines used the same index and resources
on one host. In a separate test, two filters on CELLxGENE returned no
matches after reading 453 MB. How much data the index can exclude
matters more than the number of rows returned.

[Supported SQL](../../../engine/sql/exchange/README.md#distributed-sql-on-pinned-tables) ·
[Queries](../../platforms/relation_matrix.py) · [Measurements](../../platforms/relation_trials.py) ·
[Audit](../../platforms/relation_evidence.py) · [Earlier grouped counts](reducers.md) ·
[Iceberg publisher](iceberg.md)

## What the workers do

A reader sends each signed integer key and its count to the worker
responsible for that key. The same worker receives that key from all
files and both inputs. It merges counts using ordered runs when memory
is tight. Each worker returns one subtotal, a sorted list of keys, or
counts per key. A coordinator checks that every expected contribution
arrived and merges the answers in order.

* **Exact distinct counts.** If a key occurs in every file it still
  contributes one, and NULL contributes zero. For a unique ordered list,
  a NULL group contributes one entry at the end. A plain ordered
  projection retains repeated rows. The global limit applies after
  comparing all relevant local lists.
* **Inner joins.** The count for a non-NULL key is its left count
  multiplied by its right count. On the skewed table, one key accounts
  for 16,384 × 8,192 = 134,217,728 of 134,352,896 pairs. The workers
  never construct those joined rows. This works for counts and counts
  per key. It cannot return arbitrary columns from matching rows.
* **Two pins.** Each input keeps its selected snapshot. A self-join
  with identical filters can reuse one input. The million-key example
  read 5.44 MB of Parquet once and squared the counts. Separate tables
  always use separate bindings. They can share a storage endpoint.
  A pair of user-supplied pins gives no atomic transaction across tables.
* **Failure.** The coordinator verifies the identities of the input,
  task, attempt, session and owner before accepting a response. It
  withholds output until the last stream and child exit have passed.
  Losing a reply permits a retry. Losing the only copy of a partition
  can require rerunning the query.

## Indexed reads on one machine

Each cell is **median / p95 in milliseconds**. Each of the 44 settings
ran 20 times in the same four-worker pool, after a warm-up. The p95
is the 19th sorted observation. Two or four of the readers also reduce
after reading finishes. Randomized query and reducer order, with
alternating engine order, reduce the risk that host load favors one path.

| Query | ZeroDuck 2 | ZeroDuck 4 | DuckDB 2 | DuckDB 4 |
|---|---:|---:|---:|---:|
| Count 1,048,577 distinct keys | 236 / 281 | 224 / 269 | 418 / 511 | 384 / 613 |
| Sort first 20 rows including duplicates | 237 / 388 | 196 / 376 | 442 / 576 | 384 / 615 |
| List every distinct key | 357 / 461 | 281 / 358 | 614 / 797 | 511 / 922 |
| Join identical filters, count all pairs | 227 / 273 | 197 / 362 | 431 / 548 | 427 / 537 |
| Two filters, six matching keys | 194 / 253 | 189 / 329 | 426 / 612 | 464 / 598 |
| Join 16 and 12 file occurrences, count by key | 310 / 390 | 298 / 344 | 573 / 690 | 563 / 748 |
| Skewed join, count all pairs | 309 / 398 | 297 / 533 | 607 / 794 | 592 / 798 |
| Same join, return 131,073 group counts | 324 / 441 | 334 / 501 | 634 / 1,044 | 662 / 849 |
| CELLxGENE distinct count before rewrite | 283 / 418 | 294 / 463 | 427 / 688 | 450 / 625 |
| Same count after rewrite | 313 / 369 | 318 / 404 | 419 / 491 | 453 / 518 |
| Two Iceberg tables, count all pairs | 446 / 647 | 463 / 710 | 710 / 976 | 697 / 844 |

Four reducers helped with the million-key list. Two had lower medians
for several selective queries. The small differences on the mirror are
well within the observed variability. No automatic reducer policy is
inferred from these samples. The single merger stays the default for
ordinary grouped queries.

## Traffic with four reducers

These are application payloads in decimal MB, rounded. Storage includes
the index and selected Parquet ranges. The internal total adds the
coordinator's serialized requests and replies and transfers between
workers. Medians for each column are independent. There were **zero
object writes**. The final CSV column gives its uncompressed size if sent
to a client. It is excluded from the internal total along with HTTP/TLS
framing, retransmissions and storage headers.

| Query | GETs | Storage | ZeroDuck peers | ZeroDuck total | DuckDB total | CSV |
|---|---:|---:|---:|---:|---:|---:|
| Count distinct | 19 | 5.443 | 1.424 | 6.979 | 7.642 | 8 B |
| Sort first 20 | 19 | 5.443 | 1.424 | 6.979 | 7.642 | 56 B |
| List distinct | 19 | 5.443 | 1.424 | 9.766 | 10.429 | 7.278 MB |
| Join identical filters | 19 | 5.443 | 1.424 | 6.979 | 7.642 | 8 B |
| Two filters, six keys | 57 | 0.178 | 0.008 | 0.391 | 0.389 | 36 B |
| 16 and 12 file occurrences | 48 | 5.531 | 1.428 | 7.172 | 7.834 | 59 B |
| Skewed join count | 74 | 2.254 | 0.745 | 3.337 | 3.638 | 10 B |
| Skewed join list | 74 | 2.254 | 0.745 | 3.696 | 3.997 | 1.124 MB |
| CELLxGENE before | 50 | 57.230 | 0.005 | 57.949 | 57.947 | 3 B |
| CELLxGENE after | 46 | 101.237 | 0.004 | 101.851 | 101.850 | 3 B |
| Two Iceberg tables | 83 | 102.374 | 0.380 | 103.531 | 103.666 | 3 B |

Asking for all distinct values raised ZeroDuck internal traffic from
6.98 MB to 9.77 MB. Sending that CSV to a client would bring total
payload to 17.04 MB, **3.13×** the storage read. A selective join
can have a different problem. Features 2085 and 16383 touched 180
row groups and required 179 GETs, 447,420 index bytes and 453,169,539
Parquet bytes for **zero** common cell IDs. The index stores feature
locations. It cannot infer cell-ID intersections. A second index would
need to justify its extra storage and ongoing maintenance.

## A shared storage link

The [limited-link run](relations-shared.json.gz) repeated all five
mirror queries with a 25 ms delay per GET and **one 32 MiB/s limit**
across index and Parquet responses for all five processes. Peer and
coordinator transfers stayed local. This is an artificial network
condition on one host. The audit requires the same selected snapshots,
plans, byte ranges and complete answers as the local run. All 100 timed
reads and 28 additional checks matched. These are separate medians in
milliseconds, five trials per setting. That sample is too small to
estimate p95.

| Query | ZeroDuck 2 | ZeroDuck 4 | DuckDB 2 | DuckDB 4 |
|---|---:|---:|---:|---:|
| Skewed join count | 1,112 | 1,070 | 1,422 | 1,411 |
| Skewed join list | 1,103 | 1,108 | 1,494 | 1,497 |
| CELLxGENE before compaction | 2,590 | 2,587 | 2,691 | 2,675 |
| CELLxGENE after compaction | 3,694 | 3,717 | 3,859 | 3,776 |
| Two Iceberg tables | 4,337 | 4,264 | 4,413 | 4,525 |

The 101.237 MB storage read alone needs 3.02 s at the modeled rate.
With four reducers the median difference between engines fell from
135 ms on the local mirror to 59 ms on the shared link. Switching
layouts changed ZeroDuck's median by **1.13 seconds** for the same 40
keys. The empty join control took 16.14–16.36 seconds across the four
settings, one observation each. Its storage transfer floor was 13.52 s.
These are local measurements. No remote object store received requests
or incurred charges for this run.

## Test inputs and limits

The local AWS emulator served a synthetic 16-file table with 1,048,608
rows and two small versions with 10,125 and 10,325 rows. Each small
version contains 12 file occurrences from 11 physical files, including a
deliberate alias. The HTTPS mirror served a 32-file, 816,384-row skewed
Iceberg table and [two physical layouts](iceberg.md) of the same
1,347,714,137 CELLxGENE rows. An extra test joined the two versions on
the same filter and found 40 pairs. The test joining synthetic IDs
to real integer values found 18 pairs. It has no biological interpretation.

* The same four Linux ARM64 workers and one coordinator each had **one
  CPU, 256 MiB RAM and zero swap**, five CPUs and 1,280 MiB total. Each
  container had a 340 MiB tmpfs ceiling, with its resident pages charged
  to RAM. Each SQL stage had 48 MiB of spill allowance. The largest
  measured container peaks were 123.4 MiB on the emulator and 81.7 MiB
  on the mirror across both engines. The local object service and
  independent answer generator are outside those five slots.
* With four reducers, the million-key distinct count used at most 4.20 MB
  of ordered input per reducer and 8.39 MB of ZeroDuck reducer scratch.
  DuckDB's CLI does not report actual spill volume. Forced spill tests
  used eight keys in memory. Ordinary trials used 8,192 in ZeroDuck.
* This earlier build accepted one job at a time, up to 1,024 tasks in
  total. The [follow-up](rounds.md) replaces the job ceiling with bounded stages. It enforces input, result and scratch caps even when the number
  of files or keys is larger. Both inputs divide one budget. Reaching a
  limit can reject a query. See [byte limits](../../../engine/sql/exchange/README.md#protocol).
* The timer starts before SQL binding and includes index selection,
  both input plans where needed, range signing, fetches, worker
  execution, reduction, exchanges, cleanup and result verification.
  It excludes startup of the five containers, the reference query and
  transfer to an external client.
* Both controls use ZeroDuck's planner, task assignments, index, key
  router and final merge. ZeroDuck executes the integer operators in
  ZeroLang. The DuckDB 2.0.1 CLI executes reader and reducer SQL using
  typed CSV partitions. Python controls transport, scheduling and
  instrumentation. This compares the two complete pipelines in this
  pool. It makes no claim about built-in distributed DuckDB execution,
  standalone DuckDB or hosted performance.

## Checks and reproduction

The [audit](../../platforms/relation_evidence.py) validates 880 timings
and 128 controls against independent, ordered answer digests from
DuckDB on the original files. It checks the selected snapshot and
projected bytes, task coverage, attempt identity, signed read counts,
spill and container limits. Controls include NULLs, empty inputs, signed
extremes, repeated keys, ties, wrong or lost attempts, skew, requested
limits and forced spill. Separate [protocol tests](../../platforms/test_exchange.py)
alter the saved measurements to ensure mismatched resources, incomplete
accounting and reused sessions fail. Native and packaged CLI tests
exercise unsupported SQL and failed delivery.

The [two-input TLA+ model](../../../verification/scatter/README.md#two-input-exchange)
exhausted 10,576 states and exposed all nine deliberately broken rules.
Omitting an empty partition could preserve the numerical answer while
violating coverage. The model checks that every reducer accounts for
each assigned task. It makes no whole-system proof claim.

The earlier single-table build has **720 separate timings** and 96
controls. Its four-reducer median for the million-key count was
184 ms in ZeroDuck and 353 ms in DuckDB, compared with 224 ms and
384 ms above. The run-to-run changes affect both engines. Neither a
performance improvement nor a regression from adding the second input
can be isolated from these runs. The dashboard displays the earlier
medians separately.

[Emulator results](relations-emulator.json.gz) ·
[Mirror results](relations-mirror.json.gz) ·
[Earlier emulator](relations-first-emulator.json.gz) ·
[Earlier mirror](relations-first-mirror.json.gz)

From the repository root, use `python3 workspace/check.py relation-report peer-protocol`
to audit the existing evidence offline. For new measurements, start
[the local lab](../../platforms/README.md#start-a-local-lab) and prepare
the local `real3` Iceberg fixture in the [writer study](iceberg.md#reproduction-and-boundaries).
The skew fixture command requires an unused path. Keep the original
data files private. The emulator comparison can run independently.

```sh
source benchmarks/remote_stream/env.sh
.venv/bin/python -B benchmarks/remote_stream/writer_join.py .build/iceflow/join1
source benchmarks/platforms/env.sh
export PYTHONPATH="$PYTHONPATH:$PWD/.build/census/iceberg-site:$PWD/.build/census/python"
bash engine/sql/exchange/build.sh
.venv/bin/python -B benchmarks/platforms/peer_smoke.py
.venv/bin/python -B benchmarks/platforms/relation_trials.py --target emulator --out .build/iceflow/emulator.json.gz
.venv/bin/python -B benchmarks/platforms/relation_trials.py --target mirror --out .build/iceflow/mirror.json.gz
.venv/bin/python -B benchmarks/platforms/relation_trials.py --target mirror --shared-link --out .build/iceflow/shared.json.gz
```
