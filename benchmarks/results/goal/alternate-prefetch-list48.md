# direct-index-next, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.953× | 580.8 | 953.3 | 1.641× | +104.1 | 1.723× | 4/12 | +74.2 |
| A | All | direct-index-next | 1.930× | 579.5 | 953.3 | 1.645× | +102.8 | 1.498× | 1/12 | +183.4 |
| B | All | v47 | 2.058× | 560.9 | 995.1 | 1.774× | +63.3 | 1.861× | 3/12 | +42.0 |
| B | All | direct-index-next | 2.055× | 548.5 | 995.1 | 1.814× | +50.9 | 1.760× | 2/12 | +69.3 |
| Both | All | v47 | 2.015× | 567.8 | 971.2 | 1.710× | +82.2 | 1.819× | 7/24 | +49.6 |
| Both | All | direct-index-next | 2.005× | 553.4 | 971.2 | 1.755× | +67.8 | 1.668× | 3/24 | +94.8 |

## Paired change from v47

direct-index-next won 11 of 24 passes, with a median ratio of 0.957× and a paired time saving of -34.7 ms. 1 passes crossed 2× in the favorable direction and 5 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 17.62 | 40.52 | 17.86 | 1.019× | 0.960× | 0.971× | 2.318× | 10/24 | -2.40 |
| Users by agent | 17.54 | 42.85 | 17.56 | 1.009× | 0.995× | 1.001× | 2.352× | 12/24 | -3.86 |
| Users by language | 20.12 | 52.78 | 18.29 | 1.072× | 1.042× | 1.055× | 2.793× | 17/24 | -8.10 |
| Users by campaign source | 8.47 | 15.61 | 7.98 | 0.971× | 1.145× | 1.051× | 1.834× | 14/24 | +0.18 |
| Top titles by users | 136.43 | 277.89 | 127.67 | 1.072× | 1.066× | 1.072× | 2.241× | 15/24 | -11.27 |
| Country and OS | 20.49 | 23.03 | 21.12 | 0.966× | 1.072× | 0.981× | 1.110× | 11/24 | +9.61 |
| Minor version and OS | 25.54 | 23.54 | 24.59 | 1.061× | 1.131× | 1.061× | 1.056× | 16/24 | +12.82 |
| Original URL and search engine | 104.33 | 104.04 | 99.58 | 1.090× | 0.969× | 1.001× | 1.015× | 12/24 | +47.57 |
| Distinct original URLs | 79.67 | 100.46 | 76.13 | 1.012× | 1.007× | 1.011× | 1.238× | 14/24 | +25.90 |
| Distinct titles | 88.07 | 131.23 | 91.20 | 0.862× | 0.951× | 0.944× | 1.411× | 5/24 | +25.58 |
| Distinct campaigns | 1.96 | 6.99 | 1.98 | 1.031× | 0.953× | 0.998× | 3.473× | 12/24 | -1.51 |
| Distinct client addresses | 10.57 | 29.36 | 10.09 | 1.048× | 1.005× | 1.044× | 2.847× | 14/24 | -4.59 |
| Referer contains www. | 31.66 | 95.97 | 33.47 | 1.013× | 0.928× | 0.960× | 2.865× | 11/24 | -14.51 |
| Original URL starts with https:// | 5.36 | 26.97 | 5.91 | 0.939× | 0.941× | 0.941× | 4.591× | 7/24 | -7.58 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 605.7 | 896.7 | 494.7 | 1.224× | 1.813× | +46.3 | 3.78 / 6.00 / 3.10 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 586.4 | 1385.9 | 507.0 | 1.156× | 2.733× | -185.9 | 3.66 / 9.53 / 3.19 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 593.8 | 1096.0 | 1082.3 | 0.549× | 1.013× | +534.3 | 3.70 / 7.28 / 6.72 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 576.9 | 1223.2 | 1463.0 | 0.394× | 0.836× | +851.4 | 3.56 / 8.21 / 10.03 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 710.4 | 994.9 | 683.8 | 1.039× | 1.455× | +186.4 | 4.43 / 6.64 / 4.16 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 574.9 | 1284.9 | 833.7 | 0.690× | 1.541× | +191.2 | 3.43 / 8.74 / 5.53 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 553.9 | 964.8 | 536.5 | 1.032× | 1.798× | +54.1 | 3.40 / 6.40 / 3.29 | 0.0 / 6.6 / 0.0 |
| A8 | 201 | 1019.9 | 929.5 | 1068.3 | 0.955× | 0.870× | +603.6 | 6.74 / 6.11 / 6.91 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 655.0 | 933.4 | 572.6 | 1.144× | 1.630× | +105.9 | 3.97 / 6.23 / 3.56 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 592.7 | 858.2 | 515.4 | 1.150× | 1.665× | +86.3 | 3.68 / 5.69 / 3.15 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 519.4 | 885.0 | 622.9 | 0.834× | 1.421× | +180.4 | 3.24 / 5.83 / 3.84 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 639.7 | 1664.0 | 1168.2 | 0.548× | 1.424× | +336.2 | 3.99 / 11.49 / 7.70 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 494.5 | 1230.5 | 623.2 | 0.794× | 1.975× | +7.9 | 3.12 / 8.25 / 3.95 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 619.8 | 1199.9 | 689.7 | 0.899× | 1.740× | +89.8 | 3.85 / 8.02 / 4.28 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 651.1 | 1016.1 | 608.0 | 1.071× | 1.671× | +99.9 | 3.97 / 6.67 / 3.79 | 0.0 / 10.0 / 0.0 |
| B4 | 120 | 601.2 | 1118.4 | 961.7 | 0.625× | 1.163× | +402.5 | 3.64 / 7.39 / 6.35 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 601.1 | 1130.5 | 492.8 | 1.220× | 2.294× | -72.4 | 3.80 / 7.55 / 3.12 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 544.0 | 1107.2 | 590.7 | 0.921× | 1.874× | +37.1 | 3.27 / 7.37 / 3.65 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 579.0 | 1243.3 | 520.7 | 1.112× | 2.388× | -100.9 | 3.66 / 8.21 / 3.20 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 608.8 | 1133.4 | 586.1 | 1.039× | 1.934× | +19.4 | 3.69 / 7.43 / 3.61 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 580.6 | 894.3 | 676.8 | 0.858× | 1.321× | +229.7 | 3.53 / 5.98 / 4.39 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 828.3 | 953.0 | 535.1 | 1.548× | 1.781× | +58.7 | 5.43 / 6.42 / 3.35 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 531.0 | 947.3 | 553.6 | 0.959× | 1.711× | +80.0 | 3.29 / 6.23 / 3.43 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 515.5 | 923.8 | 685.7 | 0.752× | 1.347× | +223.8 | 3.19 / 6.18 / 4.44 | 0.0 / 0.0 / 0.0 |

[Forward](alternate-prefetch-list48-a.csv) · [Reverse](alternate-prefetch-list48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-prefetch-list48-a-load](alternate-prefetch-list48-a-load.csv) | 25 | 77 | 1,048 | 10 | 21,122 | 21,396 | [Before](alternate-prefetch-list48-a-load-start.txt) · [After](alternate-prefetch-list48-a-load-end.txt) |
| [alternate-prefetch-list48-b-load](alternate-prefetch-list48-b-load.csv) | 33 | 0 | 649 | 6 | 17,151 | 15,538 | [Before](alternate-prefetch-list48-b-load-start.txt) · [After](alternate-prefetch-list48-b-load-end.txt) |
