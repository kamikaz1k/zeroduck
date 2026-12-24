# Why a 914× file size gap became a 1.58× time gap

[Explore all 22 queries](../../../PROGRESS.html#dispatch) · [Counts by run](counts.csv) · [Native join timings](../sql-joins/README.md) · [Reproduce](../../footprint/README.md)

These traces use the [bounded baseline](../sql-joins/README.md).
The [buffered build](../sql-promotion/README.md) has the same file size
and a different instruction stream. The [shared reader](../sql-compact/README.md)
is smaller. The traces below belong only to the bounded build.

A Parquet query selects a small part of a database engine and then runs
that part repeatedly. In two passes over 18 joins and four single-table
queries, we saw just **303,869 distinct instruction addresses** in the
DuckDB executable. That is **2.63%** of its 11.57 million possible ARM64
positions, even after combining all the traces. ZeroDuck reached 7,416
positions out of 19,971, or 37.13%. These percentages describe this query
selection and exclude DuckDB startup.

The 18 joins took **1.123 s in ZeroDuck and 1.768 s in DuckDB** by
summed native medians. Averaging two independent traces per query and
summing over the same joins, we counted **45.38 billion** user-mode
instructions dispatched in ZeroDuck and **86.03 billion** in DuckDB.
The instruction ratio was **1.90×**. The native time ratio was **1.58×**.

## One query from disk to execution

The [taxi statement](../../sql/cases.tsv) scans 41,169,720 trips in
12 Parquet files, selects pickup zones below 100 and computes integer
aggregates. Both engines returned the same six fields for 6,805,040
matching trips. Here is how the comparison changes with the measurement.

| Measure | ZeroDuck | DuckDB 2.0.1 CLI | DuckDB ÷ ZeroDuck |
|---|---:|---:|---:|
| Whole executable, bytes | 82,576 | 75,508,568 | 914.41× |
| File bytes in loadable segments | 82,576 | 57,009,392 | 690.39× |
| Possible ARM64 instruction positions | 19,971 | 11,573,602 | 579.52× |
| Distinct addresses reached in the executable | 3,488 | ≈180,003 | 51.61× |
| User-mode dispatches including repeats and libraries | 821.80 million | 1,364.05 million | 1.66× |
| Native elapsed time | 15.61 ms | 42.50 ms | 2.59× |

Each ARM64 position is four bytes. These are upper bounds. We subtract
ZeroDuck's 176-byte header and 2,516 known inline data bytes. DuckDB's
executable segment includes alignment, stubs and possibly other data.
Positions can also contain instructions that no tested query reached.

The last row reports separate median times and the median of 16 paired
time ratios. Dividing the displayed medians gives a different statistic.
The two trace runs are separate from those native measurements.

**The most useful number is 69–70.** That many instruction addresses
accounted for half the dispatches inside DuckDB's main executable on
the taxi scan. ZeroDuck needed 55. For 90%, the counts were 1,765–1,790
and 133. To compute these numbers we rank addresses by their execution
counts and add them until reaching the threshold. Those addresses need
not be adjacent. This is a measure of repetition, and cannot establish
cache residency, misses or elapsed time per function.

## Where the bytes went

The [ELF headers](../sizes/binaries.json) describe which parts of the
file the loader maps. The [ELF specification](https://www.sco.com/developers/gabi/latest/ch5.pheader.html)
calls these segments `PT_LOAD`. Mapping a segment does not require
executing every instruction in it.

| DuckDB file category | Bytes | Share |
|---|---:|---:|
| Executable segment, including 46,288,240 bytes of `.text` | 46,294,408 | 61.3% |
| Static symbol and string tables outside loadable segments | 18,429,717 | 24.4% |
| Stack unwinding and exception metadata | 7,012,228 | 9.3% |
| Other loadable bytes, including read-only constants | 3,702,756 | 4.9% |
| Remaining bytes outside loadable segments | 69,459 | 0.1% |
| **Total** | **75,508,568** | **100%** |

DuckDB ships a general SQL database and shell. ZeroDuck is a specialized
read-only engine with a separate launcher. Both sizes exclude external
libraries, memory allocated for a query and input data. The file ratio
says little about the memory needed for a hash table or the amount of
Parquet data each engine will read.

## What keeps DuckDB competitive

DuckDB [processes vectors of up to 2,048 values by default](https://duckdb.org/docs/2.0/internals/vector.html).
That spreads the cost of choosing an operator across many rows. Its
[Parquet reader](https://duckdb.org/docs/2.0/data/parquet/overview.html)
can read only the required columns and push down filters to avoid work
when the file has useful statistics. A query can benefit from specialized
code even when the rest of the database occupies many megabytes.

Using only the CLI's [symbol names and address ranges](functions.json),
we matched selected instruction positions to functions. The percentages
below divide the combined hits over two traces by all dispatches inside
the DuckDB executable for that query. They include inlined code, exclude
separate callees and do not measure time.

| Query | DuckDB function | Function bytes | Share of dispatches |
|---|---|---:|---:|
| NYC taxi filter | `DictionaryDecoder::Filter` | 796 | 25.50% |
| ClickBench advertising filter | `DictionaryDecoder::Filter` | 796 | 43.22% |
| Lineitem filter | `DecompressBranchless` in Snappy | 1,524 | 65.77% |
| Nonempty URLs | `DecompressBranchless` in Snappy | 1,524 | 67.02% |
| SF10 supplier join by nation | `JoinHashTable::GetRowPointers` | 4,292 | 12.29% |

The advertising filter shows why reducing repeated work can matter more
than reducing file size. The [Parquet census](../goal/id-rows.csv) found
97,801,924 of 99,997,497 rows represented by 168,524 repeated-ID runs.
ZeroDuck can [evaluate a run once](../../../publication/README.md#count-the-runs-that-the-writer-already-found)
and add its length. That query dispatched **138.84 million** instructions
in ZeroDuck versus **1.775 billion** in DuckDB. That averages just **1.39
versus 17.75 instructions per input row** because a single update can
advance thousands of logical rows. The native paired time ratio was 7.30×.
Different input distributions can change that result.

## Why the instruction ratio and speedup differ

| Workload | Instructions, DuckDB ÷ ZeroDuck | Native time, DuckDB ÷ ZeroDuck |
|---|---:|---:|
| Taxi join with unique lookup keys | 0.96× | 1.49× |
| Grouped lineitem join | 1.59× | 1.08× |
| SF1 supplier join | 1.56× | 1.20× |
| SF10 supplier join by nation | 2.04× | 1.55× |
| All 18 joins, ratios of totals | **1.90×** | **1.58×** |

The taxi join is the clearest counterexample. DuckDB dispatched about
3.6% fewer instructions on both passes. ZeroDuck still won all 24
[native pairs](../sql-joins/README.md). For the grouped lineitem join
the apparent advantage from the counts shrank to 8% in native time.

A vector operation can process more values than a scalar one. An
independent instruction may overlap several others. A dependent load
can stall a worker while it waits for data. The sum across all threads
also includes work done in parallel, while the wall clock depends on
when the last worker finishes. See [Arm's performance counter guide](https://developer.arm.com/community/arm-community-blogs/b/architectures-and-processors-blog/posts/profile-firmware-with-performance-monitor-unit-in-armv8-a-cpu).
The Apple Linux guest did not expose hardware cycle or instruction counters.
These traces cannot tell us which of these effects caused a particular
native result. Emulation itself can change library choices and scheduling.

### The same effect in ZeroDuck

Adding joins grew ZeroDuck from **57,008 to 82,576 bytes**, up 44.85%.
In each of the four single-table queries, only **16 distinct instruction
addresses** in the extra 25,568 bytes ran. They accounted for 36 or 204
dispatches in the planner. The new join kernel had zero. The old and
new readers' total counts were within 0.83% in every comparison, including
all worker processes. The [native crossover](../sql-joins/README.md#effect-on-single-table-reads)
also found no consistent change across six engine orders.

**Engineering implication.** Keep the file size metric for distribution
and track performance separately. For the slowest joins, compare
Snappy decoding, aggregate updates and worker balance on the same inputs.
A worthwhile change should reduce measured elapsed time across more
than one dataset and preserve the answers. A smaller executable alone
would give us little evidence of a faster query.

**Follow-up.** [Native worker profiles and controlled trials](../sql-join-profile/README.md)
found two changes that cut the sum of 18 join medians from 1,125 to
704 ms in one run. The experimental reader stayed at 82,576 bytes.
The dispatch counts above use the original reader.

## Measurement limits

- [Two QEMU traces](counts.csv) per statement used the exact Linux ARM64
  executables from the native trials. The [QEMU instruction hook](https://www.qemu.org/docs/master/devel/tcg-plugins.html)
  runs before dispatch. These are guest user-mode counts. Kernel work,
  native retired instructions, cycles, CPU time and cache misses are
  separate measurements.
- ZeroDuck starts a process per query. Its counts include setup, output and
  forked workers. DuckDB stays resident with eight query threads. A write
  marker after a warmup starts the window, which includes reading SQL,
  planning, execution, CSV output, CLI bookkeeping and any concurrent
  background work. The end marker precedes shutdown. The joins use the
  same bound views as the native study. The single-table cases use the
  [original file-list SQL](../sql/archive.tsv).
- All shared-library dispatches are included in the total. Only the main
  executables have per-address counts. The 22 queries cover all 18 new
  joins and four selected scans. They do not represent arbitrary SQL,
  startup costs or the rest of DuckDB.
- [Native times](../sql-joins/README.md#what-the-comparison-measures) come
  from separate uninstrumented, warm-file trials on a busy host. The
  per-query ratios use 16 paired runs for each scan and 24 for each join.
  The full join time ratio uses the sum of per-query medians. No QEMU
  timings or additional queries enter those scores.

The [analysis scripts](../../footprint/README.md) check the 96 profiles,
the symbol ranges, the original native timing rows and the calibration
loops. [Per-function counts](functions.csv) and the [compressed traces](traces.json.xz)
are available for independent analysis.

### Independent replay

We repeated the complete collection in a fresh guest directory after
checking all 200 input files. The [second 96 profiles](replay/counts.csv)
are separate from the first set used above and on the dashboard. They
give a summed instruction ratio of **1.897×**, compared with **1.896×**
on the first collection. The largest change in any individual statement's
two-trace average was 2.69% for DuckDB and 0.91% for ZeroDuck. On all four
traces of the unique-key taxi join, DuckDB dispatched fewer instructions.
The replay checks instruction counts only and reuses the same native timing
records. It does not add another independent machine or timing campaign.
