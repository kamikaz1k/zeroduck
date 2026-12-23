# direct-index-quiet, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.903× | 561.9 | 971.4 | 1.729× | +76.2 | 1.708× | 2/12 | +81.5 |
| A | All | direct-index-quiet | 1.969× | 558.2 | 971.4 | 1.740× | +72.5 | 1.678× | 3/12 | +97.0 |
| B | All | v47 | 2.006× | 514.3 | 929.2 | 1.807× | +49.7 | 1.786× | 3/12 | +53.3 |
| B | All | direct-index-quiet | 2.056× | 520.2 | 929.2 | 1.786× | +55.7 | 1.790× | 4/12 | +52.2 |
| Both | All | v47 | 1.939× | 532.1 | 938.2 | 1.763× | +63.0 | 1.744× | 5/24 | +67.3 |
| Both | All | direct-index-quiet | 2.026× | 538.9 | 938.2 | 1.741× | +69.8 | 1.755× | 7/24 | +64.8 |

## Paired change from v47

direct-index-quiet won 14 of 24 passes, with a median ratio of 1.013× and a paired time saving of +6.6 ms. 4 passes crossed 2× in the favorable direction and 2 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 17.36 | 40.21 | 18.44 | 0.969× | 0.970× | 0.970× | 2.154× | 9/24 | -1.67 |
| Users by agent | 17.64 | 37.82 | 18.02 | 0.957× | 1.034× | 1.013× | 2.169× | 12/24 | -0.89 |
| Users by language | 18.50 | 45.48 | 18.73 | 1.010× | 1.048× | 1.030× | 2.384× | 15/24 | -4.01 |
| Users by campaign source | 8.29 | 13.36 | 9.01 | 0.972× | 0.967× | 0.970× | 1.415× | 9/24 | +2.33 |
| Top titles by users | 121.97 | 270.03 | 125.73 | 1.071× | 1.011× | 1.025× | 2.234× | 14/24 | -9.29 |
| Country and OS | 20.36 | 24.03 | 18.97 | 1.086× | 1.016× | 1.075× | 1.363× | 14/24 | +6.95 |
| Minor version and OS | 25.77 | 23.06 | 23.23 | 1.043× | 0.939× | 0.974× | 1.018× | 10/24 | +11.70 |
| Original URL and search engine | 95.46 | 98.27 | 102.44 | 0.997× | 1.006× | 1.006× | 1.074× | 12/24 | +53.30 |
| Distinct original URLs | 73.58 | 94.20 | 75.19 | 0.975× | 0.986× | 0.986× | 1.256× | 10/24 | +28.08 |
| Distinct titles | 84.90 | 127.61 | 83.85 | 1.093× | 0.994× | 1.022× | 1.515× | 13/24 | +20.05 |
| Distinct campaigns | 1.94 | 6.87 | 1.84 | 1.051× | 1.020× | 1.032× | 3.651× | 17/24 | -1.60 |
| Distinct client addresses | 11.09 | 30.52 | 9.50 | 1.209× | 1.019× | 1.114× | 3.155× | 19/24 | -5.76 |
| Referer contains www. | 29.57 | 98.81 | 28.83 | 1.096× | 1.015× | 1.049× | 3.325× | 18/24 | -20.58 |
| Original URL starts with https:// | 5.72 | 27.94 | 5.15 | 1.094× | 1.006× | 1.057× | 5.119× | 15/24 | -8.82 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 610.1 | 1588.2 | 554.0 | 1.101× | 2.867× | -240.0 | 3.77 / 10.79 / 3.43 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 579.8 | 1124.8 | 548.6 | 1.057× | 2.050× | -13.8 | 3.58 / 7.54 / 3.33 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 721.2 | 895.5 | 644.9 | 1.118× | 1.389× | +197.2 | 4.55 / 5.90 / 4.02 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 598.3 | 930.3 | 510.2 | 1.173× | 1.823× | +45.0 | 3.73 / 6.25 / 3.16 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 822.8 | 1272.9 | 502.2 | 1.638× | 2.535× | -134.2 | 5.38 / 8.79 / 3.11 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 535.6 | 947.6 | 575.1 | 0.931× | 1.648× | +101.3 | 3.39 / 6.33 / 3.63 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 564.3 | 965.4 | 550.8 | 1.024× | 1.753× | +68.1 | 3.47 / 6.43 / 3.46 | 0.0 / 3.4 / 0.0 |
| A8 | 201 | 1168.9 | 1012.0 | 814.4 | 1.435× | 1.243× | +308.4 | 8.00 / 6.60 / 4.98 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 537.3 | 1086.5 | 636.0 | 0.845× | 1.708× | +92.8 | 3.33 / 7.32 / 4.05 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 553.7 | 944.4 | 589.5 | 0.939× | 1.602× | +117.2 | 3.42 / 6.27 / 3.59 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 501.7 | 895.9 | 695.0 | 0.722× | 1.289× | +247.1 | 3.13 / 5.72 / 4.31 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 761.2 | 993.3 | 629.3 | 1.210× | 1.578× | +132.6 | 4.87 / 6.42 / 3.97 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 487.1 | 877.7 | 485.3 | 1.004× | 1.809× | +46.4 | 3.05 / 5.82 / 3.04 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 509.3 | 1092.0 | 730.8 | 0.697× | 1.494× | +184.8 | 3.20 / 7.33 / 4.53 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 533.5 | 1028.7 | 509.7 | 1.047× | 2.018× | -4.7 | 3.37 / 7.01 / 3.12 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 506.9 | 897.2 | 506.5 | 1.001× | 1.771× | +57.9 | 3.17 / 5.90 / 3.14 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 647.8 | 907.0 | 759.5 | 0.853× | 1.194× | +306.0 | 4.12 / 6.09 / 4.86 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 563.5 | 1203.8 | 533.7 | 1.056× | 2.255× | -68.2 | 3.46 / 8.04 / 3.25 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 517.7 | 971.0 | 525.6 | 0.985× | 1.847× | +40.1 | 3.23 / 6.35 / 3.27 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 516.9 | 888.2 | 505.5 | 1.022× | 1.757× | +61.4 | 3.16 / 5.78 / 3.09 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 617.0 | 929.9 | 678.2 | 0.910× | 1.371× | +213.3 | 3.72 / 6.15 / 4.25 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 678.7 | 1087.9 | 543.3 | 1.249× | 2.002× | -0.7 | 4.16 / 7.21 / 3.32 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 556.7 | 944.1 | 567.3 | 0.981× | 1.664× | +95.3 | 3.38 / 6.26 / 3.48 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 526.0 | 1206.9 | 551.4 | 0.954× | 2.189× | -52.1 | 3.28 / 7.39 / 3.32 | 0.0 / 10.0 / 0.0 |

[Forward](alternate-quiet48-a.csv) · [Reverse](alternate-quiet48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-quiet48-a-load](alternate-quiet48-a-load.csv) | 11 | 151 | 662 | 7 | 17,698 | 17,929 | [Before](alternate-quiet48-a-load-start.txt) · [After](alternate-quiet48-a-load-end.txt) |
| [alternate-quiet48-b-load](alternate-quiet48-b-load.csv) | 127 | 0 | 665 | 6 | 9,613 | 9,621 | [Before](alternate-quiet48-b-load-start.txt) · [After](alternate-quiet48-b-load-end.txt) |
