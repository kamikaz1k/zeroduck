# Scaling from four to eight workers

All engines have access to the same eight virtual CPUs on local files. The trial readers differ only at the worker limit and the threshold for sharing row groups. ZeroLang starts afresh each time. One DuckDB 2.0.1 process per direction sets and reports the requested thread limit before each timed query. This is a worker diagnostic. Official panels keep DuckDB at eight threads throughout.

One warmup and 12 measured rounds per direction. Each of the six configurations visits every position equally often. Every predecessor other than itself occurs equally often within rounds. Query order, round order and seat order reverse. Every answer is compared with the archived reference. Geometric means give each query equal weight. Summed ratios use separate medians. These are repeated queries, so there is no whole-pass score. A ratio above one favors the first named engine. Guest resource totals sum per-query medians and may include background activity.

[Forward calls](crew48-a.csv) · [Reverse calls](crew48-b.csv) · [Checksums](crew48-evidence.sha256) · [Protocol](crew48-protocol.txt)

### Main 18

| Workers | ZeroLang ms | DuckDB ms | Matched geometric | Matched summed | vs DuckDB 8 summed | vs ZeroLang 8 summed | Queries beating 8 in both orders |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 3,722.82 | 8,115.12 | 2.721× | 2.180× | 1.502× | 0.664× | 0/18 |
| 6 | 2,876.23 | 6,045.72 | 2.798× | 2.102× | 1.944× | 0.860× | 1/18 |
| 8 | 2,473.79 | 5,590.76 | 2.943× | 2.260× | 2.260× | 1.000× | Control |

| Query | ZeroLang 4 ms | 6 ms | 8 ms | 4 vs 8 by order | 6 vs 8 by order | DuckDB 4 ms | 6 ms | 8 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| taxi | 21.79 | 22.45 | 17.90 | 1.071× / 0.558× | 0.897× / 0.799× | 67.51 | 55.11 | 55.43 |
| regions | 12.18 | 8.79 | 9.69 | 0.975× / 0.702× | 1.013× / 0.949× | 22.59 | 19.95 | 23.13 |
| lineitem | 99.93 | 72.31 | 61.58 | 0.685× / 0.550× | 0.976× / 0.816× | 231.95 | 179.96 | 221.77 |
| adcount | 5.82 | 4.77 | 5.03 | 0.944× / 0.651× | 1.045× / 0.834× | 44.54 | 34.88 | 42.20 |
| adgroups | 5.13 | 3.93 | 3.81 | 0.759× / 0.749× | 0.984× / 0.939× | 42.42 | 32.49 | 34.70 |
| URL | 11.40 | 10.76 | 10.92 | 0.954× / 0.971× | 0.997× / 1.013× | 80.97 | 66.68 | 64.48 |
| Title | 58.77 | 43.49 | 40.20 | 0.712× / 0.659× | 0.961× / 0.877× | 121.92 | 102.69 | 94.35 |
| MobilePhoneModel | 1.15 | 1.16 | 1.08 | 0.969× / 0.917× | 1.118× / 0.963× | 5.29 | 4.25 | 4.73 |
| original37 | 33.42 | 28.17 | 26.15 | 0.779× / 0.780× | 0.941× / 0.923× | 64.80 | 62.24 | 64.79 |
| original38 | 16.94 | 14.03 | 14.94 | 0.847× / 0.831× | 1.026× / 1.033× | 40.37 | 41.05 | 41.59 |
| users100 | 171.88 | 133.31 | 131.74 | 0.884× / 0.667× | 1.106× / 0.885× | 549.28 | 428.65 | 377.79 |
| phrases100 | 413.34 | 298.45 | 260.71 | 0.642× / 0.614× | 0.826× / 0.849× | 686.03 | 494.99 | 445.13 |
| top100 | 487.21 | 370.11 | 295.83 | 0.597× / 0.561× | 0.780× / 0.774× | 752.40 | 523.45 | 449.25 |
| google100 | 725.59 | 576.77 | 436.59 | 0.516× / 0.599× | 0.772× / 0.796× | 1,927.36 | 1,457.23 | 1,365.65 |
| report-Q9-100 | 315.51 | 237.17 | 233.98 | 0.684× / 0.778× | 0.794× / 1.251× | 727.63 | 521.63 | 514.04 |
| report-Q11-100 | 79.89 | 60.42 | 54.17 | 0.648× / 0.664× | 0.924× / 0.903× | 181.40 | 151.41 | 135.87 |
| report-Q14-100 | 616.01 | 533.78 | 488.45 | 0.715× / 0.614× | 0.817× / 0.787× | 1,514.62 | 1,136.31 | 997.59 |
| report-Q15-100 | 646.84 | 456.36 | 381.01 | 0.537× / 0.579× | 0.837× / 0.802× | 1,054.05 | 732.74 | 658.28 |

| Engine | Median CPU sum ms | Kernel ms | Throttled ms | Read MiB | Major faults | Page faults |
|---|---:|---:|---:|---:|---:|---:|
| crew-four | 14,021.5 | 1,711.8 | 0.0 | 0.0 | 0.0 | 1,192,894.5 |
| duck4 | 35,600.2 | 4,682.4 | 0.0 | 4.0 | 0.0 | 2,192,136.0 |
| crew-six | 15,564.9 | 2,072.0 | 0.0 | 0.0 | 0.0 | 1,241,650.5 |
| duck6 | 37,941.6 | 5,488.5 | 0.0 | 6.9 | 0.0 | 2,346,449.0 |
| direct-index-next | 17,795.8 | 2,831.0 | 34.1 | 0.0 | 0.0 | 1,288,378.5 |
| duck8 | 42,102.4 | 6,022.8 | 30.4 | 0.0 | 0.0 | 2,442,548.0 |

### Other 14

| Workers | ZeroLang ms | DuckDB ms | Matched geometric | Matched summed | vs DuckDB 8 summed | vs ZeroLang 8 summed | Queries beating 8 in both orders |
|---|---:|---:|---:|---:|---:|---:|---:|
| 4 | 817.49 | 1,484.60 | 2.090× | 1.816× | 1.264× | 0.703× | 0/14 |
| 6 | 655.06 | 1,124.02 | 1.975× | 1.716× | 1.577× | 0.877× | 3/14 |
| 8 | 574.33 | 1,033.24 | 2.029× | 1.799× | 1.799× | 1.000× | Control |

| Query | ZeroLang 4 ms | 6 ms | 8 ms | 4 vs 8 by order | 6 vs 8 by order | DuckDB 4 ms | 6 ms | 8 ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| check-os | 25.53 | 20.19 | 17.68 | 0.706× / 0.698× | 0.887× / 0.860× | 61.25 | 44.61 | 38.88 |
| check-agent | 25.74 | 20.75 | 18.32 | 0.825× / 0.703× | 0.928× / 0.856× | 62.13 | 47.79 | 44.76 |
| check-language | 26.16 | 21.67 | 18.74 | 0.724× / 0.692× | 0.870× / 0.872× | 75.54 | 54.94 | 49.76 |
| check-source | 8.50 | 8.37 | 8.49 | 0.944× / 1.006× | 0.985× / 1.010× | 15.01 | 13.10 | 13.27 |
| check-visitors | 203.64 | 165.11 | 149.11 | 0.674× / 0.670× | 0.832× / 0.865× | 436.36 | 333.65 | 291.45 |
| check-country | 24.93 | 18.93 | 19.68 | 0.775× / 0.708× | 1.013× / 0.997× | 34.08 | 24.89 | 22.94 |
| check-minor | 28.91 | 23.62 | 26.85 | 0.880× / 0.942× | 1.180× / 1.054× | 35.10 | 25.31 | 23.87 |
| check-pages | 158.22 | 126.12 | 88.20 | 0.576× / 0.589× | 0.711× / 0.705× | 173.91 | 126.86 | 115.00 |
| check-original | 105.56 | 78.10 | 87.55 | 0.734× / 0.833× | 0.970× / 1.092× | 151.06 | 120.94 | 115.53 |
| check-titles | 133.86 | 112.27 | 88.82 | 0.626× / 0.637× | 0.755× / 0.753× | 204.72 | 147.87 | 145.96 |
| check-campaign | 1.91 | 1.78 | 1.85 | 0.978× / 1.003× | 1.027× / 1.066× | 6.34 | 5.89 | 5.95 |
| check-ip | 14.72 | 12.06 | 10.94 | 0.749× / 0.746× | 0.837× / 0.902× | 46.20 | 34.49 | 34.20 |
| check-referer | 50.90 | 39.30 | 30.36 | 0.590× / 0.573× | 0.743× / 0.743× | 148.19 | 112.09 | 99.51 |
| check-prefix | 8.90 | 6.76 | 7.75 | 0.813× / 0.857× | 1.006× / 1.091× | 34.70 | 31.59 | 32.15 |

| Engine | Median CPU sum ms | Kernel ms | Throttled ms | Read MiB | Major faults | Page faults |
|---|---:|---:|---:|---:|---:|---:|
| crew-four | 2,813.4 | 488.3 | 0.0 | 0.0 | 0.0 | 481,313.5 |
| duck4 | 6,069.3 | 1,045.2 | 0.0 | 0.0 | 0.0 | 880,553.5 |
| crew-six | 2,972.7 | 574.4 | 0.0 | 0.0 | 0.0 | 509,810.0 |
| duck6 | 6,373.5 | 1,114.1 | 0.0 | 0.0 | 0.0 | 921,409.5 |
| direct-index-next | 3,579.1 | 783.0 | 0.0 | 0.0 | 0.0 | 537,773.5 |
| duck8 | 6,896.3 | 1,219.9 | 0.0 | 0.0 | 0.0 | 975,272.5 |

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [crew48-a-load](crew48-a-load.csv) | 4,101 | 4,073 | 26,361 | 89 | 618,182 | 607,848 | [Before](crew48-a-load-start.txt) · [After](crew48-a-load-end.txt) |
| [crew48-b-load](crew48-b-load.csv) | 1,085 | 773 | 20,846 | 73 | 388,836 | 382,354 | [Before](crew48-b-load-start.txt) · [After](crew48-b-load-end.txt) |
