# Reusing private record pages across changes of query

The Apple guest ran 5 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-idle`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 1.878× | 1.301× | 388.28 | 505.15 | +135.71 | 1.155× | 1/12 | 1.134× | +92.52 | 4/6 |
| A | channel-idle | 1.857× | 1.300× | 388.68 | 505.15 | +136.11 | 1.221× | 3/12 | 1.000× | +0.00 | 0/6 |
| A | channel-next | 2.527× | 1.850× | 273.00 | 505.15 | +20.42 | 1.837× | 5/12 | 1.397× | +223.43 | 5/6 |
| A | channel-lend | 2.212× | 1.296× | 389.91 | 505.15 | +137.34 | 1.703× | 1/12 | 1.317× | +243.02 | 4/6 |
| A | channel-pages | 2.311× | 1.822× | 277.30 | 505.15 | +24.73 | 1.591× | 5/12 | 1.546× | +272.03 | 5/6 |
| B | v47 | 1.832× | 1.354× | 352.38 | 477.15 | +113.81 | 1.273× | 3/12 | 0.880× | -112.30 | 2/6 |
| B | channel-idle | 1.462× | 1.414× | 337.36 | 477.15 | +98.78 | 1.318× | 2/12 | 1.000× | +0.00 | 0/6 |
| B | channel-next | 1.354× | 1.261× | 378.33 | 477.15 | +139.76 | 1.019× | 3/12 | 0.853× | -136.65 | 2/6 |
| B | channel-lend | 1.873× | 1.811× | 263.45 | 477.15 | +24.88 | 1.703× | 4/12 | 1.362× | +180.24 | 4/6 |
| B | channel-pages | 2.083× | 1.768× | 269.85 | 477.15 | +31.28 | 1.773× | 4/12 | 1.240× | +138.35 | 4/6 |
| Both | v47 | 1.819× | 1.299× | 359.94 | 467.72 | +126.08 | 1.155× | 4/24 | 0.949× | -53.47 | 6/12 |
| Both | channel-idle | 1.849× | 1.319× | 354.47 | 467.72 | +120.61 | 1.259× | 5/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-next | 2.133× | 1.407× | 332.40 | 467.72 | +98.54 | 1.641× | 8/24 | 1.096× | +60.32 | 7/12 |
| Both | channel-lend | 2.130× | 1.576× | 296.70 | 467.72 | +62.83 | 1.703× | 5/24 | 1.317× | +237.59 | 8/12 |
| Both | channel-pages | 2.342× | 1.712× | 273.16 | 467.72 | +39.29 | 1.726× | 9/24 | 1.321× | +185.82 | 9/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 698.84 | 1.000× | 4394.3 | 880.5 | 0.0 | 156,914 | 819.8 | — |
| duck | 2 | 455.39 | 1.000× | 2870.2 | 431.2 | 0.0 | 74,995 | 842.6 | — |
| v47 | 1 | 392.13 | 1.296× | 2319.2 | 771.1 | 0.0 | 315,652 | — | — |
| v47 | 2 | 382.60 | 1.126× | 2213.8 | 678.6 | 0.0 | 316,048 | — | — |
| channel-idle | 1 | 387.06 | 1.245× | 2493.0 | 707.6 | 0.0 | 181,798 | 341.2 | — |
| channel-idle | 2 | 350.73 | 1.259× | 2175.0 | 508.7 | 0.0 | 94,366 | 341.3 | 13.63 |
| channel-next | 1 | 332.91 | 2.231× | 2145.4 | 486.0 | 0.0 | 182,090 | 341.2 | — |
| channel-next | 2 | 337.17 | 1.550× | 2035.2 | 269.4 | 0.0 | 94,424 | 341.2 | 13.13 |
| channel-lend | 1 | 350.40 | 1.735× | 2427.5 | 755.8 | 0.0 | 184,283 | 341.3 | — |
| channel-lend | 2 | 288.65 | 1.628× | 1882.6 | 246.4 | 0.0 | 96,726 | 341.4 | 12.81 |
| channel-pages | 1 | 313.40 | 1.977× | 2224.7 | 634.6 | 0.0 | 186,725 | 341.6 | — |
| channel-pages | 2 | 275.71 | 1.674× | 1787.6 | 264.5 | 0.0 | 98,725 | 341.7 | 12.17 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-idle | A | 1.546× | 1.293–1.798× | 5/6 | +272.03 | +9,619 | +0 | +0.0 |
| channel-idle | B | 1.240× | 1.131–1.349× | 4/6 | +138.35 | +8,814 | +0 | +0.0 |
| channel-idle | BOTH | 1.321× | 1.293–1.349× | 9/12 | +185.82 | +9,364 | +0 | +0.0 |
| channel-next | A | 0.926× | 0.836–1.017× | 3/6 | -50.31 | +9,426 | +0 | +0.0 |
| channel-next | B | 1.317× | 1.280–1.354× | 6/6 | +194.98 | +8,637 | +0 | +0.0 |
| channel-next | BOTH | 1.205× | 1.182–1.229× | 9/12 | +180.96 | +8,964 | +0 | +0.0 |
| channel-lend | A | 1.359× | 1.060–1.659× | 5/6 | +243.93 | +3,788 | +0 | +0.0 |
| channel-lend | B | 1.047× | 0.954–1.141× | 3/6 | +49.20 | +4,205 | +0 | +0.0 |
| channel-lend | BOTH | 1.100× | 1.060–1.141× | 8/12 | +76.18 | +4,016 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-idle | channel-next | channel-lend | channel-pages |
|---|---:|---:|---:|---:|---:|---:|
| Distinct campaigns | 8.22 | 2.36 | 3.50 | 2.56 | 3.28 | 2.61 |
| Distinct original URLs | 123.79 | 106.19 | 83.30 | 81.58 | 76.06 | 61.31 |
| Original URL and search engine | 147.25 | 133.37 | 124.01 | 121.96 | 108.74 | 104.39 |
| Original URL starts with https:// | 29.84 | 7.54 | 8.72 | 8.90 | 7.86 | 7.45 |
| Distinct titles | 158.62 | 110.49 | 134.95 | 117.40 | 100.76 | 97.39 |

[Drivers](borrowPilot48-drivers.sha256) · [Evidence](borrowPilot48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [borrowPilot48-a-load](borrowPilot48-a-load.csv) | 1,385 | 748 | 1,889 | 8 | 47,539 | 50,354 | [Before](borrowPilot48-a-load-start.txt) · [After](borrowPilot48-a-load-end.txt) |
| [borrowPilot48-b-load](borrowPilot48-b-load.csv) | 446 | 53 | 825 | 6 | 44,711 | 43,345 | [Before](borrowPilot48-b-load-start.txt) · [After](borrowPilot48-b-load-end.txt) |
