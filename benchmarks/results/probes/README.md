# Exact sets at two scales

[Timings and probe counts](tables.md) · [Implementation and bounds](../../../engine/MEMORY.md#partition-ownership-and-output) · [Plan](../../../PLAN.md#priority-queue)

## What changed

The previous [v23 reader](../../../engine/table-v23.hex) starts in a
32 MiB slot range. Four occupied slots send a search to a larger range.
On eight ClickBench shards, the integer distinct loop needed 1.16 slot
visits per lookup and only 0.28% reached the larger table. On 100 shards
the figures rose to 4.26 and 71.43%. The pair set for regional distinct
users reached 5.20 visits and 72.18% overflow. It reserved 17,996,651
records with only 17,578 block refills. Those measurements made avoiding
record reads a higher priority than changing the block allocator.

Two independent experiments reduced the work.

* The [run experiment](../../../experiments/distinct-runs.hex) skips
  consecutive duplicate physical integers and repeated selected pairs
  within one page. For example, in shards 0, 50 and 99, respectively,
  919,389, 832,275 and 780,295 rows had the previous row's user ID.
  No input order is required. On the 100-shard runs the paired speedups
  over v23 were 1.27× on Q5 and 1.18× on Q9.
* The [tag experiment](../../../experiments/distinct-tag.hex) stores
  a 32-bit record offset and 32 bits of the measure in each eight-byte
  pair slot. The reader can skip fetching a record if those bits differ.
  A possible hit still compares the full key, NULL flag and 64-bit measure.
  This alone improved Q9 by 1.43× across 100 shards.

The [combined build](../../../experiments/distinct-scalar.hex) measured
1,040 ms for Q9 against 1,901 ms on v23 and 655 ms on DuckDB. The
median paired speedup over v23 was 1.77×. For Q5 it was 1.16×. Q6
was essentially unchanged at 0.98×. Q14 at eight shards slipped to
0.94×. These paired trials predate the optional partitioned frequency
path. See the first table for the subsequent final reader rerun.

The [control](../../probes/controls.py) uses the same nullable integer
tuples in runs of eight and shuffled within each of eight shards. Each
file uses PLAIN, no compression and identical row-group sizes. Every
user ID has zero in its low word, making the tag useless and forcing
full comparisons. All 4,194,304 rows were included. The grouped query
improved 1.18× in runs and regressed to 0.93× shuffled. Scalar counts
were close to unchanged. This is a trade-off when keys rarely repeat
and low bits carry no information.

## Worker CPU and faults

The [baseline resource probe](../../probes/usage.hex) captures Linux
getrusage at worker exit. The [instrumented probe](../../probes/reader.hex)
separately counts slot visits, reservations and refills per worker. Each
eight-worker run is checked against the other build. The [raw rows](base.csv)
have three labels followed by 18 resource words and 82 instrumented
words in completion order. The two runs do not pair individual workers.
The [report](../../probes/report.py) sums each side separately. Within
a histogram, bucket one counts starts, bucket five counts visits to slot
five, and bucket sixteen includes every visit from slot sixteen on.
The special integer zero bypasses the slot loop. Byte dictionaries can
intern unused keys, so reservations are not result cardinalities.

On 8M-row Q5 the workers used 645 ms of system CPU and 194 ms of user
CPU in aggregate. This is one diagnostic run. Minor faults include
file-backed mappings and shared pages seen by multiple processes.
They do not establish bytes read from storage or hardware cache misses.
A [preparation experiment](../../../experiments/distinct-touch.hex)
requested MADV_POPULATE_WRITE on the first 32 MiB before forking.
The paired Q5 result was 1.02× parallel, with mixed controls and
considerable run-to-run variation. The reader retains demand paging.

## Capacity and verification

[Regression results](final-validation.log) include static checks, 2,158
table checks, 168 reader cases, nine SQL cases and 612 damage probes.
The [full-output checks](final-full.log) match 17,630,976 users and
6,019,103 phrases on 99,997,497 rows with file and row-group scheduling.
On eight shards the complete Q9, Q11 and Q14 outputs match after sorting.
The [100-shard ranking check](final-top.log) verifies the requested top
ten for Q9, Q11, Q13 and Q14. It does not check every group at that scale.

The [two-pass full-scale check](large.log) compared Q5, Q6 and all ten
Q13 keys and counts against fresh DuckDB queries. Each matched.

The [capacity test](final-capacity.log) uses 900,000 distinct strings
with a common 1 KiB prefix. One scalar pass failed with status 2 and no
output. Two passes returned exactly 900,000 with serial, file and
row-group scheduling. Two-pass frequency ranking returned ten unique
keys with count one. Separate differential fixtures use unequal counts
to check global ranking and include long keys, empty strings, NULLs,
unused dictionary entries and independent keys with equal low bits.

Partitioning repeats the scan and does not spill to disk. It restricts
how many keys a pass must retain. A skewed partition can still overflow.
For Q13 on eight shards two passes took 217 ms against 164 ms for one.
Keep the single pass as the default. Grouped distinct does not support
partitioning yet. The input paths and contents must stay fixed.

### Memory cost of rescanning

| 8M rows, eight workers | One pass PSS KiB | Two passes PSS KiB | One pass ms | Two passes ms |
|---|---:|---:|---:|---:|
| Q5 | 82,827 | 77,896 | 60.59 | 94.57 |
| Q6 | 133,864 | 99,252 | 138.18 | 206.18 |
| Q13 | 139,316 | 123,109 | 164.16 | 216.54 |

[One-pass counts](memory-columnsDistinct.csv) · [Two-pass counts](memory-columnsDistinctPasses.csv) · [Frequency](memory-columnsDistinctGroupsPasses.csv)

The sampler sums proportional set size across the process tree,
including grandchildren, using fresh processes outside timing. Values
are observed maxima over five to 23 samples. They can miss peaks and
include file mappings. The short two-pass Q5 sample saw at most nine
processes out of a possible ten. Treat small differences as inconclusive.
Rescanning halves neither all allocations nor the input working set.

## Reproduction

Use the pinned Linux ARM64 DuckDB 2.0.1 CLI and the same original Parquet
shards described in the [project README](../../../README.md). The Docker
container has a 3 GiB limit, read-only inputs and no network. Each timing
is one warmup plus seven measured trials, alternating two engines or
rotating three. The ZeroLang process starts per trial. DuckDB uses a
resident CLI. Each side materializes the answer and the harness checks
it outside the timer. Host paging varied substantially. These are local
measurements. They do not represent an official ClickBench score.

```sh
bash benchmarks/table.sh
bash benchmarks/probes.sh full
bash benchmarks/probes/tables.sh
```

The last command prints tables from the archived trials. The other
commands run the current source. Code paths for parsing, hashing, process
control, partitioning, merging and formatting are all hand-authored hex.
