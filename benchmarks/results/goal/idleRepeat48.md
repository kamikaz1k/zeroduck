# Reusing private record pages across changes of query

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.248× | 1.919× | 6294.86 | 12078.98 | +255.38 | 1.958× | 6/12 | 0.882× | -1886.72 | 2/6 |
| A | channel-hard | 2.260× | 1.930× | 6257.57 | 12078.98 | +218.08 | 1.895× | 6/12 | 1.000× | +0.00 | 0/6 |
| A | channel-keys | 1.963× | 1.826× | 6616.12 | 12078.98 | +576.64 | 1.696× | 5/12 | 0.875× | -2119.05 | 3/6 |
| A | channel-advice | 2.000× | 1.638× | 7373.34 | 12078.98 | +1333.86 | 1.563× | 4/12 | 0.796× | -3747.32 | 2/6 |
| A | channel-idle | 3.019× | 2.854× | 4233.00 | 12078.98 | -1806.49 | 3.160× | 11/12 | 1.553× | +4767.40 | 5/6 |
| B | v47 | 3.111× | 2.611× | 4340.48 | 11332.11 | -1325.58 | 2.633× | 8/12 | 1.045× | +533.18 | 3/6 |
| B | channel-hard | 2.829× | 2.474× | 4581.32 | 11332.11 | -1084.74 | 2.792× | 8/12 | 1.000× | +0.00 | 0/6 |
| B | channel-keys | 1.862× | 2.330× | 4862.61 | 11332.11 | -803.45 | 2.541× | 8/12 | 0.931× | -723.16 | 1/6 |
| B | channel-advice | 1.662× | 2.208× | 5131.74 | 11332.11 | -534.31 | 2.229× | 7/12 | 0.856× | -1979.70 | 2/6 |
| B | channel-idle | 2.616× | 2.148× | 5275.86 | 11332.11 | -390.20 | 2.371× | 9/12 | 0.876× | -1358.81 | 2/6 |
| Both | v47 | 2.653× | 2.292× | 5184.96 | 11885.91 | -757.99 | 2.116× | 14/24 | 0.978× | -324.92 | 5/12 |
| Both | channel-hard | 2.524× | 2.268× | 5240.26 | 11885.91 | -702.70 | 2.449× | 14/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-keys | 1.717× | 2.145× | 5540.03 | 11885.91 | -402.92 | 2.145× | 13/24 | 0.931× | -723.16 | 4/12 |
| Both | channel-advice | 1.681× | 2.019× | 5888.25 | 11885.91 | -54.70 | 1.689× | 11/24 | 0.836× | -2387.43 | 4/12 |
| Both | channel-idle | 2.869× | 2.589× | 4590.59 | 11885.91 | -1352.36 | 2.485× | 20/24 | 1.206× | +2295.46 | 7/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 13597.06 | 1.000× | 100074.6 | 32759.7 | 3107.6 | 1,200,340 | 1688.7 | — |
| duck | 2 | 15091.58 | 1.000× | 111062.7 | 34906.6 | 3008.8 | 1,268,272 | 1634.3 | — |
| v47 | 1 | 5720.71 | 2.071× | 37254.2 | 10324.0 | 1513.4 | 1,329,152 | — | — |
| v47 | 2 | 6410.97 | 2.178× | 41629.6 | 11820.2 | 1258.8 | 1,328,421 | — | — |
| channel-hard | 1 | 6345.00 | 2.036× | 40572.8 | 9748.2 | 1314.1 | 1,324,546 | 0.1 | — |
| channel-hard | 2 | 6840.47 | 2.739× | 42964.2 | 9786.7 | 1376.7 | 1,322,644 | 0.1 | 0.53 |
| channel-keys | 1 | 6561.65 | 1.772× | 38610.2 | 11257.8 | 2209.5 | 1,064,590 | 510.5 | — |
| channel-keys | 2 | 6313.65 | 2.708× | 39342.1 | 9836.8 | 1593.6 | 1,063,192 | 510.5 | 19.69 |
| channel-advice | 1 | 6167.09 | 2.249× | 39094.5 | 9772.6 | 1702.2 | 1,064,620 | 510.5 | — |
| channel-advice | 2 | 9676.53 | 1.509× | 61471.6 | 16913.8 | 1571.1 | 1,061,914 | 510.5 | 19.40 |
| channel-idle | 1 | 5034.27 | 2.581× | 30344.4 | 7028.3 | 1762.9 | 934,007 | 510.4 | — |
| channel-idle | 2 | 6116.10 | 2.317× | 41122.5 | 7402.0 | 1702.8 | 801,964 | 510.5 | 20.52 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.553× | 1.463–1.642× | 5/6 | +4767.40 | -913,863 | +17,184 | +1,424.9 |
| channel-hard | B | 0.876× | 0.858–0.893× | 2/6 | -1358.81 | -912,591 | -1,075 | +458.2 |
| channel-hard | BOTH | 1.206× | 1.206–1.206× | 7/12 | +2295.46 | -913,286 | +2,548 | +627.7 |
| channel-keys | A | 1.797× | 1.129–2.466× | 4/6 | +6981.76 | -391,148 | -1,704 | -431.5 |
| channel-keys | B | 1.032× | 1.027–1.036× | 4/6 | +336.92 | -392,864 | +28 | -356.2 |
| channel-keys | BOTH | 1.073× | 1.036–1.111× | 8/12 | +818.06 | -391,635 | -252 | -414.0 |
| channel-advice | A | 1.700× | 1.561–1.839× | 5/6 | +6675.44 | -392,822 | +14,360 | +621.9 |
| channel-advice | B | 1.055× | 1.032–1.078× | 4/6 | +558.20 | -391,972 | +40 | -332.2 |
| channel-advice | BOTH | 1.224× | 1.106–1.341× | 9/12 | +3199.96 | -392,566 | +894 | -159.5 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-keys | channel-advice | channel-idle |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 141.54 | 59.06 | 54.22 | 79.64 | 77.24 | 66.07 |
| Hits regions | 23.50 | 9.11 | 11.65 | 39.28 | 42.94 | 9.45 |
| SF10 lineitem | 341.52 | 154.09 | 206.89 | 199.17 | 214.52 | 157.86 |
| Q2 count | 56.30 | 7.54 | 9.48 | 36.41 | 38.93 | 6.76 |
| Q8 grouped count | 52.04 | 5.77 | 7.97 | 35.12 | 38.79 | 5.71 |
| URL nonempty | 178.41 | 68.67 | 76.15 | 92.94 | 91.03 | 47.47 |
| Title nonempty | 307.96 | 136.01 | 129.86 | 138.54 | 149.26 | 125.86 |
| Model nonempty | 11.68 | 2.34 | 4.45 | 34.44 | 34.92 | 1.76 |
| Q37 URL ranking | 124.81 | 46.26 | 45.37 | 45.85 | 43.93 | 42.48 |
| Q38 Title ranking | 56.33 | 21.70 | 18.99 | 20.09 | 22.65 | 20.17 |
| Q5 distinct users | 598.44 | 272.81 | 249.79 | 252.75 | 280.20 | 195.41 |
| Q6 distinct phrases | 858.73 | 533.69 | 503.61 | 388.72 | 397.76 | 320.67 |
| Q13 phrase ranking | 1036.46 | 429.85 | 437.07 | 503.76 | 406.27 | 345.18 |
| Q21 URL contains | 4077.70 | 1271.36 | 1460.38 | 1743.06 | 1654.80 | 1405.73 |
| Q9 distinct users by region | 852.90 | 493.14 | 440.01 | 510.47 | 786.94 | 514.19 |
| Q11 distinct users by model | 232.78 | 128.97 | 99.08 | 84.30 | 84.46 | 100.78 |
| Q14 distinct users by phrase | 1701.08 | 926.74 | 858.86 | 741.87 | 997.77 | 667.47 |
| Q15 engine and phrase ranking | 1233.73 | 617.84 | 626.41 | 593.63 | 525.86 | 557.59 |

[Drivers](idleRepeat48-drivers.sha256) · [Evidence](idleRepeat48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [idleRepeat48-a-load](idleRepeat48-a-load.csv) | 16,298 | 16,305 | 97,838 | 121 | 1,056,550 | 1,046,056 | [Before](idleRepeat48-a-load-start.txt) · [After](idleRepeat48-a-load-end.txt) |
| [idleRepeat48-b-load](idleRepeat48-b-load.csv) | 9,146 | 8,624 | 37,677 | 94 | 780,939 | 773,874 | [Before](idleRepeat48-b-load-start.txt) · [After](idleRepeat48-b-load-end.txt) |
