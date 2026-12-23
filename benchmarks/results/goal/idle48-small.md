# Does a different query change the cost of writing the same keys?

All 72 measured DISTINCT answers, all priming calls and all intervening queries matched DuckDB. Every request revisits the same eight original shards. Each reader has an independent coordinator. The URL and title tests use the same session in that order. The table reports median minor faults on the returning DISTINCT request only, summed over waited-for children. Kernel time uses clock ticks and sessions have 1 rounds. The order reverses on even rounds. The serial and parallel string filters use identical inputs and predicates. There are no latency measurements in this diagnostic.

Hard discards all storage. Keys keeps private records. Advice requests normal inheritance going in and out. Idle excludes the unused mapping from separate address spaces and restores normal inheritance before publication. Denied forces a failed restore and falls back to the original map. Unavailable forces a rejected exclusion request. The [memory flags](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) are checked after every measured reply. Only Idle excluded 1,284 MiB of virtual space, with a smaller resident portion. The count uses [waited-for child faults](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html).

[Process readings](idle48-small.csv) · [Answer checks](idle48-small.err) · [Packed checks](../../../tests/check_idle.py)

| Reader | Next DISTINCT | None | Distinct IP | Prefix serial | Parallel | Contains serial | Parallel | RSS MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | Distinct original URLs | 105,295 | 105,353 | 105,266 | 105,275 | 105,268 | 105,254 | 0.06 |
| channel-hard | Distinct titles | 69,660 | 69,674 | 69,710 | 69,692 | 69,666 | 69,618 | 0.06 |
| channel-keys | Distinct original URLs | 18,113 | 17,960 | 17,990 | 105,343 | 18,208 | 105,372 | 341.31 |
| channel-keys | Distinct titles | 23,556 | 23,639 | 23,525 | 69,673 | 23,725 | 69,690 | 341.31 |
| channel-advice | Distinct original URLs | 18,117 | 18,050 | 17,994 | 105,226 | 18,092 | 105,333 | 341.22 |
| channel-advice | Distinct titles | 23,608 | 23,579 | 23,602 | 69,699 | 23,654 | 69,681 | 341.23 |
| channel-idle | Distinct original URLs | 18,104 | 18,021 | 18,083 | 18,094 | 18,009 | 17,967 | 341.32 |
| channel-idle | Distinct titles | 23,620 | 23,614 | 23,630 | 23,573 | 23,651 | 23,602 | 341.32 |
| channel-denied | Distinct original URLs | 105,275 | 105,255 | 105,336 | 105,216 | 105,209 | 105,339 | 0.06 |
| channel-denied | Distinct titles | 69,695 | 69,690 | 69,637 | 69,696 | 69,672 | 69,612 | 0.06 |
| channel-unavailable | Distinct original URLs | 18,045 | 18,040 | 18,065 | 105,354 | 18,048 | 105,277 | 341.32 |
| channel-unavailable | Distinct titles | 23,662 | 23,617 | 23,587 | 69,665 | 23,684 | 69,687 | 341.32 |

## Paired effect on the next DISTINCT query

Each value subtracts the observation after the serial filter from the same round after the parallel filter, taking the median across both filters and all rounds. Positive values mean the next query did more work. Kernel CPU is summed over workers, so it may exceed wall time.

| Reader | Field | Pairs | More minor faults | Median extra minor | Extra major | Extra kernel ms |
|---|---|---:|---:|---:|---:|---:|
| channel-hard | Distinct original URLs | 2 | 1 | -2 | +0 | +1610.00 |
| channel-hard | Distinct titles | 2 | 0 | -33 | +0 | -95.00 |
| channel-keys | Distinct original URLs | 2 | 2 | +87,258 | +0 | +230.00 |
| channel-keys | Distinct titles | 2 | 2 | +46,056 | +0 | +65.00 |
| channel-advice | Distinct original URLs | 2 | 2 | +87,236 | +0 | +880.00 |
| channel-advice | Distinct titles | 2 | 2 | +46,062 | +0 | +350.00 |
| channel-idle | Distinct original URLs | 2 | 1 | -16 | +0 | -75.00 |
| channel-idle | Distinct titles | 2 | 0 | -53 | +0 | +10.00 |
| channel-denied | Distinct original URLs | 2 | 1 | +5 | +0 | +305.00 |
| channel-denied | Distinct titles | 2 | 1 | -0 | +0 | +55.00 |
| channel-unavailable | Distinct original URLs | 2 | 2 | +87,259 | +0 | +1720.00 |
| channel-unavailable | Distinct titles | 2 | 2 | +46,040 | +0 | +610.00 |
