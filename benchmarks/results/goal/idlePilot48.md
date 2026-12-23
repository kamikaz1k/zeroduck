# Reusing private record pages across changes of query

The Apple guest ran 5 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.262× | 1.568× | 266.07 | 417.20 | +57.47 | 1.539× | 1/12 | 1.095× | +48.41 | 4/6 |
| A | channel-hard | 1.994× | 1.363× | 306.08 | 417.20 | +97.48 | 1.377× | 1/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 1.620× | 1.441× | 289.51 | 417.20 | +80.91 | 1.323× | 2/12 | 1.015× | -4.59 | 3/6 |
| A | channel-advice | 1.554× | 1.299× | 321.12 | 417.20 | +112.52 | 1.266× | 2/12 | 0.961× | -35.47 | 3/6 |
| A | channel-idle | 2.474× | 1.821× | 229.11 | 417.20 | +20.51 | 1.714× | 3/12 | 1.226× | +116.58 | 5/6 |
| B | v47 | 1.975× | 1.349× | 269.01 | 362.91 | +87.55 | 1.380× | 0/12 | 1.018× | +7.99 | 3/6 |
| B | channel-hard | 1.995× | 1.400× | 259.18 | 362.91 | +77.73 | 1.459× | 0/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.499× | 1.409× | 257.56 | 362.91 | +76.10 | 1.469× | 0/12 | 1.045× | +24.06 | 4/6 |
| B | channel-advice | 1.509× | 1.377× | 263.60 | 362.91 | +82.15 | 1.247× | 0/12 | 1.028× | +18.99 | 3/6 |
| B | channel-idle | 1.685× | 1.575× | 230.44 | 362.91 | +48.98 | 1.585× | 1/12 | 1.180× | +80.86 | 5/6 |
| Both | v47 | 2.046× | 1.419× | 266.97 | 378.91 | +77.51 | 1.433× | 1/24 | 1.052× | +26.64 | 7/12 |
| Both | channel-hard | 1.986× | 1.359× | 278.76 | 378.91 | +89.31 | 1.409× | 1/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.652× | 1.372× | 276.11 | 378.91 | +86.66 | 1.372× | 2/24 | 1.045× | +24.06 | 7/12 |
| Both | channel-advice | 1.572× | 1.346× | 281.49 | 378.91 | +92.04 | 1.248× | 2/24 | 1.028× | +18.99 | 6/12 |
| Both | channel-idle | 2.358× | 1.641× | 230.89 | 378.91 | +41.44 | 1.660× | 4/24 | 1.201× | +95.20 | 10/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 411.17 | 1.000× | 2668.7 | 389.1 | 0.0 | 155,644 | 906.9 | — |
| duck | 2 | 382.77 | 1.000× | 2437.9 | 290.8 | 0.0 | 55,993 | 939.7 | — |
| v47 | 1 | 274.04 | 1.548× | 1678.8 | 441.1 | 0.0 | 316,133 | — | — |
| v47 | 2 | 285.27 | 1.387× | 1759.3 | 477.8 | 0.0 | 316,282 | — | — |
| channel-hard | 1 | 297.16 | 1.408× | 1772.9 | 497.6 | 0.0 | 315,344 | 0.1 | — |
| channel-hard | 2 | 278.42 | 1.442× | 1698.0 | 406.4 | 0.0 | 315,102 | 0.1 | 0.24 |
| channel-keys | 1 | 269.20 | 1.530× | 1697.6 | 400.1 | 0.0 | 227,632 | 341.2 | — |
| channel-keys | 2 | 268.25 | 1.338× | 1623.4 | 406.8 | 0.0 | 181,592 | 341.3 | 10.14 |
| channel-advice | 1 | 281.72 | 1.445× | 1815.6 | 551.0 | 0.0 | 228,160 | 341.2 | — |
| channel-advice | 2 | 299.60 | 1.211× | 1855.5 | 490.7 | 0.0 | 181,674 | 341.2 | 10.06 |
| channel-idle | 1 | 237.84 | 1.697× | 1518.6 | 275.9 | 0.0 | 182,332 | 341.2 | — |
| channel-idle | 2 | 224.87 | 1.539× | 1386.1 | 157.0 | 0.0 | 94,726 | 341.3 | 10.52 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.226× | 1.207–1.245× | 5/6 | +116.58 | -353,321 | +0 | +0.0 |
| channel-hard | B | 1.180× | 1.164–1.196× | 5/6 | +80.86 | -353,672 | +0 | +0.0 |
| channel-hard | BOTH | 1.201× | 1.196–1.207× | 10/12 | +95.20 | -353,624 | +0 | +0.0 |
| channel-keys | A | 1.204× | 1.200–1.209× | 4/6 | +85.25 | -132,352 | +0 | +0.0 |
| channel-keys | B | 1.112× | 1.087–1.137× | 5/6 | +50.38 | -132,446 | +0 | +0.0 |
| channel-keys | BOTH | 1.151× | 1.137–1.165× | 9/12 | +71.15 | -132,390 | +0 | +0.0 |
| channel-advice | A | 1.290× | 1.200–1.379× | 6/6 | +139.99 | -132,768 | +0 | +0.0 |
| channel-advice | B | 1.141× | 1.119–1.164× | 6/6 | +72.88 | -132,725 | +0 | +0.0 |
| channel-advice | BOTH | 1.182× | 1.164–1.200× | 12/12 | +80.64 | -132,752 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-keys | channel-advice | channel-idle |
|---|---:|---:|---:|---:|---:|---:|
| Distinct campaigns | 7.38 | 2.06 | 2.10 | 2.43 | 2.47 | 2.23 |
| Distinct original URLs | 98.96 | 78.80 | 79.58 | 61.29 | 64.41 | 59.21 |
| Original URL and search engine | 109.81 | 97.96 | 102.05 | 95.80 | 100.84 | 77.99 |
| Original URL starts with https:// | 26.02 | 5.44 | 6.92 | 23.09 | 23.28 | 5.89 |
| Distinct titles | 136.75 | 82.70 | 88.12 | 93.51 | 90.50 | 85.58 |

[Drivers](idlePilot48-drivers.sha256) · [Evidence](idlePilot48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [idlePilot48-a-load](idlePilot48-a-load.csv) | 70 | 0 | 1,314 | 5 | 25,940 | 22,046 | [Before](idlePilot48-a-load-start.txt) · [After](idlePilot48-a-load-end.txt) |
| [idlePilot48-b-load](idlePilot48-b-load.csv) | 34 | 0 | 305 | 4 | 7,762 | 10,150 | [Before](idlePilot48-b-load-start.txt) · [After](idlePilot48-b-load-end.txt) |
