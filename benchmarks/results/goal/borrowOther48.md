# Reusing private record pages across changes of query

The Apple guest ran 14 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-idle`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 1.884× | 1.654× | 745.10 | 1232.42 | +128.89 | 1.739× | 3/12 | 0.866× | -322.97 | 1/6 |
| A | channel-idle | 1.897× | 2.049× | 601.43 | 1232.42 | -14.78 | 2.128× | 7/12 | 1.000× | +0.00 | 0/6 |
| A | channel-next | 1.925× | 1.919× | 642.26 | 1232.42 | +26.05 | 2.035× | 8/12 | 0.864× | -181.63 | 2/6 |
| A | channel-lend | 2.008× | 2.154× | 572.28 | 1232.42 | -43.93 | 2.045× | 6/12 | 1.074× | +77.23 | 3/6 |
| A | channel-pages | 1.973× | 2.026× | 608.44 | 1232.42 | -7.77 | 1.904× | 4/12 | 0.970× | -35.99 | 2/6 |
| B | v47 | 2.220× | 2.095× | 649.06 | 1359.89 | -30.88 | 2.217× | 7/12 | 0.923× | -106.28 | 2/6 |
| B | channel-idle | 2.200× | 2.267× | 599.85 | 1359.89 | -80.09 | 2.222× | 7/12 | 1.000× | +0.00 | 0/6 |
| B | channel-next | 2.247× | 2.366× | 574.65 | 1359.89 | -105.29 | 2.330× | 9/12 | 1.055× | +61.73 | 4/6 |
| B | channel-lend | 2.336× | 2.459× | 553.05 | 1359.89 | -126.89 | 2.312× | 10/12 | 1.118× | +124.47 | 5/6 |
| B | channel-pages | 2.153× | 2.267× | 599.78 | 1359.89 | -80.17 | 2.049× | 6/12 | 0.863× | -223.46 | 1/6 |
| Both | v47 | 1.989× | 1.926× | 675.51 | 1300.99 | +25.02 | 1.887× | 10/24 | 0.876× | -174.08 | 3/12 |
| Both | channel-idle | 2.049× | 2.199× | 591.60 | 1300.99 | -58.89 | 2.186× | 14/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-next | 2.100× | 2.184× | 595.82 | 1300.99 | -54.68 | 2.130× | 17/24 | 0.994× | -10.77 | 6/12 |
| Both | channel-lend | 2.196× | 2.336× | 556.81 | 1300.99 | -93.68 | 2.206× | 16/24 | 1.118× | +124.47 | 8/12 |
| Both | channel-pages | 2.117× | 2.198× | 592.03 | 1300.99 | -58.47 | 1.972× | 10/24 | 0.913× | -119.67 | 3/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 1542.48 | 1.000× | 10496.4 | 1893.1 | 0.0 | 291,992 | 1091.6 | — |
| duck | 2 | 1298.28 | 1.000× | 8473.6 | 1381.8 | 0.0 | 211,742 | 1126.6 | — |
| v47 | 1 | 770.50 | 2.143× | 4886.1 | 1409.3 | 0.0 | 549,800 | — | — |
| v47 | 2 | 687.04 | 1.887× | 4212.6 | 1175.7 | 0.0 | 549,766 | — | — |
| channel-idle | 1 | 651.16 | 2.186× | 4126.7 | 877.5 | 0.0 | 368,017 | 341.2 | — |
| channel-idle | 2 | 594.80 | 1.965× | 3695.4 | 583.4 | 0.0 | 280,228 | 341.3 | 13.25 |
| channel-next | 1 | 618.30 | 2.320× | 3957.4 | 747.6 | 0.0 | 355,143 | 341.2 | — |
| channel-next | 2 | 599.09 | 2.094× | 3730.0 | 697.4 | 0.0 | 267,522 | 341.3 | 13.33 |
| channel-lend | 1 | 582.99 | 2.463× | 3786.3 | 694.1 | 0.0 | 357,348 | 341.4 | — |
| channel-lend | 2 | 584.11 | 2.101× | 3748.7 | 554.0 | 0.0 | 269,358 | 341.4 | 13.40 |
| channel-pages | 1 | 688.76 | 1.972× | 4630.1 | 926.6 | 0.0 | 360,019 | 341.5 | — |
| channel-pages | 2 | 620.98 | 1.921× | 4065.6 | 680.9 | 0.0 | 271,888 | 341.6 | 14.27 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-idle | A | 0.970× | 0.944–0.996× | 2/6 | -35.99 | -17,536 | +0 | +0.0 |
| channel-idle | B | 0.863× | 0.830–0.896× | 1/6 | -223.46 | -15,358 | +0 | +0.0 |
| channel-idle | BOTH | 0.913× | 0.896–0.931× | 3/12 | -119.67 | -16,366 | +0 | +0.0 |
| channel-next | A | 1.044× | 1.002–1.087× | 4/6 | +53.17 | +9,602 | +0 | +0.0 |
| channel-next | B | 0.819× | 0.812–0.826× | 1/6 | -289.99 | +9,318 | +0 | +0.0 |
| channel-next | BOTH | 0.908× | 0.857–0.959× | 5/12 | -127.78 | +9,318 | +0 | +0.0 |
| channel-lend | A | 1.078× | 1.017–1.139× | 4/6 | +83.84 | +2,362 | +0 | +0.0 |
| channel-lend | B | 0.828× | 0.802–0.855× | 2/6 | -241.17 | +5,928 | +0 | +0.0 |
| channel-lend | BOTH | 0.931× | 0.855–1.007× | 6/12 | -91.70 | +4,248 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-idle | channel-next | channel-lend | channel-pages |
|---|---:|---:|---:|---:|---:|---:|
| Users by OS | 46.86 | 23.65 | 24.70 | 25.01 | 22.99 | 25.10 |
| Users by agent | 47.82 | 20.80 | 21.71 | 20.73 | 20.00 | 23.01 |
| Users by language | 57.45 | 23.31 | 23.26 | 22.09 | 21.89 | 22.96 |
| Users by campaign source | 15.51 | 9.34 | 11.37 | 10.27 | 9.91 | 10.88 |
| Top titles by users | 405.98 | 172.61 | 142.74 | 144.49 | 136.62 | 151.98 |
| Country and OS | 26.60 | 21.34 | 21.93 | 22.77 | 23.13 | 23.63 |
| Minor version and OS | 27.13 | 28.87 | 25.94 | 28.01 | 27.26 | 27.00 |
| Original URL and search engine | 144.45 | 115.34 | 95.45 | 97.56 | 92.09 | 95.85 |
| Distinct original URLs | 117.57 | 94.22 | 68.97 | 68.05 | 57.24 | 57.29 |
| Distinct titles | 187.26 | 106.80 | 98.57 | 98.57 | 87.20 | 91.99 |
| Distinct campaigns | 8.42 | 2.29 | 2.17 | 2.23 | 2.03 | 2.11 |
| Distinct client addresses | 39.98 | 12.29 | 12.69 | 12.21 | 12.10 | 12.01 |
| Referer contains www. | 134.02 | 37.16 | 34.68 | 36.17 | 37.20 | 40.26 |
| Original URL starts with https:// | 41.94 | 7.46 | 7.43 | 7.65 | 7.17 | 7.96 |

[Drivers](borrowOther48-drivers.sha256) · [Evidence](borrowOther48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [borrowOther48-a-load](borrowOther48-a-load.csv) | 450 | 396 | 2,084 | 14 | 82,348 | 83,607 | [Before](borrowOther48-a-load-start.txt) · [After](borrowOther48-a-load-end.txt) |
| [borrowOther48-b-load](borrowOther48-b-load.csv) | 525 | 420 | 1,956 | 12 | 63,443 | 62,273 | [Before](borrowOther48-b-load-start.txt) · [After](borrowOther48-b-load-end.txt) |
