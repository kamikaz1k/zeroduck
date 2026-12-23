# counter-two, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.915× | 625.1 | 1072.3 | 1.716× | +88.9 | 1.688× | 2/12 | +94.1 |
| A | All | counter-two | 2.056× | 596.3 | 1072.3 | 1.798× | +60.2 | 1.793× | 4/12 | +58.7 |
| B | All | v47 | 1.927× | 621.1 | 1047.4 | 1.687× | +97.3 | 1.552× | 1/12 | +154.6 |
| B | All | counter-two | 1.855× | 634.4 | 1047.4 | 1.651× | +110.7 | 1.602× | 0/12 | +130.1 |
| Both | All | v47 | 1.916× | 623.1 | 1047.3 | 1.681× | +99.4 | 1.624× | 3/24 | +119.2 |
| Both | All | counter-two | 1.986× | 611.8 | 1047.3 | 1.712× | +88.1 | 1.660× | 4/24 | +103.1 |

## Paired change from v47

counter-two won 11 of 24 passes, with a median ratio of 0.990× and a paired time saving of -6.2 ms. 3 passes crossed 2× in the favorable direction and 2 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 21.32 | 42.48 | 21.95 | 1.020× | 0.936× | 0.960× | 2.140× | 11/24 | +0.71 |
| Users by agent | 20.05 | 41.52 | 21.86 | 0.998× | 0.887× | 0.927× | 2.061× | 10/24 | +1.10 |
| Users by language | 21.82 | 48.08 | 22.76 | 1.016× | 0.949× | 1.001× | 2.186× | 12/24 | -1.28 |
| Users by campaign source | 9.33 | 13.11 | 9.36 | 1.043× | 0.989× | 1.043× | 1.392× | 13/24 | +2.80 |
| Top titles by users | 152.61 | 297.79 | 148.46 | 1.000× | 0.922× | 0.977× | 2.059× | 10/24 | -0.44 |
| Country and OS | 19.97 | 25.22 | 18.11 | 1.086× | 1.039× | 1.067× | 1.306× | 16/24 | +5.50 |
| Minor version and OS | 28.45 | 25.22 | 19.84 | 1.372× | 1.293× | 1.324× | 1.243× | 19/24 | +7.23 |
| Original URL and search engine | 110.08 | 109.84 | 108.48 | 1.107× | 0.963× | 1.051× | 1.012× | 14/24 | +53.56 |
| Distinct original URLs | 87.96 | 99.39 | 87.21 | 1.062× | 0.997× | 1.015× | 1.147× | 13/24 | +37.52 |
| Distinct titles | 98.28 | 157.08 | 99.91 | 1.064× | 0.914× | 0.934× | 1.510× | 8/24 | +21.37 |
| Distinct campaigns | 2.09 | 8.90 | 2.08 | 1.052× | 0.873× | 0.967× | 4.149× | 10/24 | -2.37 |
| Distinct client addresses | 11.39 | 32.54 | 11.34 | 1.077× | 0.972× | 1.010× | 2.907× | 14/24 | -4.93 |
| Referer contains www. | 33.17 | 116.00 | 33.90 | 1.055× | 0.934× | 0.959× | 3.261× | 11/24 | -24.10 |
| Original URL starts with https:// | 6.55 | 30.11 | 6.53 | 1.098× | 0.938× | 1.008× | 4.796× | 12/24 | -8.53 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 560.0 | 1101.6 | 568.6 | 0.985× | 1.937× | +17.8 | 3.48 / 7.27 / 3.52 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 617.5 | 1011.6 | 566.4 | 1.090× | 1.786× | +60.6 | 3.88 / 6.68 / 3.52 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 552.5 | 1011.2 | 748.7 | 0.738× | 1.351× | +243.1 | 3.43 / 6.62 / 4.84 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 590.6 | 2954.9 | 574.1 | 1.029× | 5.147× | -903.4 | 3.69 / 20.42 / 3.61 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 1643.4 | 1103.4 | 667.0 | 2.464× | 1.654× | +115.3 | 10.96 / 7.37 / 4.14 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 1797.9 | 2389.6 | 730.0 | 2.463× | 3.273× | -464.8 | 11.86 / 15.02 / 4.64 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 632.2 | 1315.5 | 862.4 | 0.733× | 1.525× | +204.7 | 3.83 / 8.95 / 5.58 | 0.0 / 6.8 / 0.0 |
| A8 | 201 | 1005.8 | 1006.5 | 598.5 | 1.681× | 1.682× | +95.3 | 6.88 / 6.79 / 3.62 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 586.0 | 1018.8 | 566.2 | 1.035× | 1.799× | +56.8 | 3.56 / 6.64 / 3.44 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 613.3 | 973.1 | 679.2 | 0.903× | 1.433× | +192.7 | 3.67 / 6.47 / 4.15 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 1615.5 | 1217.1 | 583.8 | 2.767× | 2.085× | -24.7 | 10.73 / 7.79 / 3.55 | 0.0 / 10.0 / 0.0 |
| A12 | 102 | 753.5 | 1442.5 | 587.2 | 1.283× | 2.457× | -134.1 | 4.88 / 9.94 / 3.57 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 629.1 | 1084.6 | 634.2 | 0.992× | 1.710× | +91.9 | 3.94 / 7.25 / 3.91 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 657.2 | 954.4 | 572.9 | 1.147× | 1.666× | +95.7 | 3.94 / 6.28 / 3.42 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 604.4 | 1026.2 | 623.6 | 0.969× | 1.646× | +110.5 | 3.74 / 6.84 / 3.79 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 867.2 | 1023.7 | 962.0 | 0.902× | 1.064× | +450.1 | 5.51 / 6.80 / 6.20 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 1687.3 | 1247.3 | 1035.3 | 1.630× | 1.205× | +411.6 | 11.65 / 8.20 / 6.76 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 954.3 | 1119.9 | 591.8 | 1.613× | 1.893× | +31.8 | 6.47 / 7.33 / 3.73 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 730.4 | 1091.8 | 765.0 | 0.955× | 1.427× | +219.1 | 4.72 / 7.25 / 4.79 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 609.4 | 1114.7 | 694.6 | 0.877× | 1.605× | +137.2 | 3.76 / 7.41 / 4.31 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 566.6 | 1140.4 | 573.8 | 0.987× | 1.987× | +3.6 | 3.52 / 7.55 / 3.42 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 780.6 | 1164.8 | 876.7 | 0.890× | 1.329× | +294.3 | 4.83 / 7.75 / 5.72 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 662.3 | 1066.1 | 1280.5 | 0.517× | 0.833× | +747.5 | 4.10 / 6.98 / 8.23 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 587.4 | 979.9 | 612.9 | 0.958× | 1.599× | +123.0 | 3.63 / 6.55 / 3.68 | 0.0 / 0.0 / 0.0 |

[Forward](alternate-counter48-a.csv) · [Reverse](alternate-counter48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-counter48-a-load](alternate-counter48-a-load.csv) | 9 | 0 | 1,558 | 7 | 36,703 | 35,832 | [Before](alternate-counter48-a-load-start.txt) · [After](alternate-counter48-a-load-end.txt) |
| [alternate-counter48-b-load](alternate-counter48-b-load.csv) | 7 | 0 | 871 | 7 | 22,094 | 22,089 | [Before](alternate-counter48-b-load-start.txt) · [After](alternate-counter48-b-load-end.txt) |
