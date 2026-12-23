# Reusing private record pages across changes of query

The Apple guest ran 5 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-advice`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.085× | 1.389× | 353.15 | 490.53 | +107.89 | 1.404× | 3/12 | 1.174× | +136.39 | 5/6 |
| A | channel-advice | 1.608× | 1.361× | 360.53 | 490.53 | +115.26 | 1.305× | 3/12 | 1.000× | +0.00 | 0/6 |
| A | channel-idle | 2.574× | 1.762× | 278.44 | 490.53 | +33.17 | 1.883× | 5/12 | 1.524× | +311.67 | 5/6 |
| A | channel-busy | 1.580× | 1.346× | 364.47 | 490.53 | +119.20 | 1.046× | 4/12 | 1.115× | +123.55 | 4/6 |
| A | channel-next | 2.664× | 1.912× | 256.61 | 490.53 | +11.35 | 1.902× | 4/12 | 1.783× | +408.45 | 5/6 |
| B | v47 | 1.905× | 1.297× | 416.93 | 540.74 | +146.56 | 1.322× | 3/12 | 0.896× | -116.07 | 2/6 |
| B | channel-advice | 1.340× | 1.273× | 424.78 | 540.74 | +154.41 | 1.361× | 0/12 | 1.000× | +0.00 | 0/6 |
| B | channel-idle | 2.065× | 1.746× | 309.63 | 540.74 | +39.27 | 1.723× | 4/12 | 1.342× | +212.87 | 5/6 |
| B | channel-busy | 1.703× | 1.641× | 329.43 | 540.74 | +59.06 | 1.619× | 4/12 | 1.253× | +171.03 | 5/6 |
| B | channel-next | 2.261× | 2.047× | 264.22 | 540.74 | -6.15 | 2.106× | 7/12 | 1.723× | +392.68 | 6/6 |
| Both | v47 | 1.919× | 1.305× | 383.73 | 500.60 | +133.43 | 1.387× | 6/24 | 1.069× | +56.39 | 7/12 |
| Both | channel-advice | 1.480× | 1.400× | 357.55 | 500.60 | +107.25 | 1.311× | 3/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-idle | 2.321× | 1.747× | 286.56 | 500.60 | +36.26 | 1.782× | 9/24 | 1.386× | +254.79 | 10/12 |
| Both | channel-busy | 1.767× | 1.443× | 346.88 | 500.60 | +96.58 | 1.430× | 8/24 | 1.156× | +136.27 | 9/12 |
| Both | channel-next | 2.558× | 2.017× | 248.17 | 500.60 | -2.13 | 1.933× | 11/24 | 1.742× | +408.45 | 11/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 747.00 | 1.000× | 4782.9 | 838.8 | 0.0 | 154,884 | 872.3 | — |
| duck | 2 | 479.73 | 1.000× | 3115.7 | 393.1 | 0.0 | 79,590 | 917.5 | — |
| v47 | 1 | 417.14 | 1.683× | 2605.5 | 959.5 | 0.0 | 315,554 | — | — |
| v47 | 2 | 412.65 | 1.149× | 2568.6 | 822.6 | 0.0 | 316,078 | — | — |
| channel-advice | 1 | 441.12 | 1.543× | 2878.3 | 993.5 | 0.0 | 227,859 | 341.2 | — |
| channel-advice | 2 | 416.08 | 1.137× | 2645.0 | 822.1 | 0.0 | 181,636 | 341.2 | 12.55 |
| channel-idle | 1 | 307.06 | 2.096× | 1923.8 | 380.9 | 0.0 | 181,956 | 341.2 | — |
| channel-idle | 2 | 298.83 | 1.651× | 1829.3 | 228.7 | 0.0 | 94,472 | 341.2 | 12.71 |
| channel-busy | 1 | 397.44 | 2.204× | 2641.2 | 1070.9 | 0.0 | 228,044 | 341.2 | — |
| channel-busy | 2 | 355.57 | 1.382× | 2159.9 | 686.2 | 0.0 | 181,630 | 341.3 | 12.26 |
| channel-next | 1 | 284.18 | 2.237× | 1851.0 | 401.6 | 0.0 | 182,067 | 341.2 | — |
| channel-next | 2 | 247.52 | 1.700× | 1475.5 | 170.5 | 0.0 | 94,538 | 341.3 | 11.66 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-advice | A | 1.783× | 1.630–1.935× | 5/6 | +408.45 | -133,536 | +0 | +0.0 |
| channel-advice | B | 1.723× | 1.592–1.854× | 6/6 | +392.68 | -132,973 | +0 | +0.0 |
| channel-advice | BOTH | 1.742× | 1.630–1.854× | 11/12 | +408.45 | -133,143 | +0 | +0.0 |
| channel-idle | A | 0.940× | 0.914–0.967× | 2/6 | -34.05 | -166 | +0 | +0.0 |
| channel-idle | B | 1.102× | 1.041–1.164× | 5/6 | +49.00 | +410 | +0 | +0.0 |
| channel-idle | BOTH | 1.033× | 1.025–1.041× | 7/12 | +17.16 | -84 | +0 | +0.0 |
| channel-busy | A | 1.524× | 1.383–1.664× | 6/6 | +281.00 | -133,449 | +0 | +0.0 |
| channel-busy | B | 1.309× | 1.212–1.407× | 6/6 | +179.42 | -132,605 | +0 | +0.0 |
| channel-busy | BOTH | 1.395× | 1.383–1.407× | 12/12 | +242.33 | -133,050 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-advice | channel-idle | channel-busy | channel-next |
|---|---:|---:|---:|---:|---:|---:|
| Distinct campaigns | 8.45 | 2.39 | 2.89 | 2.63 | 2.33 | 2.35 |
| Distinct original URLs | 126.16 | 121.69 | 79.83 | 71.08 | 76.40 | 62.17 |
| Original URL and search engine | 143.42 | 130.98 | 128.09 | 98.32 | 122.26 | 83.21 |
| Original URL starts with https:// | 29.49 | 7.67 | 26.42 | 7.55 | 26.25 | 7.08 |
| Distinct titles | 193.08 | 121.00 | 120.32 | 106.99 | 119.64 | 93.35 |

[Drivers](residentPilot48-drivers.sha256) · [Evidence](residentPilot48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [residentPilot48-a-load](residentPilot48-a-load.csv) | 384 | 483 | 1,302 | 8 | 45,972 | 48,639 | [Before](residentPilot48-a-load-start.txt) · [After](residentPilot48-a-load-end.txt) |
| [residentPilot48-b-load](residentPilot48-b-load.csv) | 166 | 0 | 1,096 | 6 | 41,863 | 40,583 | [Before](residentPilot48-b-load-start.txt) · [After](residentPilot48-b-load-end.txt) |
