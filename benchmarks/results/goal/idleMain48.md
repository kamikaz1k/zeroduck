# Reusing private record pages across changes of query

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 3.050× | 2.408× | 4476.75 | 10781.99 | -914.25 | 2.546× | 8/12 | 1.200× | +2754.77 | 5/6 |
| A | channel-hard | 2.645× | 2.171× | 4967.12 | 10781.99 | -423.87 | 2.382× | 8/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 2.115× | 2.196× | 4909.32 | 10781.99 | -481.67 | 2.002× | 6/12 | 0.804× | -2471.05 | 2/6 |
| A | channel-advice | 2.292× | 2.179× | 4948.04 | 10781.99 | -442.95 | 2.587× | 9/12 | 1.081× | +287.48 | 3/6 |
| A | channel-idle | 2.996× | 2.445× | 4410.13 | 10781.99 | -980.86 | 2.662× | 10/12 | 1.195× | +2123.25 | 5/6 |
| B | v47 | 3.326× | 2.619× | 4612.39 | 12080.64 | -1427.93 | 3.077× | 7/12 | 1.344× | +3002.79 | 3/6 |
| B | channel-hard | 2.758× | 2.574× | 4693.73 | 12080.64 | -1346.59 | 2.662× | 9/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.821× | 2.840× | 4253.19 | 12080.64 | -1787.13 | 2.560× | 11/12 | 1.274× | +2336.72 | 3/6 |
| B | channel-advice | 1.612× | 2.411× | 5011.05 | 12080.64 | -1029.27 | 2.304× | 8/12 | 0.854× | -1662.84 | 1/6 |
| B | channel-idle | 3.293× | 3.056× | 3952.59 | 12080.64 | -2087.73 | 2.614× | 9/12 | 1.221× | +1646.64 | 5/6 |
| Both | v47 | 3.124× | 2.461× | 4438.93 | 10922.87 | -1022.51 | 2.825× | 15/24 | 1.200× | +2754.77 | 8/12 |
| Both | channel-hard | 2.757× | 2.383× | 4584.37 | 10922.87 | -877.07 | 2.428× | 17/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.823× | 2.392× | 4566.83 | 10922.87 | -894.60 | 2.523× | 17/24 | 0.864× | -1739.41 | 5/12 |
| Both | channel-advice | 1.723× | 2.294× | 4762.00 | 10922.87 | -699.43 | 2.461× | 17/24 | 0.876× | -1662.84 | 4/12 |
| Both | channel-idle | 3.063× | 2.547× | 4287.92 | 10922.87 | -1173.52 | 2.661× | 19/24 | 1.195× | +2119.47 | 10/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 13824.34 | 1.000× | 103960.2 | 33376.1 | 3518.0 | 1,208,690 | 1718.3 | — |
| duck | 2 | 12483.93 | 1.000× | 93117.7 | 30915.5 | 2749.9 | 1,211,154 | 1741.5 | — |
| v47 | 1 | 5583.47 | 2.494× | 35357.4 | 8163.4 | 1563.1 | 1,329,306 | — | — |
| v47 | 2 | 5350.76 | 3.057× | 35590.8 | 7139.5 | 1352.7 | 1,328,890 | — | — |
| channel-hard | 1 | 5744.26 | 2.194× | 36660.5 | 8967.3 | 1806.2 | 1,324,294 | 0.1 | — |
| channel-hard | 2 | 5571.70 | 2.662× | 32812.3 | 7981.0 | 1316.8 | 1,323,522 | 0.1 | 0.43 |
| channel-keys | 1 | 6505.45 | 2.290× | 38712.6 | 9201.6 | 1838.2 | 1,065,038 | 510.5 | — |
| channel-keys | 2 | 4704.06 | 2.555× | 26784.5 | 6503.9 | 1774.2 | 1,063,182 | 510.5 | 17.38 |
| channel-advice | 1 | 5500.43 | 2.576× | 34728.9 | 7437.0 | 2218.3 | 1,065,558 | 510.4 | — |
| channel-advice | 2 | 5988.92 | 2.347× | 32577.4 | 8764.8 | 2267.1 | 1,063,534 | 510.5 | 18.73 |
| channel-idle | 1 | 3926.13 | 2.708× | 22367.2 | 4798.0 | 2361.0 | 937,894 | 510.5 | — |
| channel-idle | 2 | 5241.76 | 2.414× | 32427.7 | 6034.0 | 1835.6 | 802,440 | 510.5 | 18.17 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.195× | 1.167–1.224× | 5/6 | +2123.25 | -914,727 | +7,682 | +402.1 |
| channel-hard | B | 1.221× | 1.111–1.332× | 5/6 | +1646.64 | -912,734 | +475 | +138.0 |
| channel-hard | BOTH | 1.195× | 1.167–1.224× | 10/12 | +2119.47 | -913,684 | +4,060 | +274.4 |
| channel-keys | A | 1.241× | 1.155–1.328× | 4/6 | +2106.82 | -393,106 | +2,390 | +28.0 |
| channel-keys | B | 1.371× | 1.311–1.432× | 4/6 | +3225.48 | -391,642 | -394 | -309.4 |
| channel-keys | BOTH | 1.319× | 1.311–1.328× | 8/12 | +2902.35 | -392,332 | -394 | -40.8 |
| channel-advice | A | 1.073× | 0.973–1.174× | 3/6 | +683.11 | -393,280 | +4,782 | -490.0 |
| channel-advice | B | 1.195× | 1.125–1.265× | 5/6 | +1398.72 | -391,768 | -1,096 | -755.6 |
| channel-advice | BOTH | 1.149× | 1.125–1.174× | 8/12 | +1320.61 | -392,204 | +247 | -508.7 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-keys | channel-advice | channel-idle |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 112.09 | 46.86 | 42.44 | 76.31 | 83.73 | 49.52 |
| Hits regions | 18.85 | 8.42 | 8.78 | 34.16 | 38.28 | 8.36 |
| SF10 lineitem | 316.30 | 135.36 | 128.30 | 189.20 | 219.55 | 142.64 |
| Q2 count | 53.33 | 5.16 | 7.87 | 31.35 | 31.93 | 6.46 |
| Q8 grouped count | 53.88 | 4.44 | 7.72 | 32.70 | 32.86 | 5.16 |
| URL nonempty | 181.44 | 30.20 | 36.96 | 57.59 | 81.50 | 36.78 |
| Title nonempty | 225.16 | 75.27 | 101.57 | 148.61 | 159.37 | 73.95 |
| Model nonempty | 7.43 | 1.78 | 4.18 | 30.63 | 29.76 | 1.69 |
| Q37 URL ranking | 86.98 | 35.43 | 47.11 | 50.06 | 47.60 | 41.95 |
| Q38 Title ranking | 49.05 | 16.04 | 17.21 | 20.19 | 20.52 | 16.86 |
| Q5 distinct users | 542.87 | 179.15 | 224.84 | 239.74 | 254.90 | 183.30 |
| Q6 distinct phrases | 854.87 | 342.62 | 356.67 | 353.84 | 337.58 | 319.60 |
| Q13 phrase ranking | 869.35 | 370.35 | 482.39 | 391.97 | 337.79 | 359.85 |
| Q21 URL contains | 3500.30 | 1257.02 | 1294.80 | 1276.05 | 1425.45 | 1469.92 |
| Q9 distinct users by region | 878.04 | 445.44 | 414.46 | 419.96 | 431.98 | 472.07 |
| Q11 distinct users by model | 216.45 | 99.22 | 78.86 | 80.12 | 75.39 | 75.92 |
| Q14 distinct users by phrase | 1877.58 | 829.02 | 655.44 | 592.75 | 601.06 | 526.75 |
| Q15 engine and phrase ranking | 1078.89 | 557.14 | 674.77 | 541.58 | 552.74 | 497.15 |

[Drivers](idleMain48-drivers.sha256) · [Evidence](idleMain48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [idleMain48-a-load](idleMain48-a-load.csv) | 5,936 | 5,906 | 86,193 | 137 | 904,381 | 891,643 | [Before](idleMain48-a-load-start.txt) · [After](idleMain48-a-load-end.txt) |
| [idleMain48-b-load](idleMain48-b-load.csv) | 10,564 | 10,472 | 49,250 | 134 | 964,721 | 954,400 | [Before](idleMain48-b-load-start.txt) · [After](idleMain48-b-load-end.txt) |
