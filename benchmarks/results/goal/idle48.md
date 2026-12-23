# Does a different query change the cost of writing the same keys?

All 288 measured DISTINCT answers, all priming calls and all intervening queries matched DuckDB. Every request revisits the same eight original shards. Each reader has an independent coordinator. The URL and title tests use the same session in that order. The table reports median minor faults on the returning DISTINCT request only, summed over waited-for children. Kernel time uses clock ticks and sessions have 4 rounds. The order reverses on even rounds. The serial and parallel string filters use identical inputs and predicates. There are no latency measurements in this diagnostic.

Hard discards all storage. Keys keeps private records. Advice requests normal inheritance going in and out. Idle excludes the unused mapping from separate address spaces and restores normal inheritance before publication. Denied forces a failed restore and falls back to the original map. Unavailable forces a rejected exclusion request. The [memory flags](https://man7.org/linux/man-pages/man5/proc_pid_smaps.5.html) are checked after every measured reply. Only Idle excluded 1,284 MiB of virtual space, with a smaller resident portion. The count uses [waited-for child faults](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html).

[Process readings](idle48.csv) · [Answer checks](idle48.err) · [Packed checks](../../../tests/check_idle.py)

| Reader | Next DISTINCT | None | Distinct IP | Prefix serial | Parallel | Contains serial | Parallel | RSS MiB |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | Distinct original URLs | 105,356 | 105,274 | 105,296 | 105,328 | 105,268 | 105,301 | 0.06 |
| channel-hard | Distinct titles | 69,688 | 69,659 | 69,698 | 69,682 | 69,685 | 69,664 | 0.06 |
| channel-keys | Distinct original URLs | 17,996 | 18,005 | 18,102 | 105,252 | 18,142 | 105,306 | 341.34 |
| channel-keys | Distinct titles | 23,639 | 23,591 | 23,660 | 69,669 | 23,672 | 69,678 | 341.34 |
| channel-advice | Distinct original URLs | 18,016 | 18,002 | 18,033 | 105,290 | 18,072 | 105,330 | 341.30 |
| channel-advice | Distinct titles | 23,614 | 23,649 | 23,602 | 69,666 | 23,724 | 69,686 | 341.32 |
| channel-idle | Distinct original URLs | 18,024 | 18,005 | 17,967 | 17,985 | 18,017 | 18,003 | 341.33 |
| channel-idle | Distinct titles | 23,637 | 23,611 | 23,590 | 23,621 | 23,580 | 23,634 | 341.33 |
| channel-denied | Distinct original URLs | 105,264 | 105,260 | 105,299 | 105,272 | 105,276 | 105,314 | 0.06 |
| channel-denied | Distinct titles | 69,703 | 69,686 | 69,662 | 69,694 | 69,678 | 69,687 | 0.06 |
| channel-unavailable | Distinct original URLs | 18,024 | 18,039 | 18,046 | 105,356 | 18,108 | 105,341 | 341.27 |
| channel-unavailable | Distinct titles | 23,618 | 23,613 | 23,672 | 69,690 | 23,692 | 69,682 | 341.32 |

## Paired effect on the next DISTINCT query

Each value subtracts the observation after the serial filter from the same round after the parallel filter, taking the median across both filters and all rounds. Positive values mean the next query did more work. Kernel CPU is summed over workers, so it may exceed wall time.

| Reader | Field | Pairs | More minor faults | Median extra minor | Extra major | Extra kernel ms |
|---|---|---:|---:|---:|---:|---:|
| channel-hard | Distinct original URLs | 8 | 6 | +33 | +0 | +65.00 |
| channel-hard | Distinct titles | 8 | 2 | -22 | +0 | +0.00 |
| channel-keys | Distinct original URLs | 8 | 8 | +87,172 | +0 | +830.00 |
| channel-keys | Distinct titles | 8 | 8 | +46,008 | +0 | +1665.00 |
| channel-advice | Distinct original URLs | 8 | 8 | +87,282 | +0 | +415.00 |
| channel-advice | Distinct titles | 8 | 8 | +45,996 | +0 | +140.00 |
| channel-idle | Distinct original URLs | 8 | 3 | -11 | +0 | -5.00 |
| channel-idle | Distinct titles | 8 | 5 | +24 | +0 | -25.00 |
| channel-denied | Distinct original URLs | 8 | 4 | +3 | +0 | -25.00 |
| channel-denied | Distinct titles | 8 | 6 | +19 | +0 | -40.00 |
| channel-unavailable | Distinct original URLs | 8 | 8 | +87,296 | +0 | +350.00 |
| channel-unavailable | Distinct titles | 8 | 8 | +46,004 | +0 | +85.00 |
