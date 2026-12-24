# SQL inner joins on Parquet

[Run a query](../../../README.md#join-two-parquet-tables) · [SQL limits](../../../engine/sql/README.md#inner-joins) · [Statements](../../sql/joins/cases.tsv) · [Repeat the study](../../sql/README.md#repeat-the-sql-joins) · [Dashboard](../../../PROGRESS.html#joinStudy)

## What changed

This is the archived **bounded baseline**. Use
`ZERODUCK_SQL_READER=baseline ./zeroduck` to run it. The
[buffered build and its regression results](../sql-promotion/README.md)
follow the [scheduling and decoder trials](../sql-join-profile/README.md).
The [shared reader](../sql-compact/README.md) came later.
References to the current reader below refer to the bounded build.

The first hash implementation took longer than DuckDB on the combined
workload. Two changes made the largest difference. When the dimension
has consecutive keys with equal multiplicity, a scalar aggregate can
replace per-key lookups with one bounds check. For a unique dimension,
a grouped aggregate can translate a matching key straight to an output
group. Neither requires materializing joined rows.

In the [two-engine repeat](repeat/joins-forward.csv) and
[reverse run](repeat/joins-reverse.csv), the **82,576-byte** build took
**1.123 s** versus **1.768 s** for DuckDB 2.0.1 by summed query medians.
That is **1.58×** summed and **2.06×** geometrically. It won **419/432**
individual pairs and all 18 paired medians. Eight reached 2×. The
six filtered joins measured 1.46× summed, the four TPC-H supplier joins
1.50×, and the eight controlled probes 3.07×. The short probes accounted
for only 68 ms of ZeroDuck's total but eight votes in the geometric mean.
They account for seven of the eight 2× results. The 2× goal by total
time remains open.

Excluding all eight controlled probes leaves **1.48× summed** and
**1.46× geometric** on the other ten statements. For the original
18, reaching 2× at the measured DuckDB times would require cutting
ZeroDuck's total from 1,123 to 884 ms, about 21%. Even eliminating
the entire 68 ms spent on the small probes would leave a 171 ms gap.
Work on the longer lineitem and supplier scans matters more.

The forward and reverse runs measured 1.56× and 1.58× summed. Splitting
pairs by engine order gave 1.62× with ZeroDuck first and 1.55× with
DuckDB first. Median one-minute host load was 83.9 and 90.7 on this
ten-CPU Mac during the two runs. Other programs were active, so treat
small differences as uncertain. All samples remain in the data. The
[three-engine run](bounded/) with lower load measured 1.69× summed.
Both results are specific to the tested statements, files and hardware.

Times below are separate medians. The paired column is the median of
24 DuckDB time / ZeroDuck time ratios, which can differ from division
of the two time columns. Larger ratios favor ZeroDuck.

| Join | ZeroDuck ms | DuckDB ms | Paired | ZeroDuck wins |
|---|---:|---:|---:|---:|
| Taxi · unique keys | 27.10 | 40.61 | 1.494× | 24/24 |
| Taxi · duplicate keys | 44.14 | 57.53 | 1.279× | 23/24 |
| Taxi · duplicate keys by group | 45.82 | 73.91 | 1.608× | 23/24 |
| Lineitem · filtered | 128.90 | 192.77 | 1.383× | 24/24 |
| Lineitem · by group | 194.80 | 213.91 | 1.076× | 17/24 |
| ClickBench · 100 shards | 100.44 | 211.95 | 2.219× | 24/24 |
| TPC-H · 10k suppliers | 15.64 | 19.12 | 1.203× | 23/24 |
| TPC-H · 10k by nation | 16.18 | 26.13 | 1.618× | 24/24 |
| TPC-H · 100k suppliers | 234.02 | 329.09 | 1.395× | 23/24 |
| TPC-H · 100k by nation | 248.13 | 395.72 | 1.549× | 22/24 |
| 256 keys · random | 4.77 | 19.08 | 3.543× | 24/24 |
| 256 keys · random by group | 5.14 | 23.54 | 4.389× | 24/24 |
| 131,072 keys · random | 7.38 | 25.81 | 3.552× | 24/24 |
| 131,072 keys · random by group | 9.42 | 31.90 | 3.494× | 24/24 |
| 131,072 keys · sorted | 8.30 | 23.45 | 2.899× | 24/24 |
| 131,072 keys · sorted by group | 10.96 | 34.00 | 3.160× | 24/24 |
| 131,072 keys · half miss | 7.89 | 24.04 | 3.065× | 24/24 |
| 131,072 keys · half miss by group | 13.70 | 25.91 | 1.971× | 24/24 |

## Where time went

The same 18 SQL statements and the same files ran at every step. In
the three-engine comparisons every permutation ran equally often.
The last column compares the new and previous ZeroDuck builds in the
**same** trial on queries affected by that edit. It avoids inferring
an improvement from separate runs with different host load.

| Build | Bytes | Pairs | Summed vs DuckDB | Geometric vs DuckDB | Previous ÷ new on affected queries |
|---|---:|---:|---:|---:|---:|
| [Hash](timings/) | 81,168 | 432 | 0.95× | 1.05× | — |
| [Scalar interval](range/) | 81,648 | 432 | 1.28× | 1.55× | 1.62× on 9 |
| [Page reduction and filter propagation](reduce/) | 81,872 | 216 | 1.27× | 1.66× | 1.19× on 10 |
| [Group lookup](grouped/) | 82,464 | 432 | 1.56× | 2.15× | 1.56× on 7 |
| [Group lookup, two engines](final/) | 82,464 | 432 | 1.59× | 2.02× | — |
| [Bounded lookup](bounded/) | 82,576 | 432 | 1.69× | 2.13× | 1.00× on 7 |
| [Bounded lookup, two engines](repeat/) | 82,576 | 432 | 1.58× | 2.06× | — |

The 18 statements include no interior gaps in eligible lookup tables.
The last change adds a missing-key check to seven grouped probes. The
two readers took 1.118 and 1.117 s respectively across all 18 in their
shared trial. The [separate gap experiment](#keeping-holes-in-the-lookup-table)
shows where the change helps. The two-engine repeats use identical
reader bytes to their respective three-engine comparisons.

**Scalar intervals.** Suppose every selected dimension key from 100 to
199 occurs three times. A fact with key 125 contributes three matches.
Its amount is summed once per worker scan, then the sum and both counts
are multiplied by three. Its minimum and maximum are unchanged by
repetition. NULL keys never enter the build. Equal positive weights
and the endpoint check must hold after filtering. The nine other
queries measured 0.99× the predecessor by summed medians.

**Filtering and register accumulation.** The
[placement experiment](placements/placements.tsv) moved the same key
restriction between the fact, dimension and both sides. The duplicate
taxi scalar join fell from 69.0 ms for a dimension filter to 42.0 ms
with both. The three complete scalar intervals all got slower with the
extra comparison. The hash path now copies a simple comparison only
when the fact key has no filter. In the [repeat](reduce-placements/),
the dimension-only spelling fell from 77.7 to 50.7 ms against the
previous reader in the same trial. Eligible scalar scans also keep the
five live measure fields in registers for a whole page. The 1.19×
figure combines those changes.

**Grouping by a dimension attribute.** At SF10, 100,000 suppliers map
to just 25 nations. With a unique build key, each matching line item
contributes to exactly one nation. Assigning group numbers once lets
each worker update 25 slots instead of a slot per supplier. It changes
the working set and the final reduction. In the three-engine run the
median went from 490 to 257 ms on the 59,986,052-row grouped query.
The seven eligible queries improved in all six engine orders, from
1.36× to 1.72× by summed medians. The other eleven were at 0.99×.
There was no consistent win on the small filtered lineitem dimension.
Duplicate build keys can represent multiple attributes and still use
the general reduction.

## Why the rewrites preserve matches

For each non-NULL key `k`, let `w(k)` count selected dimension rows.
The aggregate of matching facts at that key contains the row count,
defined-measure count, sum, minimum and maximum. Replicating each fact
`w(k)` times multiplies the first three values by `w(k)`. The extrema
do not depend on the number of copies when the weight is positive.
If the defined count is zero, the SQL projection emits NULL for sum
and extrema. Thus a common weight can be applied after combining keys.
With different weights, ZeroDuck retains per-key state.

Grouping by an independent dimension attribute needs a stronger
condition. One dimension row per selected key gives a function from key
to group, including a possible NULL group. Keys can then be combined
within a group in any order. This fails if a key has two rows for
different groups. Even two identical rows change multiplicity. ZeroDuck
checks the selected record count against the distinct non-NULL key
count and uses the general path for either kind of duplicate.

The supported counts are bounded by an unsigned 64-bit joined row
count. A sum of that many signed 64-bit measures fits in signed 128
bits. The implementation checks join count overflow and keeps both
words of the sum. Verification covers selected operations, including
carry propagation. See the [memory map](../../../engine/MEMORY.md#sql-join-extension)
and [precise proof boundaries](../../../verification/README.md#sql-inner-joins).

Two bugs made it important to check *all* output fields. A full group
table used to omit its final NULL group, and the first interval reader
lost earlier extrema when a worker claimed a new file. Both
[reproductions and fixes](../../../FIXED.md) have tests. The checks
compare every field and the number of rows, including the last row.

## Sensitivity to gaps and result size

The [extra comparison](holdout/holdout.tsv) keeps the files identical
and removes one interior key with `d.dk <> 6173` or the corresponding
supplier condition. It also groups by the key itself, returning up to
131,072 sorted CSV rows. Each category has 72 pairs, with the original
hash reader present as a third engine. All answers were also checked
against [direct fact aggregates](../../sql/joins/holdout.py).

On the 82,464-byte build the six complete cases measured **1.79×**
summed. The six with one hole measured **0.76×**. For the supplier
scalar query, the medians went from 232 to 439 ms on ZeroDuck and
from 322 to 179 ms on DuckDB. Both engines changed behavior. These
timings alone do not identify DuckDB's physical plan. The high-output
queries also show the cost of sorting and emitting many groups.

### Keeping holes in the lookup table

Suppose a filter leaves keys 10, 11 and 13. A bounds check alone would
accept 12. The [next build](../../../engine/sql/join/bounded.hex) can
use a four-entry table with marks `[1, 1, 0, 1]` for scalar aggregates.
For grouped aggregates, it stores a nonzero reference to the worker's
group slot wherever a key is present. Zero means there was no match.
The NULL group gets its own nonzero reference. Workers check the range
before loading a reference, then skip any zero. A full scalar interval
still takes the arithmetic path without a table lookup.

This works with any set of holes when the inclusive span fits the
131,072-entry table. The bound already existed for complete ranges.
For scalar aggregation every live key must have the same multiplicity.
For a grouped query, each key must appear exactly once. Any failed
condition sends the query to the general hash path. The change added
112 bytes of code and reused the existing dimension workspace.

The [same-run comparison](bounded-holdout/) used all six permutations
of the two ZeroDuck builds and DuckDB. The six queries with a gap went
from 1.700 s to 1.156 s by summed medians, **1.47×**. All six improved
by paired median and 67 of 72 individual pairs improved. The summed
speedup over the previous build ranged from 1.30× to 1.71× by engine
order. The six complete cases were close, at 1.02× summed.

| One key removed | Previous ms | With holes ms | DuckDB ms | DuckDB ÷ with holes, paired |
|---|---:|---:|---:|---:|
| Random · scalar | 32.30 | 8.97 | 15.51 | 1.723× |
| Random · group by attribute | 31.45 | 8.71 | 23.49 | 2.689× |
| Random · group by key | 130.27 | 125.60 | 131.73 | 1.065× |
| Supplier · scalar | 440.68 | 264.77 | 185.52 | 0.695× |
| Supplier · group by nation | 498.52 | 254.19 | 317.24 | 1.124× |
| Supplier · group by key | 566.75 | 493.78 | 694.34 | 1.537× |

Against DuckDB this gives **1.18×** summed for the gaps and **1.76×**
for complete ranges. ZeroDuck's combined times are now within 3% of
each other. DuckDB took 1.368 s with the exclusion and 1.988 s without
it. DuckDB still led on the scalar supplier query. These 12 cases
remain separate from the 18 main statements.

## First full comparison

The 81,168-byte Linux ARM64 reader ran 18 aggregate joins on the same
eight-vCPU Apple Linux guest as the [single-table SQL study](../sql/README.md).
ZeroDuck took **2.170 s** and DuckDB 2.0.1 **2.058 s** by summed medians,
**0.95×**. The geometric mean of the paired speedups was **1.05×**.
Seven statements favored ZeroDuck by median pair and two cleared 2×.
Those two use just 256 lookup keys. For the four joins of genuine TPC-H
supplier and lineitem data the summed speedup was **0.86×**.

Each row shows two independent median times in milliseconds and the median
of 24 individual DuckDB time / ZeroDuck time ratios. The ratio can differ
from dividing the two medians. Larger ratios favor ZeroDuck. The 18 joins
are a new suite and contribute zero observations to the original 18 SQL
measurements.

| Join | ZeroDuck ms | DuckDB ms | Paired | ZeroDuck wins |
|---|---:|---:|---:|---:|
| Taxi · unique keys | 73.62 | 52.61 | 0.684× | 3/24 |
| Taxi · duplicate keys | 92.75 | 87.70 | 0.854× | 5/24 |
| Taxi · duplicate keys by group | 42.75 | 65.93 | 1.574× | 24/24 |
| Lineitem · filtered | 240.96 | 194.62 | 0.866× | 6/24 |
| Lineitem · by group | 211.25 | 235.31 | 1.058× | 14/24 |
| ClickBench · 100 shards | 181.39 | 280.59 | 1.503× | 22/24 |
| TPC-H · 10k suppliers | 24.57 | 21.08 | 0.916× | 4/24 |
| TPC-H · 10k by nation | 30.31 | 30.03 | 1.169× | 16/24 |
| TPC-H · 100k suppliers | 493.57 | 390.76 | 0.755× | 4/24 |
| TPC-H · 100k by nation | 490.19 | 450.25 | 0.906× | 7/24 |
| 256 keys · random | 5.86 | 20.87 | 3.438× | 24/24 |
| 256 keys · random by group | 6.61 | 23.25 | 3.446× | 24/24 |
| 131,072 keys · random | 43.12 | 31.46 | 0.768× | 2/24 |
| 131,072 keys · random by group | 45.28 | 42.95 | 0.996× | 12/24 |
| 131,072 keys · sorted | 43.81 | 27.09 | 0.631× | 0/24 |
| 131,072 keys · sorted by group | 34.72 | 36.73 | 1.066× | 16/24 |
| 131,072 keys · half miss | 46.97 | 32.29 | 0.646× | 3/24 |
| 131,072 keys · half miss by group | 62.66 | 34.60 | 0.641× | 1/24 |

## Effect on single-table reads

The [original SQL comparison](../sql/README.md) used the 57,008-byte
reader. Its recorded 2.06× summed and 2.70× geometric results belong
to that executable. We repeated the single-table workloads separately
on the join reader, using the same statements and answer checks.

The [two-engine run](bounded-controls/archive-pairs-forward.csv) and
[reverse run](bounded-controls/archive-pairs-reverse.csv) of the original
18 measured **3.335 s vs. 7.601 s** by summed medians for ZeroDuck and
DuckDB. All 18 medians favored ZeroDuck, 12 reached 2×, and ZeroDuck
won 271 of 288 pairs. Both engines were slower than in the original
campaign. DuckDB slowed more. The higher ratio by itself tells us
little about the cost of adding joins.

The [other 14 single-table queries](bounded-controls/other-pairs-forward.csv)
measured **839 ms vs. 1,345 ms**, a 1.60× summed speedup. ZeroDuck
won all 14 paired medians and 191 of 224 pairs, with six medians at
or above 2×. Results depend on the workload.

In a separate [complete-list comparison](bounded-controls/archive-lists-forward.csv),
one engine finished the 18 statements before the other started.
ZeroDuck won all 12 passes, seven at or above 2×. The ratios ranged
from 1.30× to 3.79×. The Mac paged in about 3.6 GiB across both
directions, measured across all processes. This makes point estimates
particularly sensitive to other activity.

To measure that cost directly, we [ran both readers](bounded-controls/archive-join-control-forward.csv)
alongside DuckDB in all six orders, then [reversed the query list](bounded-controls/archive-join-control-reverse.csv).
In 216 comparisons with the frozen reader the new one won 106. The
original took 1.038× as long by summed medians and 0.994× geometrically.
The summed ratios ranged from 0.857× to 1.165× by engine order. There
was no consistent improvement or slowdown.

These runs are all **single-table** controls. The summed and geometric
columns use individual pairs. The list columns show the median of 12
complete-pass ratios. The diagnostic pilot predates the NULL-group fix
and never contributes to a join score. The [audit](summary.json) retains
the earlier runs to show how sensitive the measurements were to load.

| Build | 18 summed | 18 geometric | 18 list | 14 summed | 14 geometric | 14 list |
|---|---:|---:|---:|---:|---:|---:|
| [Earlier pilot](diagnostic/) | 2.26× | 2.74× | 2.36× | 1.54× | 1.87× | 1.83× |
| [Hash](controls/) | 2.05× | 2.67× | 2.02× | 1.61× | 1.88× | 2.53× |
| [Group lookup](final-controls/) | 2.07× | 2.71× | 1.99× | 1.63× | 1.92× | 1.68× |
| [Bounded lookup](bounded-controls/) | 2.28× | 2.66× | 2.19× | 1.60× | 1.92× | 1.62× |

## Correctness checks

The [Apple Linux run](joins.json) and [Docker run](second-seed.json)
each exercised 400 joins against DuckDB 2.0.1, one ordinary statement
with a dimension bound and 87 expected rejections. The runs used
different random seeds and shared the fixed boundary cases. The
[generator](../../../tests/sql/check_joins.py) varies signed widths,
row groups, compression, dictionary encoding, missing values, repeated
files and keys. It includes colliding keys, intervals at both signed
extremes and sparse spans of 131,071, 131,072 and 131,073 values.

For two more statements at each seed, 70,000 repeated keys on each
side produce 4,900,000,000 logical matches. The expected sum is
`-2^63 × 4,900,000,000`. A closed-form answer checks both count width
and the signed 128-bit result without asking DuckDB to materialize or
visit billions of pairs. The [positional checks](positional.log)
cover 210 scalar and 189 grouped cases on the shared implementation.

Thirty statements ran through both [the command line and the prompt](join-cli.log).
Both entry points returned the complete expected CSV for all 18 main
statements and the 12 variations. The [standalone demo](repl.log)
also joined two cached fact shards to a third pinned GitHub blob.

The [single-table checks](single.json) cover 236 answers and 52
rejections. Additional tests trace the [planner](../../../tests/sql/check_join_plans.py),
[scalar probes](../../../tests/sql/check_join_range.py),
[group lookup](../../../tests/sql/check_join_attributes.py) and
[worker handoff](../../../tests/sql/check_join_worker.py) in an ARM64
emulator. For the [82,576-byte reader](proofs.json), Z3 and Bitwuzla
agreed on 59 conditions across 24 local proofs. Three deliberately
wrong claims produced counterexamples. The [previous reader](grouped-proofs.json)
had 21 local proofs. The three additions cover signed span calculation,
rewinding the occupied list and indexing the bounded table. Whole-reader
verification remains blocked. Use trusted Parquet files.

## What the comparison measures

Every timed engine receives the same SQL string and the same two local
Parquet relations. The statements ask for row count, sum, non-NULL count,
minimum and maximum. Grouped statements add an independently stored
dimension attribute and ascending order. They produce complete CSV rows
with no header and literal `NULL` for missing values.

- The [guest harness](../../sql/joins/guest.sh) runs on Linux ARM64 with
  eight virtual CPUs and 5 GiB memory. Each ZeroDuck invocation starts a
  process. The DuckDB CLI stays resident for all rounds of one query.
  Before the clock starts the CLI sets eight threads and binds `t` and
  `d` to views over the same paths supplied to ZeroDuck. No tables are
  imported into DuckDB. No prepared statements or cached join results.
- Time starts before process invocation or sending SQL. It includes
  parsing, column binding, planning, the build and probe, aggregation,
  ordering, CSV formatting and waiting for completion. It excludes file
  staging, launching the guest and CLI, creating DuckDB views, and
  validating output. A shared Linux monotonic clock reports microseconds.
- DuckDB runs the first warmup. Its complete output must match the
  [pinned answer digest](../../sql/joins/answers.txt). Every other warmup
  and timed result is compared byte for byte. Each direction runs a
  discarded warmup followed by alternating engine order in the first
  comparison. Reversing the query order helps distinguish thermal or
  background effects from persistent differences. No timed outlier was
  dropped. These are repeated warm-file trials on one computer.
- The [audit](../../sql/joins/study.py) checks the schedule, exact
  statement text, output hashes, fixture and executable identities,
  elapsed times and host samples against the saved artifacts. The host
  also ran other software. Load averages and paging apply to the entire
  Mac. Neither directly measures this workload's CPU time or cache misses.

## Inputs

The 18 statements exercise three different questions. The input
[manifests](timings/fixtures.sha256) and [generators](../../sql/joins/fixtures.py)
are included. The large Parquet files stay outside Git.

1. **Six filtered joins** use twelve NYC taxi shards, twelve SF10
   lineitem projections and all 100 ClickBench Hits shards. The lookup
   tables are synthetic. For instance the second taxi lookup table repeats
   keys both within and across groups. Every eligible matching fact must
   contribute once per matching dimension record. The lookup attributes
   have no geographic or business interpretation.
2. **Four supplier joins** use the related `lineitem` and `supplier`
   tables from DuckDB's TPC-H generator at SF1 and SF10, with 6,001,215
   and 59,986,052 line items and 10,000 and 100,000 suppliers respectively.
   The [projection](../../sql/joins/tpch.py) writes integer cents from
   `l_extendedprice`, signed supplier keys and a nation key. Both scalar
   and grouped queries read ten fact files and one supplier file per
   scale. Each fact has exactly one supplier. We also checked both scalar
   joins against [direct aggregates of the original projections](tpch.log).
   These are custom SQL queries on TPC-H data. No official TPC-H score.
3. **Eight controlled probes** use 4,194,304 rows in eight shards,
   [generated](../../../tests/join_scale.py) without compression, statistics
   or dictionary encoding. The 256-key case fits a much smaller working
   set. At 131,072 keys the random and ordered fact shards contain the
   same multiset. A separate case samples double the key space, missing
   approximately half the time. Both the layout and the hit rate can
   change the amount of work. These controls do not isolate hardware
   cache effects.
