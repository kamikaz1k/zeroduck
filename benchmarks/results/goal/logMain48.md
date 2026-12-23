# Reusing private record pages across changes of query

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-idle`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.523× | 2.066× | 3785.30 | 7819.77 | -124.58 | 2.251× | 8/12 | 0.859× | -1404.81 | 2/6 |
| A | channel-idle | 2.619× | 2.168× | 3606.19 | 7819.77 | -303.69 | 2.596× | 7/12 | 1.000× | +0.00 | 0/6 |
| A | channel-wipe | 2.473× | 1.881× | 4156.19 | 7819.77 | +246.31 | 1.876× | 3/12 | 0.817× | -1680.91 | 1/6 |
| A | channel-punch | 2.412× | 2.169× | 3606.00 | 7819.77 | -303.88 | 2.263× | 7/12 | 1.072× | +551.30 | 4/6 |
| A | channel-log | 2.522× | 2.133× | 3666.20 | 7819.77 | -243.69 | 1.886× | 5/12 | 0.889× | -936.44 | 1/6 |
| B | v47 | 2.897× | 2.286× | 3306.88 | 7560.22 | -473.23 | 2.329× | 8/12 | 1.107× | +657.87 | 3/6 |
| B | channel-idle | 2.541× | 2.195× | 3443.59 | 7560.22 | -336.52 | 2.124× | 7/12 | 1.000× | +0.00 | 0/6 |
| B | channel-wipe | 2.322× | 1.922× | 3934.04 | 7560.22 | +153.93 | 2.126× | 7/12 | 0.699× | -3715.40 | 2/6 |
| B | channel-punch | 2.684× | 2.105× | 3590.74 | 7560.22 | -189.37 | 2.011× | 6/12 | 0.931× | -611.99 | 3/6 |
| B | channel-log | 2.267× | 1.805× | 4188.81 | 7560.22 | +408.70 | 1.824× | 4/12 | 0.967× | -278.83 | 2/6 |
| Both | v47 | 2.680× | 2.129× | 3553.68 | 7566.79 | -229.71 | 2.294× | 16/24 | 0.904× | -888.72 | 5/12 |
| Both | channel-idle | 2.553× | 2.166× | 3492.81 | 7566.79 | -290.58 | 2.225× | 14/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-wipe | 2.409× | 1.902× | 3979.30 | 7566.79 | +195.91 | 1.911× | 10/24 | 0.789× | -2221.68 | 3/12 |
| Both | channel-punch | 2.578× | 2.136× | 3542.03 | 7566.79 | -241.36 | 2.168× | 13/24 | 1.018× | +150.62 | 7/12 |
| Both | channel-log | 2.375× | 1.890× | 4003.36 | 7566.79 | +219.96 | 1.876× | 9/24 | 0.936× | -609.01 | 3/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 8149.71 | 1.000× | 57775.8 | 13364.6 | 3113.6 | 1,156,118 | 1579.5 | — |
| duck | 2 | 8444.62 | 1.000× | 61628.4 | 16195.3 | 2876.5 | 1,144,395 | 1641.8 | — |
| v47 | 1 | 3991.01 | 2.210× | 25020.0 | 5121.2 | 1225.4 | 1,328,258 | — | — |
| v47 | 2 | 3679.17 | 2.315× | 22998.1 | 4463.3 | 1301.4 | 1,329,498 | — | — |
| channel-idle | 1 | 3758.99 | 2.345× | 23370.0 | 5426.7 | 1736.5 | 933,700 | 510.5 | — |
| channel-idle | 2 | 4044.88 | 2.018× | 26439.2 | 4870.5 | 1510.3 | 802,212 | 510.5 | 19.91 |
| channel-wipe | 1 | 4399.44 | 1.791× | 27535.4 | 6511.6 | 1737.8 | 932,738 | 510.5 | — |
| channel-wipe | 2 | 4320.88 | 1.961× | 28194.7 | 4675.3 | 1585.2 | 801,978 | 510.5 | 19.13 |
| channel-punch | 1 | 4594.89 | 1.959× | 26376.0 | 5520.6 | 1670.4 | 932,458 | 510.5 | — |
| channel-punch | 2 | 3769.13 | 2.168× | 23010.7 | 3866.9 | 1686.6 | 801,882 | 510.5 | 18.27 |
| channel-log | 1 | 4206.47 | 1.876× | 23343.6 | 4607.2 | 1824.9 | 886,113 | 849.1 | — |
| channel-log | 2 | 4514.05 | 1.833× | 26596.4 | 4547.8 | 1815.6 | 667,890 | 849.2 | 40.66 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-idle | A | 0.889× | 0.852–0.925× | 1/6 | -936.44 | -183,797 | -2,053 | -56.8 |
| channel-idle | B | 0.967× | 0.961–0.973× | 2/6 | -278.83 | -183,198 | +5,522 | +1,199.9 |
| channel-idle | BOTH | 0.936× | 0.925–0.946× | 3/12 | -609.01 | -183,458 | +3,788 | +546.1 |
| channel-wipe | A | 1.064× | 1.018–1.110× | 4/6 | +667.45 | -183,905 | -1,011 | +225.6 |
| channel-wipe | B | 0.975× | 0.946–1.005× | 3/6 | -197.04 | -181,584 | +5,411 | +1,193.7 |
| channel-wipe | BOTH | 1.012× | 1.005–1.018× | 7/12 | +98.71 | -183,236 | +954 | +338.5 |
| channel-punch | A | 0.925× | 0.913–0.937× | 2/6 | -744.40 | -183,864 | +1,140 | -198.5 |
| channel-punch | B | 0.989× | 0.947–1.031× | 3/6 | -90.38 | -183,134 | +4,094 | +522.9 |
| channel-punch | BOTH | 0.942× | 0.937–0.947× | 5/12 | -505.09 | -183,756 | +3,190 | +242.3 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-idle | channel-wipe | channel-punch | channel-log |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 86.55 | 47.62 | 49.42 | 57.17 | 48.08 | 50.96 |
| Hits regions | 15.65 | 9.90 | 9.01 | 10.28 | 9.21 | 7.83 |
| SF10 lineitem | 219.04 | 120.75 | 132.25 | 143.52 | 122.89 | 134.65 |
| Q2 count | 43.62 | 6.35 | 5.02 | 6.05 | 5.17 | 5.97 |
| Q8 grouped count | 43.56 | 4.23 | 4.40 | 4.37 | 4.31 | 5.03 |
| URL nonempty | 130.44 | 39.85 | 43.57 | 37.15 | 45.91 | 48.75 |
| Title nonempty | 178.34 | 86.69 | 106.50 | 84.47 | 92.01 | 92.30 |
| Model nonempty | 6.25 | 1.53 | 1.84 | 1.55 | 1.50 | 1.81 |
| Q37 URL ranking | 81.83 | 33.34 | 40.74 | 35.62 | 37.99 | 37.29 |
| Q38 Title ranking | 43.83 | 15.32 | 17.44 | 17.98 | 16.00 | 19.03 |
| Q5 distinct users | 436.77 | 138.90 | 189.26 | 185.23 | 167.82 | 218.34 |
| Q6 distinct phrases | 490.87 | 279.54 | 280.58 | 277.19 | 260.25 | 283.77 |
| Q13 phrase ranking | 652.92 | 310.63 | 276.65 | 352.30 | 312.36 | 327.85 |
| Q21 URL contains | 2474.12 | 907.78 | 910.83 | 1113.83 | 1065.20 | 1363.17 |
| Q9 distinct users by region | 551.22 | 398.23 | 409.84 | 433.91 | 371.99 | 363.08 |
| Q11 distinct users by model | 177.58 | 88.59 | 76.96 | 91.21 | 74.86 | 69.38 |
| Q14 distinct users by phrase | 1138.04 | 567.23 | 435.18 | 645.86 | 476.87 | 474.76 |
| Q15 engine and phrase ranking | 796.17 | 497.21 | 503.32 | 481.64 | 429.61 | 499.38 |

[Drivers](logMain48-drivers.sha256) · [Evidence](logMain48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [logMain48-a-load](logMain48-a-load.csv) | 1,640 | 2,003 | 58,784 | 68 | 496,191 | 491,467 | [Before](logMain48-a-load-start.txt) · [After](logMain48-a-load-end.txt) |
| [logMain48-b-load](logMain48-b-load.csv) | 1,490 | 1,537 | 31,520 | 49 | 439,581 | 433,619 | [Before](logMain48-b-load-start.txt) · [After](logMain48-b-load-end.txt) |
