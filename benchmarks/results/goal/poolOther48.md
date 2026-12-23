# Reusing private decoder pages across changes of query

The Apple guest ran 14 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-hard`. 
All four discard key records. Three reserve up to eight scratch mappings on startup. Reset discards every used page. Brief keeps at most 24 MiB and pool keeps at most 96 MiB. See the [residency bounds](areas48.md).

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 1.880× | 1.525× | 634.90 | 967.96 | +150.93 | 1.666× | 3/12 | 0.949× | -75.30 | 3/6 |
| A | channel-hard | 1.953× | 1.704× | 568.05 | 967.96 | +84.08 | 1.854× | 4/12 | 1.000× | +0.00 | 0/6 |
| A | channel-reset | 1.864× | 1.654× | 585.08 | 967.96 | +101.10 | 1.732× | 2/12 | 1.086× | +98.43 | 4/6 |
| A | channel-brief | 1.929× | 1.676× | 577.48 | 967.96 | +93.50 | 1.786× | 4/12 | 1.013× | +15.65 | 3/6 |
| A | channel-pool | 2.003× | 1.748× | 553.68 | 967.96 | +69.70 | 1.750× | 3/12 | 1.034× | +33.20 | 3/6 |
| B | v47 | 2.031× | 1.774× | 533.00 | 945.79 | +60.10 | 1.763× | 3/12 | 1.126× | +135.48 | 4/6 |
| B | channel-hard | 1.832× | 1.615× | 585.47 | 945.79 | +112.57 | 1.634× | 1/12 | 1.000× | +0.00 | 0/6 |
| B | channel-reset | 1.787× | 1.595× | 592.87 | 945.79 | +119.97 | 1.576× | 1/12 | 0.958× | -49.87 | 2/6 |
| B | channel-brief | 1.819× | 1.596× | 592.72 | 945.79 | +119.83 | 1.567× | 1/12 | 0.918× | -108.84 | 2/6 |
| B | channel-pool | 1.955× | 1.647× | 574.26 | 945.79 | +101.36 | 1.682× | 1/12 | 0.988× | -15.17 | 3/6 |
| Both | v47 | 1.971× | 1.716× | 550.17 | 944.04 | +78.15 | 1.730× | 6/24 | 1.062× | +68.78 | 7/12 |
| Both | channel-hard | 1.899× | 1.645× | 573.84 | 944.04 | +101.82 | 1.651× | 5/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-reset | 1.811× | 1.608× | 586.97 | 944.04 | +114.95 | 1.609× | 3/24 | 1.027× | +32.34 | 6/12 |
| Both | channel-brief | 1.858× | 1.616× | 584.14 | 944.04 | +112.12 | 1.659× | 5/24 | 0.978× | -26.10 | 5/12 |
| Both | channel-pool | 1.927× | 1.698× | 556.03 | 944.04 | +84.01 | 1.712× | 4/24 | 0.991× | -10.55 | 6/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 1049.53 | 1.000× | 6954.9 | 989.4 | 0.0 | 283,788 | 1133.8 | — |
| duck | 2 | 964.59 | 1.000× | 6346.8 | 654.4 | 0.0 | 200,445 | 1107.2 | — |
| v47 | 1 | 550.35 | 1.809× | 3365.9 | 774.4 | 0.0 | 550,462 | — | — |
| v47 | 2 | 544.63 | 1.697× | 3354.7 | 749.9 | 0.0 | 550,310 | — | — |
| channel-hard | 1 | 601.33 | 1.707× | 3660.1 | 896.6 | 0.0 | 547,741 | 0.1 | — |
| channel-hard | 2 | 591.08 | 1.612× | 3640.1 | 866.3 | 0.0 | 547,528 | 0.1 | 0.31 |
| channel-reset | 1 | 600.94 | 1.595× | 3647.1 | 940.7 | 0.0 | 547,806 | 0.1 | — |
| channel-reset | 2 | 585.97 | 1.676× | 3589.3 | 768.6 | 0.0 | 547,358 | 0.1 | 0.39 |
| channel-brief | 1 | 586.86 | 1.832× | 3623.2 | 826.4 | 0.0 | 508,714 | 24.1 | — |
| channel-brief | 2 | 663.36 | 1.573× | 4192.3 | 902.4 | 0.0 | 502,100 | 24.1 | 1.71 |
| channel-pool | 1 | 578.32 | 1.787× | 3581.2 | 779.1 | 0.0 | 481,059 | 50.4 | — |
| channel-pool | 2 | 583.68 | 1.664× | 3648.7 | 771.0 | 0.0 | 468,432 | 53.0 | 3.02 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-hard | A | 1.034× | 0.982–1.086× | 3/6 | +33.20 | -145,794 | +0 | +0.0 |
| channel-hard | B | 0.988× | 0.976–1.000× | 3/6 | -15.17 | -145,805 | +0 | +0.0 |
| channel-hard | BOTH | 0.991× | 0.982–1.000× | 6/12 | -10.55 | -145,805 | +0 | +0.0 |
| channel-reset | A | 1.050× | 1.045–1.056× | 4/6 | +54.39 | -145,976 | +0 | +0.0 |
| channel-reset | B | 1.072× | 1.012–1.132× | 4/6 | +76.93 | -145,658 | +0 | +0.0 |
| channel-reset | BOTH | 1.050× | 1.045–1.056× | 8/12 | +54.39 | -145,976 | +0 | +0.0 |
| channel-brief | A | 1.088× | 1.004–1.171× | 4/6 | +95.40 | -61,482 | +0 | +0.0 |
| channel-brief | B | 1.118× | 1.075–1.160× | 5/6 | +142.31 | -61,470 | +0 | +0.0 |
| channel-brief | BOTH | 1.118× | 1.075–1.160× | 9/12 | +132.66 | -61,470 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-hard | channel-reset | channel-brief | channel-pool |
|---|---:|---:|---:|---:|---:|---:|
| Users by OS | 36.96 | 18.11 | 18.84 | 20.43 | 19.09 | 17.58 |
| Users by agent | 38.92 | 17.88 | 18.40 | 20.38 | 17.80 | 16.48 |
| Users by language | 45.82 | 19.50 | 19.78 | 21.58 | 20.26 | 18.22 |
| Users by campaign source | 12.79 | 8.42 | 9.03 | 9.85 | 8.02 | 6.93 |
| Top titles by users | 271.87 | 128.35 | 134.14 | 139.90 | 138.36 | 127.46 |
| Country and OS | 23.54 | 18.15 | 19.86 | 21.68 | 22.84 | 20.66 |
| Minor version and OS | 23.82 | 27.14 | 26.66 | 28.06 | 28.43 | 29.63 |
| Original URL and search engine | 105.68 | 98.36 | 108.87 | 105.39 | 108.55 | 103.89 |
| Distinct original URLs | 90.70 | 79.30 | 80.13 | 78.97 | 79.26 | 77.73 |
| Distinct titles | 130.39 | 87.76 | 87.90 | 88.76 | 88.65 | 86.20 |
| Distinct campaigns | 7.35 | 1.95 | 1.92 | 1.96 | 1.85 | 1.86 |
| Distinct client addresses | 29.42 | 10.10 | 10.21 | 10.52 | 10.75 | 9.82 |
| Referer contains www. | 100.73 | 29.95 | 31.43 | 31.89 | 33.33 | 31.58 |
| Original URL starts with https:// | 26.05 | 5.22 | 6.67 | 7.62 | 6.95 | 7.98 |

[Drivers](poolOther48-drivers.sha256) · [Evidence](poolOther48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [poolOther48-a-load](poolOther48-a-load.csv) | 183 | 72 | 1,540 | 13 | 39,024 | 41,443 | [Before](poolOther48-a-load-start.txt) · [After](poolOther48-a-load-end.txt) |
| [poolOther48-b-load](poolOther48-b-load.csv) | 127 | 12 | 1,379 | 11 | 33,665 | 31,443 | [Before](poolOther48-b-load-start.txt) · [After](poolOther48-b-load-end.txt) |
