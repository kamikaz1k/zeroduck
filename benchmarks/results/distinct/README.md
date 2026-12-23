# Exact distinct, shared counters and string membership

[Plan](../../../PLAN.md) · [Memory limits](../../../engine/MEMORY.md#shared-byte-grouping) · [Packed checks and differential tests](release-validation.log) · [Full comparisons](release-counts.log)

## Scope and validation

These are local filtered reads of original ClickBench Parquet files,
numbered from one in the [upstream DuckDB queries](https://github.com/ClickHouse/ClickBench/blob/main/duckdb/queries.sql).
The numbers do not represent an official score. Both engines read the
same files. The reader uses its positional interface. DuckDB 2.0.1 uses
a resident CLI. The reader starts a process per trial. Both write the
complete answer to tmpfs. File data may remain cached. Linux ARM64 Docker
uses a 3 GiB limit and a read-only mount, with networking disabled.

The [driver](../../join_trials.sh) alternates order after trial zero
and records seven measured trials. In three-way tests it rotates order.
Times are median milliseconds. Ratios use the median of paired ratios.
A ratio above one favors the candidate. In the raw files, join is the
table reader, duck is DuckDB, and baseline is the indicated control.
Every timing includes an output comparison outside the timer. For
frequency ties, verify descending counts and compare sorted rows.
Full grouped checks independently sort complete CSV streams and compare
counts and SHA-256 digests. Hex output is lossless for binary keys.

| Rows | Q5 distinct users | Q6 distinct phrases |
|---|---:|---:|
| 8 million | 1,278,255 | 725,148 |
| 100 million | 17,630,976 | 6,019,103 |

Both worker schedulers produced these exact counts. On eight shards
both also matched every Q9 region (3,314), Q11 nonempty model (85)
and Q14 nonempty search phrase (725,147). Q6 includes the empty string.
[Q13 verification](release-capacity.log) checks every nonempty count.
The [100-shard grouped check](release-top.log) compares the requested top ten only.
Q9 uses an IS NOT NULL predicate on RegionID. All regions in this input
are defined. On other data, include null keys via an independent filter.

## Interpreting the timings

The [release trials](tables.md) measured 892 vs 597 ms for Q5 and
1,099 vs 671 ms for Q6 with eight workers and 100M rows. At 8M rows
Q5 beat DuckDB with one worker and fell behind with eight. ZeroLang
scaled from 123 to 68 ms, DuckDB from 179 to 48 ms. Q6 scaled from
361 to 137 ms, DuckDB from 290 to 70 ms. These medians show that a
faster serial loop alone will leave a multicore gap.

Runs on this Mac became highly variable.
Host swap activity was visible during the large trials, and was not
attributed to individual queries. The early [wide set](full.csv)
measured 529 vs 773 ms for Q5. An [independent checkpoint](final-columnsDistinct100.csv)
measured 1,543 vs 746 ms. Those builds differ, and the [interleaved
comparison](banks-columnsDistinct100.csv) also varied from round to
round. Avoid a general speed claim. The priority is stable full-scale
profiles and a same-host memory pressure control.

The timed full grouped sweep used table-v20, before the decimal and IN changes.
It matched Q9, Q11, Q13 and Q14 across all 100 shards. The large Q9 and
Q14 gaps justify measuring probe lengths, page faults, pair allocation
and bytes read per worker before tuning the output sort. Allocation
capacity remains finite. Longer string keys can still reject at smaller
cardinalities. A synthetic 100,000-key case with 1 KiB prefixes passed,
while 900,000 keys exited 2 without partial output. No disk spill.

## What the counters show

[Instrumented builds](../../counters/) count store-exclusive attempts and
failures for shared frequency counters only. Arena reservations and hash
publication have separate atomic operations. The direct and batched
diagnostics share a code path apart from dispatch. They report once per
page to stderr and are never used for latency. A failed exclusive store
can have causes other than another writer. The counters do not measure
hardware cache misses.

| Eight workers | Direct retries | Batched retries | Successful direct updates | Successful batched updates |
|---|---:|---:|---:|---:|
| Shared hot key | 2,606,156 | 4,665 | 8,000,000 | 633,715 |
| Shared spread | 9,473 | 2,898 | 8,000,000 | 1,623,101 |
| Model | 54,967 | 35 | 274,073 | 616 |
| Phrase | 36,046 | 35,314 | 1,162,307 | 941,189 |

[All counters](retries.csv) · [Skew control](compare-columnsSkew.csv) · [Phrase control](compare-columnsPhrases.csv)

The synthetic tests use eight one-million-row PLAIN uncompressed
shards, eight-byte keys and identical page settings. Shared keys use a
common namespace. Disjoint keys are offset by file. A small frequency
bias makes the winner unique. Global cardinality differs, so use the
direct retry counts alongside the timing control. The paired shared-hot
speedup was 3.37× over v19. Q13 had almost unchanged retries and only a
1.05× paired improvement by row group in this trial. Avoid adding more
counter machinery solely for Q13.

## Memory and set sizing

The wide flat table spreads initial writes over many pages. A [compact
control](compare-columnsDistinct.csv) helped on eight shards but could not
hold the full input. The first two-stage layout tried 16 contiguous slots in
a smaller initial range and then continued through a larger range.
Both versions keep full equality checks. The [comparison](banks-columnsDistinct.csv)
against a flat table showed strong improvement on eight million rows.
The 100-million-row comparison gave paired control/candidate ratios of
0.96 for Q5 and 0.88 for Q6. This is a real trade-off to revisit.

| Eight workers, 8M rows | Flat set KiB | 16 probes KiB | 4 probes KiB | DuckDB KiB |
|---|---:|---:|---:|---:|
| Q5 | 271,907 | 90,214 | 79,456 | 182,636 |
| Q6 | 232,196 | 134,916 | 138,544 | 321,190 |

[Flat set](memory-columnsDistinct.csv) · [16 probes](shipped-memory.csv) · [4 probes](four-memory.csv) · [DuckDB](shipped-duck-memory.csv)

Sampled peak proportional set size sums the process tree. Short queries
had as few as four samples. These readings can miss peaks and are not
limits. Fresh processes were used for the separate memory trials.

### Shortening the first search

Five instructions govern how many occupied slots each worker examines
before switching to the larger table. The [four-probe experiment](../../../experiments/distinct-four.hex)
changed those instructions alone relative to [v22](../../../engine/table-v22.hex).
On [100M rows](four-columnsDistinct100.csv), the paired improvement over
16 probes was 1.24× for Q5 and 1.53× for Q6. On [8M rows](four-columnsDistinct.csv),
Q5 regressed with paired ratios of 0.92× parallel and 0.88× serial.
Q6 was nearly flat, as were most [grouped results](four-columnsDistinctGroups.csv).
We kept four probes for the larger inputs. This is a workload trade-off.
In particular the single-worker 8M Q5 sampled footprint rose from
43,084 to 62,376 KiB as keys reached the large table sooner.

## String membership

[Real IN](short-columnsMembership.csv) · [Synthetic IN and contains](short-columnsStress.csv) · [Initial implementation](in-candidate.csv)

On 8M rows, the 64 most frequent eligible ASCII terms were chosen once
outside timing. In the three-way run v21 took 363 ms, v22 took 74 ms
and DuckDB 124 ms. The [release comparison](release-columnsMembership.csv)
measured 46 vs 67 ms with a paired speedup of 1.43× over DuckDB.
The synthetic control has 524,288 nullable rows,
fixed-width strings, and matching plain and dictionary encodings.
The PLAIN first-member workload fell from 342 to 8.51 ms, with DuckDB
at 18.45 ms. The first rejection table had frequent false positives
on keys differing near the end. Mixing the full word before truncation
greatly reduced fallback work. A possible match always goes to the exact
byte loop. One and two member lists skip the allocation. The two-model
case had a slight regression compared with the prior linear path.
Dictionary pages benefit less because comparisons already run once
per dictionary entry. Repeated-prefix contains remains a separate
performance problem, especially on PLAIN data.

## Fixed-point check and reproduction

The [decimal probe](../../decimal_probe.py) generates step 0 of 100 at
TPC-H SF1, with original DECIMAL(15,2) types, an integer quantity
variant and a cents control. Quantity at least 25 selected 31,308 rows
with sum 1,758,341,929.33. This is a small generated lineitem projection.
It is not an entire TPC-H query. Tests cover scale 0 through 18 at sampled
precisions, NULLs, negative values, malformed scale, wide sums and
signed cutoff overflow.

The [date tests](release-columnsDates.csv) filter the original DATE
column on the generated TPC-H slice for 1995 and the TIMESTAMP_MICROS
column on January 2024 NYC yellow taxi data for January 15–21. The
half-open intervals selected 8,773 and 680,034 rows respectively.
The extended price sum was 337,906,229.95 and the passenger sum was
852,607. Both serial and shared row-group runs compare the full aggregate
row with DuckDB. Eight is the requested worker limit. A small file can
have fewer row groups than workers.

From the project root, use the pinned DuckDB CLI, matching local TPC-H
extension and shards described in the [project README](../../../README.md).
The first three scripts create new results directories inside .build.
The last prints tables from the archived trials.

```sh
bash benchmarks/clickbench.sh full
bash benchmarks/counters.sh full
bash benchmarks/decimal.sh dates
bash benchmarks/distinct_report.sh
```
