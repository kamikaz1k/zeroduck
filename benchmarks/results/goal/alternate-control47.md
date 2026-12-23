# control-copy, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

The two ZeroLang executables are byte-identical. Their differences measure variation under this particular schedule.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.880× | 696.2 | 1191.5 | 1.712× | +100.4 | 1.688× | 1/6 | +97.8 |
| A | All | control-copy | 1.874× | 724.0 | 1191.5 | 1.646× | +128.2 | 1.360× | 1/6 | +319.9 |
| B | All | v47 | 1.836× | 725.8 | 1122.2 | 1.546× | +164.7 | 1.442× | 0/6 | +209.1 |
| B | All | control-copy | 1.967× | 615.7 | 1122.2 | 1.823× | +54.5 | 1.744× | 1/6 | +84.8 |
| Both | All | v47 | 1.868× | 701.6 | 1124.4 | 1.603× | +139.4 | 1.637× | 1/12 | +137.9 |
| Both | All | control-copy | 1.931× | 647.5 | 1124.4 | 1.736× | +85.4 | 1.675× | 2/12 | +103.9 |

## Paired change from v47

control-copy won 7 of 12 passes, with a median ratio of 1.024× and a paired time saving of +14.9 ms. 1 passes crossed 2× in the favorable direction and 0 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 24.83 | 48.10 | 19.43 | 1.013× | 1.494× | 1.232× | 2.587× | 9/12 | -4.62 |
| Users by agent | 26.76 | 43.22 | 18.62 | 1.292× | 1.670× | 1.348× | 2.421× | 10/12 | -2.99 |
| Users by language | 24.60 | 53.44 | 21.38 | 1.014× | 1.355× | 1.050× | 2.460× | 7/12 | -5.34 |
| Users by campaign source | 9.86 | 14.81 | 8.95 | 1.043× | 1.358× | 1.100× | 1.526× | 7/12 | +1.55 |
| Top titles by users | 162.42 | 365.43 | 140.00 | 0.853× | 1.484× | 0.951× | 2.164× | 5/12 | -42.72 |
| Country and OS | 22.32 | 26.15 | 19.99 | 0.778× | 1.291× | 0.989× | 1.640× | 5/12 | +6.92 |
| Minor version and OS | 29.42 | 26.67 | 27.90 | 0.977× | 1.036× | 0.983× | 1.023× | 6/12 | +14.57 |
| Original URL and search engine | 136.85 | 116.23 | 113.15 | 0.992× | 1.262× | 1.084× | 1.028× | 8/12 | +55.03 |
| Distinct original URLs | 98.47 | 111.77 | 88.17 | 0.888× | 1.430× | 1.043× | 1.141× | 7/12 | +32.28 |
| Distinct titles | 108.41 | 141.66 | 123.91 | 0.869× | 0.887× | 0.885× | 1.131× | 3/12 | +53.08 |
| Distinct campaigns | 2.63 | 8.99 | 2.36 | 1.239× | 0.900× | 1.002× | 3.166× | 6/12 | -2.13 |
| Distinct client addresses | 11.61 | 34.67 | 13.08 | 1.115× | 0.763× | 0.915× | 2.620× | 5/12 | -4.26 |
| Referer contains www. | 36.36 | 104.61 | 43.54 | 0.905× | 0.815× | 0.819× | 2.496× | 2/12 | -8.76 |
| Original URL starts with https:// | 7.08 | 28.61 | 7.07 | 0.878× | 0.733× | 0.747× | 4.266× | 4/12 | -7.24 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 938.6 | 1337.3 | 1332.4 | 0.704× | 1.004× | +663.7 | 6.23 / 9.05 / 7.90 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 589.0 | 1177.4 | 717.9 | 0.820× | 1.640× | +129.2 | 3.61 / 7.91 / 4.53 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 742.1 | 1519.6 | 622.2 | 1.193× | 2.442× | -137.6 | 4.62 / 10.34 / 3.87 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 557.8 | 927.4 | 557.2 | 1.001× | 1.664× | +93.5 | 3.48 / 6.15 / 3.41 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 710.7 | 1218.2 | 1845.8 | 0.385× | 0.660× | +1236.7 | 4.40 / 8.22 / 10.02 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 865.6 | 1196.4 | 1108.8 | 0.781× | 1.079× | +510.5 | 5.33 / 8.25 / 7.21 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 741.5 | 944.1 | 543.9 | 1.363× | 1.736× | +71.8 | 4.75 / 6.30 / 3.41 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 874.1 | 1064.7 | 588.8 | 1.485× | 1.808× | +56.4 | 5.54 / 7.06 / 3.64 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 1302.4 | 1557.2 | 888.6 | 1.466× | 1.752× | +110.0 | 8.39 / 10.42 / 5.78 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 661.5 | 1216.2 | 902.2 | 0.733× | 1.348× | +294.1 | 4.22 / 8.01 / 5.77 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 653.3 | 1052.8 | 624.2 | 1.047× | 1.687× | +97.8 | 4.11 / 6.99 / 3.76 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 1132.7 | 1967.7 | 563.2 | 2.011× | 3.494× | -420.7 | 6.46 / 13.43 / 3.43 | 0.0 / 0.0 / 0.0 |

[Forward](alternate-control47-a.csv) · [Reverse](alternate-control47-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-control47-a-load](alternate-control47-a-load.csv) | 52 | 0 | 875 | 6 | 24,119 | 22,075 | [Before](alternate-control47-a-load-start.txt) · [After](alternate-control47-a-load-end.txt) |
| [alternate-control47-b-load](alternate-control47-b-load.csv) | 43 | 0 | 717 | 9 | 21,131 | 22,346 | [Before](alternate-control47-b-load-start.txt) · [After](alternate-control47-b-load-end.txt) |
