# Reusing private record pages across changes of query

The Apple guest ran 14 queries per pass and 24 passes per engine. One block contains two consecutive passes per reader, using a new session at the start of each pair. Each of six blocks per direction assigns a different seat to each reader. Every ordered pair occurs exactly once within those blocks. B reverses the query list and the seat pattern. A single eight-thread DuckDB runs throughout each direction. Its warmup answers match the archived results. Every timed row is checked.

The CLI reader starts afresh on every call. All four resident readers open the inputs and compute results anew, discarding slots and rankings between queries. These are trusted, single-client experiments. The reference for session savings is `channel-idle`. 
The [controlled inheritance test](idle48.md) isolates the cost of the preceding query.

Elapsed times include setup, execution, output and cleanup. Session shutdown is charged to the final query of the second pass. Summed time uses independent medians by query. Pass ratios use the totals for each round. Gap is time above half the DuckDB sum. A positive saving favors the indicated reader. Each two-pass session counts once in the session comparison.

| Order | Reader | Geometric | Summed | Reader ms | DuckDB ms | Gap ms | Median pass | At 2× | Session speedup | Session saving ms | Sessions won |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A | v47 | 2.581× | 2.523× | 591.21 | 1491.34 | -154.46 | 2.513× | 9/12 | 0.999× | +9.71 | 3/6 |
| A | channel-idle | 2.353× | 2.743× | 543.61 | 1491.34 | -202.06 | 2.511× | 10/12 | 1.000× | +0.00 | 0/6 |
| A | channel-wipe | 2.424× | 2.789× | 534.71 | 1491.34 | -210.96 | 2.563× | 10/12 | 1.059× | +64.26 | 5/6 |
| A | channel-punch | 2.383× | 2.712× | 549.98 | 1491.34 | -195.69 | 2.434× | 10/12 | 0.982× | -19.82 | 2/6 |
| A | channel-log | 2.532× | 2.721× | 548.03 | 1491.34 | -197.64 | 2.774× | 11/12 | 1.100× | +118.44 | 4/6 |
| B | v47 | 2.242× | 2.085× | 552.58 | 1151.87 | -23.35 | 2.011× | 6/12 | 0.918× | -94.83 | 2/6 |
| B | channel-idle | 2.389× | 2.350× | 490.07 | 1151.87 | -85.86 | 2.144× | 8/12 | 1.000× | +0.00 | 0/6 |
| B | channel-wipe | 2.342× | 2.282× | 504.84 | 1151.87 | -71.10 | 2.434× | 9/12 | 1.022× | +26.64 | 4/6 |
| B | channel-punch | 2.064× | 2.096× | 549.52 | 1151.87 | -26.41 | 2.060× | 6/12 | 0.950× | -60.29 | 2/6 |
| B | channel-log | 2.280× | 2.183× | 527.71 | 1151.87 | -48.22 | 2.255× | 8/12 | 0.940× | -77.75 | 3/6 |
| Both | v47 | 2.306× | 2.181× | 568.88 | 1240.86 | -51.55 | 2.245× | 15/24 | 0.920× | -88.62 | 5/12 |
| Both | channel-idle | 2.339× | 2.469× | 502.64 | 1240.86 | -117.79 | 2.373× | 18/24 | 1.000× | +0.00 | 0/12 |
| Both | channel-wipe | 2.401× | 2.379× | 521.54 | 1240.86 | -98.89 | 2.563× | 19/24 | 1.033× | +43.41 | 9/12 |
| Both | channel-punch | 2.251× | 2.364× | 524.87 | 1240.86 | -95.56 | 2.258× | 16/24 | 0.970× | -32.48 | 4/12 |
| Both | channel-log | 2.367× | 2.393× | 518.45 | 1240.86 | -101.98 | 2.447× | 19/24 | 1.068× | +65.89 | 7/12 |

## Memory and CPU per pass

RSS is the median of the largest reader RSS after a reply in each pass. Reclaimable pages can still count. A CLI reader has already exited. CPU, system time, read bytes and faults include the guest cgroup during calls. They omit final shutdown. A dash in the last column means the process continues or already exited.

| Reader | Pass | Total ms | Median vs DuckDB | CPU ms | System ms | Reads MiB | Faults | RSS MiB | Exit ms |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| duck | 1 | 1501.94 | 1.000× | 9897.5 | 1840.4 | 0.0 | 298,236 | 1077.3 | — |
| duck | 2 | 1117.09 | 1.000× | 7375.4 | 892.6 | 0.0 | 214,638 | 1111.6 | — |
| v47 | 1 | 598.01 | 2.467× | 3639.4 | 855.5 | 0.0 | 550,216 | — | — |
| v47 | 2 | 594.75 | 1.895× | 3656.8 | 801.4 | 0.0 | 550,117 | — | — |
| channel-idle | 1 | 498.28 | 2.928× | 3198.6 | 554.4 | 0.0 | 368,489 | 341.2 | — |
| channel-idle | 2 | 554.31 | 2.026× | 3534.5 | 494.3 | 0.0 | 281,149 | 341.3 | 12.92 |
| channel-wipe | 1 | 557.06 | 2.700× | 3487.2 | 585.0 | 0.0 | 368,636 | 341.2 | — |
| channel-wipe | 2 | 521.45 | 2.193× | 3203.5 | 493.1 | 0.0 | 281,030 | 341.2 | 12.19 |
| channel-punch | 1 | 577.80 | 2.442× | 3726.0 | 645.9 | 0.0 | 368,508 | 341.2 | — |
| channel-punch | 2 | 529.13 | 2.220× | 3371.6 | 441.0 | 0.0 | 281,148 | 341.2 | 12.36 |
| channel-log | 1 | 525.86 | 2.860× | 3297.2 | 651.5 | 0.0 | 343,923 | 424.1 | — |
| channel-log | 2 | 603.87 | 2.057× | 3780.1 | 541.5 | 0.0 | 235,345 | 424.4 | 16.49 |

## Relative to the final reader

A speedup above one favors the last reader. Each session has two lists. Deltas subtract the indicated reader from the final reader. Negative fault counts indicate fewer faults. Child faults come from the coordinator’s [waited-for processes](https://man7.org/linux/man-pages/man5/proc_pid_stat.5.html). They exclude activity in other guest processes. Read volume includes the whole guest cgroup. The range omits each session pair in turn. The primary result includes all observations.

| Reference | Order | Speedup | Range | Wins | Saved ms | Minor delta | Major delta | Read MiB delta |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| channel-idle | A | 1.100× | 1.064–1.136× | 4/6 | +118.44 | -69,542 | +0 | +0.0 |
| channel-idle | B | 0.940× | 0.807–1.073× | 3/6 | -77.75 | -70,556 | +0 | +0.0 |
| channel-idle | BOTH | 1.068× | 1.064–1.073× | 7/12 | +65.89 | -70,132 | +0 | +0.0 |
| channel-wipe | A | 1.129× | 1.106–1.152× | 4/6 | +140.84 | -70,402 | +0 | +0.0 |
| channel-wipe | B | 0.973× | 0.945–1.000× | 3/6 | -26.69 | -70,425 | +0 | +0.0 |
| channel-wipe | BOTH | 1.042× | 1.000–1.084× | 7/12 | +39.66 | -70,425 | +0 | +0.0 |
| channel-punch | A | 1.014× | 0.974–1.054× | 3/6 | +19.32 | -70,706 | +0 | +0.0 |
| channel-punch | B | 1.093× | 1.005–1.182× | 4/6 | +87.77 | -69,989 | +0 | +0.0 |
| channel-punch | BOTH | 1.029× | 1.005–1.054× | 7/12 | +37.12 | -70,058 | +0 | +0.0 |

## Per-query medians in milliseconds

| Query | duck | v47 | channel-idle | channel-wipe | channel-punch | channel-log |
|---|---:|---:|---:|---:|---:|---:|
| Users by OS | 41.02 | 18.58 | 22.55 | 25.36 | 21.17 | 20.27 |
| Users by agent | 42.90 | 18.23 | 18.76 | 19.67 | 18.63 | 16.32 |
| Users by language | 53.64 | 19.53 | 19.81 | 21.67 | 19.98 | 18.17 |
| Users by campaign source | 14.45 | 8.42 | 8.79 | 9.38 | 9.24 | 9.32 |
| Top titles by users | 367.18 | 135.87 | 119.41 | 136.69 | 117.63 | 131.56 |
| Country and OS | 33.94 | 19.41 | 19.52 | 20.42 | 20.70 | 20.69 |
| Minor version and OS | 32.40 | 26.17 | 26.86 | 25.60 | 28.03 | 23.95 |
| Original URL and search engine | 145.30 | 105.47 | 79.14 | 82.52 | 86.11 | 82.45 |
| Distinct original URLs | 128.90 | 81.26 | 57.63 | 53.55 | 59.50 | 59.76 |
| Distinct titles | 186.89 | 86.60 | 78.94 | 76.71 | 88.91 | 83.91 |
| Distinct campaigns | 8.26 | 1.95 | 1.85 | 1.95 | 1.94 | 1.88 |
| Distinct client addresses | 33.59 | 10.20 | 10.29 | 10.65 | 11.63 | 10.70 |
| Referer contains www. | 120.06 | 31.72 | 32.01 | 30.52 | 33.99 | 32.57 |
| Original URL starts with https:// | 32.34 | 5.46 | 7.08 | 6.85 | 7.41 | 6.90 |

[Drivers](logOther48-drivers.sha256) · [Evidence](logOther48-evidence.sha256)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [logOther48-a-load](logOther48-a-load.csv) | 703 | 245 | 3,657 | 17 | 87,303 | 86,686 | [Before](logOther48-a-load-start.txt) · [After](logOther48-a-load-end.txt) |
| [logOther48-b-load](logOther48-b-load.csv) | 226 | 0 | 1,937 | 11 | 44,655 | 46,111 | [Before](logOther48-b-load-start.txt) · [After](logOther48-b-load-end.txt) |
