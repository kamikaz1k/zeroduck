# Reusing private record pages across changes of query

The Apple guest ran 18 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-advice`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.900× | 2.430× | 5931.90 | 14416.83 | -1276.51 | 2.276× | 8/12 | 1.468× | +5527.84 | 5/6 |
| A | channel-advice | 1.930× | 1.755× | 8216.29 | 14416.83 | +1007.87 | 1.760× | 5/12 | 1.000× | +0.00 | 0/6 |
| A | channel-idle | 2.693× | 2.419× | 5958.91 | 14416.83 | -1249.50 | 2.604× | 8/12 | 1.268× | +3688.75 | 5/6 |
| A | channel-busy | 2.488× | 2.061× | 6994.68 | 14416.83 | -213.73 | 1.782× | 5/12 | 1.057× | +1001.21 | 4/6 |
| A | channel-next | 2.580× | 1.923× | 7497.32 | 14416.83 | +288.91 | 1.621× | 3/12 | 0.879× | -2500.99 | 2/6 |
| B | v47 | 3.301× | 2.636× | 4904.28 | 12926.58 | -1559.01 | 2.183× | 7/12 | 1.130× | +1684.17 | 5/6 |
| B | channel-advice | 1.709× | 2.119× | 6100.10 | 12926.58 | -363.19 | 2.274× | 7/12 | 1.000× | +0.00 | 0/6 |
| B | channel-idle | 2.743× | 2.183× | 5920.45 | 12926.58 | -542.84 | 1.929× | 5/12 | 0.912× | -1316.26 | 2/6 |
| B | channel-busy | 2.079× | 2.462× | 5249.63 | 12926.58 | -1213.66 | 2.568× | 9/12 | 1.229× | +2578.98 | 5/6 |
| B | channel-next | 2.769× | 2.576× | 5017.98 | 12926.58 | -1445.31 | 2.447× | 9/12 | 1.253× | +2948.76 | 4/6 |
| Both | v47 | 2.957× | 2.480× | 5337.21 | 13235.68 | -1280.63 | 2.267× | 15/24 | 1.157× | +1708.70 | 10/12 |
| Both | channel-advice | 1.715× | 2.175× | 6085.24 | 13235.68 | -532.60 | 2.049× | 12/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-idle | 2.683× | 2.283× | 5798.31 | 13235.68 | -819.53 | 2.152× | 13/24 | 1.108× | +1485.29 | 7/12 |
| Both | channel-busy | 2.104× | 2.304× | 5743.74 | 13235.68 | -874.10 | 2.484× | 14/24 | 1.168× | +2088.67 | 9/12 |
| Both | channel-next | 2.669× | 2.209× | 5992.13 | 13235.68 | -625.71 | 2.060× | 12/24 | 0.974× | -539.98 | 6/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 15917.15 | 1.000× | 117331.2 | 43941.6 | 2869.7 | 1,269,566 | 1633.2 | — |
| duck | 2 | 14921.20 | 1.000× | 108773.9 | 40446.8 | 2629.7 | 1,282,273 | 1602.7 | — |
| v47 | 1 | 6033.40 | 2.673× | 37200.8 | 9601.6 | 1244.1 | 1,328,509 | — | — |
| v47 | 2 | 6374.69 | 2.163× | 43575.9 | 11338.1 | 1194.3 | 1,328,614 | — | — |
| channel-advice | 1 | 6661.43 | 2.625× | 43163.0 | 10418.8 | 1704.1 | 1,063,128 | 510.5 | — |
| channel-advice | 2 | 9050.50 | 1.661× | 59230.9 | 15702.6 | 1556.1 | 1,061,898 | 510.5 | 18.73 |
| channel-idle | 1 | 7950.83 | 1.878× | 47801.5 | 12758.1 | 2175.4 | 933,956 | 510.5 | — |
| channel-idle | 2 | 5765.32 | 2.604× | 36205.2 | 8091.1 | 1497.8 | 801,248 | 510.5 | 21.74 |
| channel-busy | 1 | 7069.52 | 2.389× | 42259.3 | 11921.7 | 1779.0 | 1,025,402 | 510.5 | — |
| channel-busy | 2 | 6575.21 | 2.484× | 42063.6 | 10569.6 | 1990.0 | 1,025,695 | 510.5 | 18.97 |
| channel-next | 1 | 7041.54 | 2.315× | 43296.9 | 9301.8 | 1579.2 | 894,309 | 510.5 | — |
| channel-next | 2 | 7614.16 | 1.708× | 51757.6 | 9804.7 | 1528.8 | 762,393 | 510.5 | 20.91 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-advice | A | 0.879× | 0.813–0.945× | 2/6 | -2500.99 | -467,906 | +502 | -71.7 |
| channel-advice | B | 1.253× | 1.218–1.289× | 4/6 | +2948.76 | -468,492 | -174 | -146.7 |
| channel-advice | BOTH | 0.974× | 0.945–1.003× | 6/12 | -539.98 | -468,266 | -174 | -71.7 |
| channel-idle | A | 0.732× | 0.690–0.774× | 1/6 | -5454.64 | -77,388 | -304 | +103.5 |
| channel-idle | B | 1.154× | 1.075–1.232× | 4/6 | +1459.35 | -75,963 | -309 | +65.1 |
| channel-idle | BOTH | 0.842× | 0.819–0.866× | 5/12 | -2887.90 | -76,450 | -309 | +103.5 |
| channel-busy | A | 0.942× | 0.942–0.943× | 2/6 | -1131.67 | -391,406 | -796 | -31.9 |
| channel-busy | B | 1.062× | 1.052–1.072× | 5/6 | +638.83 | -392,425 | -1,178 | -435.1 |
| channel-busy | BOTH | 1.029× | 1.021–1.037× | 7/12 | +431.75 | -392,022 | -965 | -103.2 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-advice | channel-idle | channel-busy | channel-next |
|---|---:|---:|---:|---:|---:|---:|
| NYC taxi | 145.87 | 49.54 | 75.50 | 75.76 | 73.11 | 80.87 |
| Hits regions | 23.88 | 9.25 | 38.28 | 11.55 | 35.49 | 15.61 |
| SF10 lineitem | 399.48 | 181.36 | 243.28 | 270.55 | 179.83 | 205.32 |
| Q2 count | 62.19 | 9.22 | 33.36 | 7.60 | 32.52 | 7.08 |
| Q8 grouped count | 76.59 | 5.71 | 33.87 | 6.08 | 32.02 | 6.20 |
| URL nonempty | 252.28 | 54.98 | 97.42 | 64.67 | 80.48 | 83.26 |
| Title nonempty | 343.76 | 153.58 | 223.65 | 174.09 | 135.29 | 200.87 |
| Model nonempty | 9.22 | 2.30 | 30.67 | 2.10 | 29.38 | 2.32 |
| Q37 URL ranking | 152.35 | 49.04 | 55.49 | 58.43 | 40.18 | 63.06 |
| Q38 Title ranking | 82.60 | 20.70 | 24.02 | 23.96 | 18.93 | 22.17 |
| Q5 distinct users | 737.88 | 310.70 | 343.22 | 436.18 | 286.60 | 272.82 |
| Q6 distinct phrases | 711.48 | 521.94 | 524.82 | 424.91 | 384.79 | 487.86 |
| Q13 phrase ranking | 977.15 | 464.63 | 465.67 | 513.81 | 442.20 | 378.19 |
| Q21 URL contains | 4569.64 | 1383.43 | 1669.13 | 1747.23 | 1963.04 | 1832.43 |
| Q9 distinct users by region | 805.99 | 513.74 | 610.67 | 624.58 | 514.86 | 661.71 |
| Q11 distinct users by model | 240.90 | 85.88 | 106.63 | 96.17 | 107.48 | 123.77 |
| Q14 distinct users by phrase | 2196.79 | 807.38 | 890.34 | 665.70 | 821.03 | 895.46 |
| Q15 engine and phrase ranking | 1447.61 | 713.82 | 619.21 | 594.93 | 566.51 | 653.14 |

[Drivers](residentMain48-drivers.sha256) · [Evidence](residentMain48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [residentMain48-a-load](residentMain48-a-load.csv) | 13,023 | 13,399 | 71,263 | 107 | 1,276,641 | 1,262,876 | [Before](residentMain48-a-load-start.txt) · [After](residentMain48-a-load-end.txt) |
| [residentMain48-b-load](residentMain48-b-load.csv) | 6,229 | 6,037 | 36,979 | 69 | 918,257 | 907,211 | [Before](residentMain48-b-load-start.txt) · [After](residentMain48-b-load-end.txt) |
