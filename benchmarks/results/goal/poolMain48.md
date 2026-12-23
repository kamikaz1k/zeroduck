# Reusing private decoder pages across changes of query

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
All four discard key records. Three reserve up to eight scratch mappings on startup. Reset discards every used page. Brief keeps at most 24 MiB and pool keeps at most 96 MiB. See the [residency bounds](areas48.md).

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.701× | 1.903× | 4521.29 | 8601.83 | +220.37 | 1.888× | 6/12 | 1.014× | +133.18 | 3/6 |
| A | channel-hard | 2.722× | 2.137× | 4025.51 | 8601.83 | -275.40 | 2.032× | 6/12 | 1.000× | +0.00 | 0/6 |
| A | channel-reset | 2.419× | 2.221× | 3872.67 | 8601.83 | -428.25 | 2.138× | 7/12 | 1.058× | +475.56 | 4/6 |
| A | channel-brief | 2.316× | 1.933× | 4448.91 | 8601.83 | +148.00 | 1.921× | 6/12 | 0.983× | -125.30 | 3/6 |
| A | channel-pool | 2.177× | 2.052× | 4192.57 | 8601.83 | -108.34 | 1.918× | 6/12 | 1.045× | +161.21 | 3/6 |
| B | v47 | 2.714× | 1.998× | 4067.29 | 8127.75 | +3.42 | 2.346× | 7/12 | 0.880× | -1100.37 | 2/6 |
| B | channel-hard | 2.370× | 2.280× | 3564.88 | 8127.75 | -499.00 | 2.484× | 9/12 | 1.000× | +0.00 | 0/6 |
| B | channel-reset | 2.752× | 2.475× | 3283.66 | 8127.75 | -780.22 | 2.702× | 11/12 | 1.161× | +1091.90 | 5/6 |
| B | channel-brief | 2.429× | 2.198× | 3697.43 | 8127.75 | -366.45 | 2.698× | 7/12 | 0.893× | -962.44 | 3/6 |
| B | channel-pool | 2.090× | 2.119× | 3835.63 | 8127.75 | -228.25 | 2.339× | 8/12 | 1.086× | +691.92 | 4/6 |
| Both | v47 | 2.729× | 2.028× | 4151.94 | 8418.20 | -57.16 | 2.072× | 13/24 | 0.953× | -425.97 | 5/12 |
| Both | channel-hard | 2.495× | 2.274× | 3702.01 | 8418.20 | -507.08 | 2.313× | 15/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-reset | 2.574× | 2.371× | 3549.92 | 8418.20 | -659.18 | 2.390× | 18/24 | 1.085× | +762.67 | 9/12 |
| Both | channel-brief | 2.347× | 2.129× | 3953.57 | 8418.20 | -255.53 | 2.145× | 13/24 | 0.959× | -344.83 | 6/12 |
| Both | channel-pool | 2.200× | 2.154× | 3908.83 | 8418.20 | -300.27 | 2.222× | 14/24 | 1.086× | +691.92 | 7/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 9716.61 | 1.000× | 71721.8 | 20977.5 | 3389.4 | 1,167,061 | 1702.8 | — |
| duck | 2 | 9051.70 | 1.000× | 65713.5 | 17998.4 | 2694.3 | 1,164,862 | 1658.4 | — |
| v47 | 1 | 4991.58 | 2.281× | 30549.6 | 6118.0 | 1579.1 | 1,328,547 | — | — |
| v47 | 2 | 4612.59 | 1.888× | 27993.3 | 6219.8 | 1531.4 | 1,328,513 | — | — |
| channel-hard | 1 | 3892.69 | 2.857× | 23848.0 | 4921.6 | 1605.0 | 1,323,158 | 0.1 | — |
| channel-hard | 2 | 4554.73 | 2.010× | 29243.4 | 6738.2 | 1603.1 | 1,321,890 | 0.1 | 0.39 |
| channel-reset | 1 | 3950.55 | 2.411× | 25493.4 | 6122.7 | 1457.1 | 1,323,798 | 0.1 | — |
| channel-reset | 2 | 3582.28 | 2.325× | 22043.1 | 4255.4 | 1517.5 | 1,323,196 | 0.1 | 0.52 |
| channel-brief | 1 | 5111.18 | 2.496× | 26333.1 | 5984.8 | 1845.9 | 1,288,448 | 24.1 | — |
| channel-brief | 2 | 4227.48 | 1.980× | 25666.1 | 5870.9 | 1618.5 | 1,281,646 | 24.1 | 1.40 |
| channel-pool | 1 | 4523.42 | 2.007× | 29095.6 | 7508.4 | 1743.8 | 1,272,235 | 48.8 | — |
| channel-pool | 2 | 3956.05 | 2.339× | 23534.3 | 4838.8 | 1615.8 | 1,256,359 | 48.9 | 2.71 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.045× | 0.815–1.275× | 3/6 | +161.21 | -120,422 | +450 | +238.5 |
| channel-hard | B | 1.086× | 1.056–1.115× | 4/6 | +691.92 | -120,146 | +1,030 | -21.8 |
| channel-hard | BOTH | 1.086× | 1.056–1.115× | 7/12 | +691.92 | -120,405 | +495 | +236.7 |
| channel-reset | A | 0.868× | 0.816–0.921× | 2/6 | -1440.23 | -120,979 | +2,072 | +92.2 |
| channel-reset | B | 0.757× | 0.756–0.758× | 1/6 | -2134.75 | -121,476 | +156 | -108.4 |
| channel-reset | BOTH | 0.787× | 0.758–0.816× | 3/12 | -2034.88 | -121,476 | +722 | +71.8 |
| channel-brief | A | 1.276× | 1.211–1.340× | 4/6 | +2451.07 | -44,676 | -1,827 | +141.9 |
| channel-brief | B | 0.928× | 0.668–1.187× | 3/6 | -1035.85 | -44,138 | -172 | -77.9 |
| channel-brief | BOTH | 1.199× | 1.187–1.211× | 7/12 | +1693.75 | -44,612 | -172 | -7.4 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-reset | channel-brief | channel-pool |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 109.48 | 41.61 | 49.79 | 58.78 | 55.32 | 80.82 |
| Hits regions | 16.41 | 7.96 | 9.71 | 10.74 | 12.03 | 13.96 |
| SF10 lineitem | 382.58 | 127.10 | 115.94 | 118.62 | 142.17 | 152.26 |
| Q2 count | 60.18 | 5.76 | 7.75 | 8.31 | 8.56 | 9.43 |
| Q8 grouped count | 56.77 | 4.01 | 7.53 | 7.53 | 7.73 | 9.50 |
| URL nonempty | 133.62 | 53.51 | 53.05 | 55.45 | 92.66 | 81.22 |
| Title nonempty | 192.49 | 82.77 | 82.48 | 84.62 | 86.59 | 133.09 |
| Model nonempty | 7.24 | 1.75 | 5.00 | 4.05 | 4.80 | 6.21 |
| Q37 URL ranking | 79.21 | 33.58 | 40.62 | 34.65 | 34.43 | 48.38 |
| Q38 Title ranking | 46.45 | 16.48 | 15.27 | 15.96 | 15.47 | 17.97 |
| Q5 distinct users | 402.32 | 171.90 | 171.51 | 168.66 | 191.13 | 175.94 |
| Q6 distinct phrases | 532.46 | 351.40 | 329.78 | 324.76 | 324.24 | 323.88 |
| Q13 phrase ranking | 534.16 | 384.01 | 363.92 | 352.45 | 389.71 | 369.50 |
| Q21 URL contains | 2394.53 | 1262.10 | 980.56 | 903.90 | 1099.83 | 971.27 |
| Q9 distinct users by region | 620.67 | 390.23 | 316.69 | 341.19 | 371.06 | 356.06 |
| Q11 distinct users by model | 182.16 | 76.83 | 71.85 | 74.92 | 73.69 | 78.00 |
| Q14 distinct users by phrase | 1626.95 | 608.24 | 563.85 | 499.44 | 555.12 | 521.95 |
| Q15 engine and phrase ranking | 1040.54 | 532.69 | 516.73 | 485.90 | 489.03 | 559.42 |

[Drivers](poolMain48-drivers.sha256) · [Evidence](poolMain48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [poolMain48-a-load](poolMain48-a-load.csv) | 5,032 | 6,326 | 64,644 | 75 | 623,193 | 615,361 | [Before](poolMain48-a-load-start.txt) · [After](poolMain48-a-load-end.txt) |
| [poolMain48-b-load](poolMain48-b-load.csv) | 3,929 | 3,008 | 30,813 | 49 | 440,383 | 435,543 | [Before](poolMain48-b-load-start.txt) · [After](poolMain48-b-load-end.txt) |
