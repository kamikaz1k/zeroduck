# Reusing private record pages across changes of query

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-idle`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.488× | 2.101× | 7221.02 | 15174.77 | -366.36 | 2.101× | 8/12 | 0.852× | -2697.02 | 2/6 |
| A | channel-idle | 2.980× | 2.375× | 6388.67 | 15174.77 | -1198.72 | 2.458× | 9/12 | 1.000× | +0.00 | 0/6 |
| A | channel-next | 3.164× | 2.363× | 6420.78 | 15174.77 | -1166.60 | 2.271× | 7/12 | 1.153× | +1824.91 | 5/6 |
| A | channel-lend | 2.523× | 2.119× | 7160.77 | 15174.77 | -426.61 | 2.037× | 6/12 | 0.800× | -3647.84 | 1/6 |
| A | channel-pages | 2.671× | 2.028× | 7483.83 | 15174.77 | -103.56 | 2.111× | 7/12 | 0.940× | -972.54 | 3/6 |
| B | v47 | 3.545× | 2.937× | 4391.48 | 12895.63 | -2056.34 | 2.553× | 8/12 | 1.189× | +1790.69 | 4/6 |
| B | channel-idle | 3.173× | 2.773× | 4650.57 | 12895.63 | -1797.25 | 2.827× | 10/12 | 1.000× | +0.00 | 0/6 |
| B | channel-next | 3.087× | 3.098× | 4162.11 | 12895.63 | -2285.70 | 3.079× | 9/12 | 1.251× | +1707.65 | 4/6 |
| B | channel-lend | 3.093× | 2.992× | 4310.55 | 12895.63 | -2137.26 | 2.733× | 10/12 | 0.908× | -868.54 | 2/6 |
| B | channel-pages | 3.407× | 3.031× | 4254.45 | 12895.63 | -2193.37 | 3.476× | 10/12 | 0.871× | -1406.19 | 2/6 |
| Both | v47 | 2.931× | 2.219× | 6123.40 | 13589.06 | -671.13 | 2.172× | 16/24 | 0.989× | -655.53 | 6/12 |
| Both | channel-idle | 3.024× | 2.500× | 5435.95 | 13589.06 | -1358.58 | 2.650× | 19/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-next | 3.118× | 2.685× | 5061.04 | 13589.06 | -1733.50 | 2.762× | 16/24 | 1.153× | +1824.91 | 9/12 |
| Both | channel-lend | 2.861× | 2.561× | 5305.22 | 13589.06 | -1489.31 | 2.289× | 16/24 | 0.858× | -1470.26 | 3/12 |
| Both | channel-pages | 3.043× | 2.550× | 5328.92 | 13589.06 | -1465.61 | 2.513× | 17/24 | 0.888× | -1406.19 | 5/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 13855.12 | 1.000× | 100695.6 | 36831.3 | 2886.6 | 1,234,730 | 1675.4 | — |
| duck | 2 | 17807.82 | 1.000× | 127338.6 | 47953.3 | 2837.6 | 1,278,914 | 1669.1 | — |
| v47 | 1 | 7393.78 | 2.004× | 49508.3 | 14456.2 | 1355.0 | 1,327,912 | — | — |
| v47 | 2 | 6844.50 | 2.417× | 45022.7 | 11847.2 | 1118.8 | 1,327,762 | — | — |
| channel-idle | 1 | 7820.20 | 2.268× | 46493.1 | 9437.9 | 1456.7 | 936,316 | 510.4 | — |
| channel-idle | 2 | 5983.34 | 2.919× | 37278.0 | 7068.0 | 1432.3 | 802,248 | 510.5 | 18.45 |
| channel-next | 1 | 5338.48 | 3.079× | 31998.3 | 6153.2 | 1697.8 | 895,486 | 510.5 | — |
| channel-next | 2 | 6754.27 | 2.419× | 41311.6 | 7329.9 | 1422.7 | 763,110 | 510.5 | 19.00 |
| channel-lend | 1 | 6783.76 | 2.255× | 45506.5 | 10621.1 | 1795.9 | 895,013 | 510.5 | — |
| channel-lend | 2 | 7300.53 | 2.424× | 44107.1 | 7054.1 | 1732.0 | 763,461 | 510.5 | 19.10 |
| channel-pages | 1 | 7096.50 | 2.166× | 40795.6 | 9421.3 | 1849.5 | 895,342 | 510.5 | — |
| channel-pages | 2 | 4938.08 | 3.513× | 28554.5 | 5880.4 | 1818.8 | 764,448 | 510.5 | 20.24 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-idle | A | 0.940× | 0.875–1.005× | 3/6 | -972.54 | -76,252 | +1,052 | -219.2 |
| channel-idle | B | 0.871× | 0.841–0.900× | 2/6 | -1406.19 | -75,570 | -237 | +101.7 |
| channel-idle | BOTH | 0.888× | 0.875–0.900× | 5/12 | -1406.19 | -75,872 | -129 | -116.6 |
| channel-next | A | 0.826× | 0.806–0.846× | 1/6 | -2704.58 | +1,315 | -1,538 | +179.7 |
| channel-next | B | 0.985× | 0.711–1.259× | 3/6 | -1136.90 | +367 | +184 | +198.4 |
| channel-next | BOTH | 0.826× | 0.806–0.846× | 4/12 | -2704.58 | +576 | +184 | +179.7 |
| channel-lend | A | 1.100× | 1.088–1.113× | 5/6 | +1580.32 | -22 | +5,254 | -342.9 |
| channel-lend | B | 1.103× | 1.058–1.148× | 4/6 | +1295.41 | +554 | -229 | -433.3 |
| channel-lend | BOTH | 1.100× | 1.088–1.113× | 9/12 | +1580.32 | +94 | +314 | -379.9 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-idle | channel-next | channel-lend | channel-pages |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 99.00 | 68.50 | 63.74 | 69.75 | 63.63 | 67.07 |
| Hits regions | 25.64 | 10.68 | 12.27 | 10.73 | 9.36 | 10.13 |
| SF10 lineitem | 371.58 | 220.30 | 177.90 | 244.68 | 218.73 | 203.07 |
| Q2 count | 58.88 | 8.02 | 6.74 | 7.43 | 7.18 | 6.67 |
| Q8 grouped count | 76.19 | 6.37 | 5.76 | 6.39 | 5.10 | 5.07 |
| URL nonempty | 227.88 | 62.78 | 54.64 | 64.83 | 53.23 | 70.86 |
| Title nonempty | 306.58 | 156.97 | 197.57 | 149.08 | 156.24 | 158.56 |
| Model nonempty | 9.56 | 1.92 | 1.92 | 1.83 | 2.22 | 1.93 |
| Q37 URL ranking | 144.66 | 51.72 | 52.72 | 46.62 | 53.62 | 69.42 |
| Q38 Title ranking | 59.89 | 21.96 | 21.22 | 22.61 | 23.17 | 25.22 |
| Q5 distinct users | 726.36 | 274.10 | 286.91 | 272.58 | 287.54 | 395.68 |
| Q6 distinct phrases | 732.19 | 491.17 | 432.45 | 394.25 | 355.93 | 393.85 |
| Q13 phrase ranking | 1348.98 | 468.66 | 445.33 | 342.56 | 371.78 | 363.63 |
| Q21 URL contains | 4703.84 | 1968.81 | 1836.22 | 1618.75 | 1591.40 | 1699.86 |
| Q9 distinct users by region | 880.77 | 596.36 | 525.39 | 504.37 | 662.14 | 510.25 |
| Q11 distinct users by model | 259.18 | 110.94 | 87.83 | 96.77 | 135.02 | 83.83 |
| Q14 distinct users by phrase | 1991.32 | 940.04 | 628.47 | 656.45 | 803.25 | 693.64 |
| Q15 engine and phrase ranking | 1566.56 | 664.09 | 598.88 | 551.35 | 505.68 | 570.20 |

[Drivers](borrowMain48-drivers.sha256) · [Evidence](borrowMain48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [borrowMain48-a-load](borrowMain48-a-load.csv) | 16,811 | 17,632 | 74,095 | 98 | 1,264,523 | 1,250,478 | [Before](borrowMain48-a-load-start.txt) · [After](borrowMain48-a-load-end.txt) |
| [borrowMain48-b-load](borrowMain48-b-load.csv) | 5,674 | 5,017 | 34,988 | 66 | 774,729 | 763,038 | [Before](borrowMain48-b-load-start.txt) · [After](borrowMain48-b-load-end.txt) |
