# Where Iceblood wins and what to test next

**Prioritize the public command, then integer DISTINCT.** File handling costs
more than all the individual scan losses combined. The strongest repeatable
engine-level gap is counting unique integer IDs.

## Matched local evidence

[Recording 2027-01-01T224528Z](../results/single_node/recordings/2027-01-01T224528Z.json.gz)
used the default ZeroDuck `text` image, DuckDB 2.0.1 and Iceblood 0.5.0
in one Linux ARM64 guest with 5 GiB. The rows below use 100 physical
ClickBench files. Times are medians in milliseconds, with every answer
checked. “Second” is the second execution on a new connection. The
[ZeroDuck prompt](../../engine/repl.sh#L56-L63) launches the reader again,
DuckDB keeps a CSV session and Iceblood uses Arrow IPC.

| Query | CPUs and execution | ZeroDuck | DuckDB | Iceblood |
|---|---|---:|---:|---:|
| Distinct users | 1 fresh | 720.6 | 3,663.7 | 515.9 |
| Distinct users | 8 fresh | 146.4 | 553.8 | 136.4 |
| Distinct users | 8 second | 127.6 | 348.4 | 88.0 |
| Top phrases | 8 fresh | 395.0 | 717.6 | 599.7 |
| Top phrases | 8 second | 351.2 | 518.6 | 254.9 |
| Top search engine and phrase pairs | 8 fresh | 560.8 | 1,047.7 | 438.9 |
| Top search engine and phrase pairs | 8 second | 481.4 | 959.7 | 626.8 |
| Distinct phrases | 8 second | 381.0 | 639.8 | 725.6 |

Across the 18 primary scans, matching Iceblood exactly wherever it was
faster and leaving every other query unchanged would save **5.2%** of
ZeroDuck time in either eight-CPU series and **7.2%** with one CPU.
That scenario says little about other datasets. The magnitude and even
direction of the text gaps change between runs.

## Ranked experiments

The subsequent [out-of-sample runs](../results/holdout/README.md) add a
separate priority for workloads with sparse joins. With random keys the
scalar join took 49.31 ms in ZeroDuck, 60.75 ms in DuckDB and 21.76 ms in
Iceblood. Some regular strides were another four times slower in ZeroDuck.
On the new meter data Iceblood led the plain integer DISTINCT cases on
both codecs and ZeroDuck led both dictionary cases. Reproduce both
encodings before generalizing a change to integer DISTINCT.

1. **Avoid per-file subprocesses on Linux.** In the separate eight-CPU
   absolute-path run, 18 scans took 4.666 s through `./zeroduck`, 2.816 s
   directly, 7.820 s in DuckDB and 3.757 s in Iceblood. The twelve
   100-file queries account for 1.771 s of the 1.850 s difference.
   [The shell](../../table#L104-L131) runs path utilities for each input.
   Removing half the overhead would save **0.925 s (20%)**, enough to
   reach rough parity with Iceblood here. Test relative paths, spaces,
   symlinked parents, missing files, repeated inputs and dimension paths.
   Keep container mount resolution separate.

2. **Measure duplicate work in integer sets.** Iceblood took less time
   on distinct users in 28 of 32 paired rounds across four configurations.
   In the fresh eight-CPU run ZeroDuck, DuckDB and Iceblood consumed
   1,005, 3,741 and 806 CPU-ms respectively. Median busy cores were 6.88,
   6.63 and 5.91. Investigate work per value before changing scheduling.
   [ZeroDuck already partitions](../../engine/MEMORY.md#deferred-integer-sets)
   and samples an early batch. [Iceblood](https://github.com/nicosuave/iceblood/blob/v0.5.0/pkg/exec/distinct.blood#L1-L36)
   can deduplicate locally or defer work according to observed repetition.
   Count probes, partition log bytes and fallback frequency before trying
   a bounded local set. Closing half the observed gap saves **102 ms**
   on one CPU or **5 ms** on eight, fresh. Vary file order, skew, all-unique
   inputs, zero, NULL, collisions and spill boundaries. Verify exact counts.

3. **Profile composite ranking independently.** Pairs explain **122 of
   163 ms** of fresh eight-CPU losses. The second execution favors ZeroDuck.
   [Iceblood's count bins](https://github.com/nicosuave/iceblood/blob/v0.5.0/pkg/exec/count_bins.blood#L1-L18)
   bound candidates before merging. [ZeroDuck's composite path](../../engine/MEMORY.md#grouped-distinct-and-composite-keys)
   already stores the first integer inline. Separate overflow probes, counter
   contention and ranking time. Only pursue pruning if merging dominates.
   Half the fresh gap is **61 ms**, about 2% of the primary suite. Retain
   ties and keys split across workers. Never discard a candidate on a
   saturated counter or a local top ten alone.

## Cloud comparison controls

The [native cloud run](../results/hosted/README.md) kept all four
requests separate on the same session for each query and round.
Across the 18 scans and 18 joins, summed medians changed from request
two to three by less than 1% for ZeroDuck (4.921 to 4.919 s) and
DuckDB (9.270 to 9.308 s). Iceblood fell from 4.651 to 3.374 s (27%).
On request four the totals were 4.916, 9.301 and 3.364 s respectively.
ZeroDuck launches its reader again on every statement. The other
engines keep running. This workload repeats the exact same SQL.

[Iceblood's ordinary page lookup](https://github.com/nicosuave/iceblood/blob/v0.5.0/pkg/pages/pages.blood#L231-L260)
can admit a page on reuse. A page accessed once per statement might first hit
on execution three. [Disabling its data cache](https://github.com/nicosuave/iceblood/blob/v0.5.0/docs/performance.md#in-memory-cache)
with `--cache-memory 0` still allows footer reuse. Log [DuckDB's metadata cache setting](https://duckdb.org/docs/current/configuration/overview)
and test it separately if exploring reuse. We have no cache-off run or
changing-predicate control. The timing alone cannot establish how much
of the difference comes from caching. Require counters and a matched working-set sweep before
budgeting for persistent decoded pages.

Broader SQL is a separate goal. The [capacity study](../analytics/CAPACITY.md)
excluding nesting returned 511/528 correct cases for **indexed** ZeroDuck,
528 for DuckDB and 528 for a different Iceblood development build.
Those tests used different OS environments. Retest the 17 refusals on
one Linux host before drawing performance conclusions.

## Reproduce

Run `.venv/bin/python -B benchmarks/single_node/report.py --check` from
the repository root. In [history.json](../results/single_node/history.json)
use `all1`, `all8`, `open8` and `entry8`. Sum only positive per-query
differences between ZeroDuck and Iceblood and divide by ZeroDuck's suite
total. Pair samples by query and repeat within each run. Busy cores are
the median of `1000 × cpu_us / wall_ns`. The savings above are scenarios.
No proposed optimization was timed here.
