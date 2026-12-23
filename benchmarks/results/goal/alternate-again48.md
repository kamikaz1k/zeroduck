# direct-index-next, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.919× | 619.3 | 989.5 | 1.598× | +124.5 | 1.580× | 2/12 | +146.7 |
| A | All | direct-index-next | 2.061× | 563.1 | 989.5 | 1.757× | +68.3 | 1.776× | 3/12 | +63.5 |
| B | All | v47 | 2.061× | 580.8 | 1001.1 | 1.724× | +80.3 | 1.786× | 4/12 | +64.4 |
| B | All | direct-index-next | 2.156× | 537.1 | 1001.1 | 1.864× | +36.5 | 1.873× | 5/12 | +34.2 |
| Both | All | v47 | 1.970× | 598.3 | 982.7 | 1.642× | +107.0 | 1.669× | 6/24 | +105.7 |
| Both | All | direct-index-next | 2.072× | 543.7 | 982.7 | 1.807× | +52.3 | 1.862× | 8/24 | +38.4 |

## Paired change from v47

direct-index-next won 16 of 24 passes, with a median ratio of 1.072× and a paired time saving of +45.2 ms. 3 passes crossed 2× in the favorable direction and 1 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 18.41 | 45.46 | 17.45 | 1.213× | 1.055× | 1.059× | 2.477× | 17/24 | -5.28 |
| Users by agent | 18.14 | 38.74 | 17.56 | 0.993× | 1.027× | 1.010× | 2.220× | 13/24 | -1.81 |
| Users by language | 20.48 | 46.53 | 18.80 | 1.009× | 1.119× | 1.083× | 2.381× | 17/24 | -4.47 |
| Users by campaign source | 8.10 | 13.55 | 7.86 | 1.014× | 1.019× | 1.019× | 1.628× | 14/24 | +1.09 |
| Top titles by users | 130.80 | 278.64 | 124.52 | 0.963× | 1.024× | 1.012× | 2.197× | 13/24 | -14.80 |
| Country and OS | 22.51 | 24.01 | 18.18 | 1.128× | 1.261× | 1.206× | 1.442× | 18/24 | +6.18 |
| Minor version and OS | 27.59 | 25.67 | 25.42 | 0.952× | 1.075× | 1.051× | 1.110× | 15/24 | +12.59 |
| Original URL and search engine | 125.61 | 110.83 | 101.59 | 1.164× | 1.092× | 1.139× | 1.142× | 17/24 | +46.17 |
| Distinct original URLs | 86.45 | 101.56 | 81.39 | 1.125× | 1.073× | 1.110× | 1.207× | 15/24 | +30.60 |
| Distinct titles | 91.91 | 137.50 | 84.78 | 0.984× | 0.987× | 0.984× | 1.564× | 10/24 | +16.03 |
| Distinct campaigns | 2.03 | 7.68 | 1.99 | 1.090× | 0.988× | 0.999× | 3.659× | 12/24 | -1.85 |
| Distinct client addresses | 10.60 | 29.12 | 9.56 | 1.091× | 1.031× | 1.046× | 2.877× | 16/24 | -5.00 |
| Referer contains www. | 30.03 | 95.67 | 29.43 | 1.045× | 1.003× | 1.017× | 3.190× | 16/24 | -18.41 |
| Original URL starts with https:// | 5.67 | 27.70 | 5.15 | 1.082× | 0.982× | 0.999× | 4.941× | 12/24 | -8.70 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 623.7 | 1563.2 | 660.1 | 0.945× | 2.368× | -121.4 | 3.94 / 10.66 / 4.05 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 771.8 | 1175.3 | 793.4 | 0.973× | 1.481× | +205.7 | 4.87 / 7.73 / 4.98 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 675.1 | 946.5 | 560.6 | 1.204× | 1.688× | +87.3 | 4.23 / 6.32 / 3.48 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 589.2 | 1160.6 | 513.4 | 1.148× | 2.261× | -66.9 | 3.72 / 7.69 / 3.24 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 657.1 | 860.0 | 642.4 | 1.023× | 1.339× | +212.4 | 4.06 / 5.69 / 4.15 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 722.3 | 931.9 | 488.4 | 1.479× | 1.908× | +22.4 | 4.44 / 6.15 / 3.08 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 490.6 | 962.5 | 596.5 | 0.822× | 1.614× | +115.2 | 3.06 / 6.35 / 3.71 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 603.4 | 988.5 | 534.0 | 1.130× | 1.851× | +39.8 | 3.80 / 6.37 / 3.34 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 2219.7 | 1089.0 | 581.0 | 3.821× | 1.874× | +36.5 | 15.27 / 7.25 / 3.54 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 601.0 | 997.7 | 779.4 | 0.771× | 1.280× | +280.5 | 3.66 / 6.57 / 4.94 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 1225.4 | 1065.4 | 626.0 | 1.957× | 1.702× | +93.3 | 7.33 / 7.23 / 3.99 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 645.0 | 2081.4 | 749.7 | 0.860× | 2.776× | -291.0 | 3.96 / 14.71 / 4.89 | 0.0 / 6.2 / 0.0 |
| B1 | 021 | 873.0 | 910.8 | 526.7 | 1.658× | 1.729× | +71.3 | 5.69 / 6.04 / 3.29 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 570.0 | 1113.9 | 595.9 | 0.957× | 1.869× | +38.9 | 3.53 / 7.47 / 3.85 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 613.6 | 993.6 | 582.1 | 1.054× | 1.707× | +85.3 | 3.84 / 6.60 / 3.57 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 627.5 | 922.1 | 534.8 | 1.173× | 1.724× | +73.8 | 4.00 / 5.97 / 3.31 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 751.3 | 928.7 | 494.9 | 1.518× | 1.876× | +30.6 | 4.72 / 6.08 / 3.08 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 528.9 | 1172.2 | 1298.8 | 0.407× | 0.903× | +712.7 | 3.28 / 7.87 / 8.13 | 0.0 / 0.8 / 0.0 |
| B7 | 021 | 717.0 | 1443.5 | 658.2 | 1.089× | 2.193× | -63.5 | 4.49 / 9.46 / 3.91 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 541.4 | 1139.2 | 553.3 | 0.978× | 2.059× | -16.2 | 3.33 / 7.57 / 3.41 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 524.1 | 1121.1 | 510.9 | 1.026× | 2.194× | -49.7 | 3.21 / 7.53 / 3.17 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 534.7 | 966.9 | 521.4 | 1.026× | 1.854× | +37.9 | 3.32 / 6.33 / 3.32 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 655.4 | 1155.7 | 522.3 | 1.255× | 2.213× | -55.6 | 3.95 / 7.85 / 3.17 | 0.0 / 6.8 / 0.0 |
| B12 | 012 | 724.8 | 1216.0 | 594.5 | 1.219× | 2.045× | -13.5 | 4.50 / 8.02 / 3.63 | 0.0 / 0.0 / 0.0 |

[Forward](alternate-again48-a.csv) · [Reverse](alternate-again48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-again48-a-load](alternate-again48-a-load.csv) | 16 | 0 | 1,604 | 8 | 29,691 | 29,023 | [Before](alternate-again48-a-load-start.txt) · [After](alternate-again48-a-load-end.txt) |
| [alternate-again48-b-load](alternate-again48-b-load.csv) | 18 | 0 | 767 | 6 | 15,292 | 17,006 | [Before](alternate-again48-b-load-start.txt) · [After](alternate-again48-b-load-end.txt) |
