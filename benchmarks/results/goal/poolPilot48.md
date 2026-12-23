# Reusing private decoder pages across changes of query

The Apple guest ran 5 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
All four discard key records. Three reserve up to eight scratch mappings on startup. Reset discards every used page. Brief keeps at most 24 MiB and pool keeps at most 96 MiB. See the [residency bounds](areas48.md).

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.141× | 1.363× | 298.21 | 406.49 | +94.97 | 1.280× | 3/12 | 1.011× | +6.19 | 4/6 |
| A | channel-hard | 1.839× | 1.251× | 325.00 | 406.49 | +121.75 | 1.199× | 1/12 | 1.000× | +0.00 | 0/6 |
| A | channel-reset | 1.950× | 1.414× | 287.52 | 406.49 | +84.27 | 1.382× | 1/12 | 1.013× | +8.82 | 4/6 |
| A | channel-brief | 1.801× | 1.332× | 305.26 | 406.49 | +102.01 | 1.286× | 2/12 | 1.004× | -1.10 | 3/6 |
| A | channel-pool | 2.070× | 1.446× | 281.16 | 406.49 | +77.92 | 1.393× | 2/12 | 1.052× | +27.99 | 3/6 |
| B | v47 | 2.057× | 1.456× | 270.12 | 393.22 | +73.52 | 1.417× | 1/12 | 1.014× | +7.62 | 3/6 |
| B | channel-hard | 2.030× | 1.454× | 270.45 | 393.22 | +73.84 | 1.424× | 1/12 | 1.000× | +0.00 | 0/6 |
| B | channel-reset | 1.880× | 1.359× | 289.33 | 393.22 | +92.72 | 1.391× | 0/12 | 0.893× | -65.16 | 2/6 |
| B | channel-brief | 1.818× | 1.364× | 288.28 | 393.22 | +91.67 | 1.263× | 0/12 | 0.926× | -44.25 | 1/6 |
| B | channel-pool | 1.888× | 1.462× | 268.93 | 393.22 | +72.32 | 1.396× | 0/12 | 0.980× | -12.68 | 3/6 |
| Both | v47 | 2.043× | 1.426× | 277.59 | 395.83 | +79.67 | 1.370× | 4/24 | 1.011× | +6.19 | 7/12 |
| Both | channel-hard | 1.905× | 1.419× | 278.88 | 395.83 | +80.96 | 1.288× | 2/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-reset | 1.915× | 1.389× | 284.98 | 395.83 | +87.07 | 1.391× | 1/24 | 1.001× | +0.85 | 6/12 |
| Both | channel-brief | 1.816× | 1.339× | 295.64 | 395.83 | +97.73 | 1.284× | 2/24 | 0.965× | -23.02 | 4/12 |
| Both | channel-pool | 1.989× | 1.450× | 272.99 | 395.83 | +75.08 | 1.393× | 2/24 | 1.017× | +8.92 | 6/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 438.16 | 1.000× | 2790.4 | 482.9 | 0.0 | 139,463 | 881.2 | — |
| duck | 2 | 395.61 | 1.000× | 2588.7 | 290.3 | 0.0 | 58,135 | 915.3 | — |
| v47 | 1 | 294.49 | 1.357× | 1769.3 | 502.7 | 0.0 | 316,114 | — | — |
| v47 | 2 | 270.67 | 1.391× | 1588.1 | 432.3 | 0.0 | 316,252 | — | — |
| channel-hard | 1 | 303.34 | 1.343× | 1772.7 | 437.2 | 0.0 | 315,304 | 0.1 | — |
| channel-hard | 2 | 280.89 | 1.260× | 1663.7 | 405.7 | 0.0 | 315,344 | 0.1 | 0.24 |
| channel-reset | 1 | 314.95 | 1.411× | 1930.0 | 536.8 | 0.0 | 315,291 | 0.1 | — |
| channel-reset | 2 | 283.85 | 1.324× | 1649.4 | 454.8 | 0.0 | 315,144 | 0.1 | 0.29 |
| channel-brief | 1 | 307.09 | 1.240× | 1752.7 | 518.1 | 0.0 | 307,179 | 24.1 | — |
| channel-brief | 2 | 303.59 | 1.309× | 1810.8 | 488.5 | 0.0 | 300,762 | 24.1 | 1.20 |
| channel-pool | 1 | 269.13 | 1.575× | 1620.6 | 421.1 | 0.0 | 305,780 | 44.7 | — |
| channel-pool | 2 | 280.05 | 1.349× | 1704.2 | 423.5 | 0.0 | 294,860 | 47.6 | 2.06 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.052× | 0.992–1.111× | 3/6 | +27.99 | -30,156 | +0 | +0.0 |
| channel-hard | B | 0.980× | 0.918–1.041× | 3/6 | -12.68 | -30,144 | +0 | +0.0 |
| channel-hard | BOTH | 1.017× | 0.992–1.041× | 6/12 | +8.92 | -30,154 | +0 | +0.0 |
| channel-reset | A | 1.025× | 1.000–1.049× | 4/6 | +27.77 | -30,091 | +0 | +0.0 |
| channel-reset | B | 1.046× | 1.022–1.070× | 4/6 | +26.03 | -29,878 | +0 | +0.0 |
| channel-reset | BOTH | 1.035× | 1.022–1.049× | 8/12 | +26.03 | -30,024 | +0 | +0.0 |
| channel-brief | A | 1.065× | 1.057–1.074× | 5/6 | +36.02 | -7,689 | +0 | +0.0 |
| channel-brief | B | 1.030× | 0.960–1.101× | 3/6 | +13.80 | -7,119 | +0 | +0.0 |
| channel-brief | BOTH | 1.065× | 1.057–1.074× | 8/12 | +36.02 | -7,228 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-reset | channel-brief | channel-pool |
|---|---:|---:|---:|---:|---:|---:|
| Distinct campaigns | 7.11 | 2.00 | 2.05 | 2.08 | 2.18 | 2.11 |
| Distinct original URLs | 105.39 | 81.33 | 77.86 | 79.45 | 79.07 | 79.30 |
| Original URL and search engine | 111.63 | 102.03 | 104.39 | 104.42 | 109.81 | 98.19 |
| Original URL starts with https:// | 26.52 | 5.62 | 6.92 | 7.89 | 8.46 | 6.81 |
| Distinct titles | 145.18 | 86.61 | 87.65 | 91.15 | 96.13 | 86.59 |

[Drivers](poolPilot48-drivers.sha256) · [Evidence](poolPilot48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [poolPilot48-a-load](poolPilot48-a-load.csv) | 343 | 415 | 1,157 | 5 | 29,337 | 29,233 | [Before](poolPilot48-a-load-start.txt) · [After](poolPilot48-a-load-end.txt) |
| [poolPilot48-b-load](poolPilot48-b-load.csv) | 86 | 0 | 515 | 4 | 10,265 | 10,070 | [Before](poolPilot48-b-load-start.txt) · [After](poolPilot48-b-load-end.txt) |
