# publish-sign, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 1.938× | 564.2 | 1018.4 | 1.805× | +55.0 | 1.835× | 5/12 | +57.5 |
| A | All | publish-sign | 2.077× | 535.8 | 1018.4 | 1.901× | +26.6 | 1.806× | 5/12 | +56.4 |
| B | All | v47 | 1.880× | 582.2 | 919.2 | 1.579× | +122.6 | 1.644× | 0/12 | +98.0 |
| B | All | publish-sign | 1.930× | 539.3 | 919.2 | 1.704× | +79.7 | 1.653× | 0/12 | +95.0 |
| Both | All | v47 | 1.905× | 562.5 | 936.9 | 1.666× | +94.1 | 1.670× | 5/24 | +98.0 |
| Both | All | publish-sign | 1.987× | 534.5 | 936.9 | 1.753× | +66.1 | 1.691× | 5/24 | +86.7 |

## Paired change from v47

publish-sign won 13 of 24 passes, with a median ratio of 1.028× and a paired time saving of +18.1 ms. 1 passes crossed 2× in the favorable direction and 1 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 19.04 | 41.30 | 18.14 | 0.997× | 1.028× | 1.012× | 2.263× | 13/24 | -2.51 |
| Users by agent | 18.33 | 38.19 | 18.25 | 1.004× | 0.959× | 0.989× | 2.050× | 11/24 | -0.84 |
| Users by language | 19.24 | 43.71 | 20.05 | 0.982× | 0.944× | 0.959× | 2.335× | 10/24 | -1.80 |
| Users by campaign source | 8.02 | 12.29 | 8.64 | 0.992× | 0.972× | 0.982× | 1.528× | 10/24 | +2.49 |
| Top titles by users | 129.46 | 263.38 | 126.89 | 1.029× | 1.002× | 1.015× | 2.045× | 13/24 | -4.80 |
| Country and OS | 20.88 | 23.73 | 18.96 | 1.036× | 1.051× | 1.036× | 1.264× | 15/24 | +7.09 |
| Minor version and OS | 24.51 | 23.74 | 23.21 | 1.076× | 0.999× | 1.038× | 1.042× | 13/24 | +11.35 |
| Original URL and search engine | 98.75 | 99.74 | 93.14 | 1.001× | 1.089× | 1.031× | 1.096× | 16/24 | +43.28 |
| Distinct original URLs | 78.85 | 99.48 | 75.09 | 1.049× | 1.106× | 1.085× | 1.277× | 16/24 | +25.35 |
| Distinct titles | 92.72 | 129.74 | 82.56 | 1.047× | 1.082× | 1.065× | 1.549× | 16/24 | +17.69 |
| Distinct campaigns | 1.96 | 7.98 | 1.86 | 1.068× | 1.026× | 1.038× | 4.045× | 18/24 | -2.13 |
| Distinct client addresses | 10.41 | 28.71 | 10.34 | 0.969× | 1.009× | 1.004× | 2.707× | 13/24 | -4.02 |
| Referer contains www. | 34.19 | 98.20 | 31.73 | 0.995× | 1.068× | 1.004× | 3.003× | 13/24 | -17.37 |
| Original URL starts with https:// | 6.13 | 26.67 | 5.67 | 1.007× | 1.056× | 1.019× | 4.714× | 13/24 | -7.67 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 519.0 | 1093.8 | 534.8 | 0.970× | 2.045× | -12.1 | 3.24 / 7.38 / 3.30 | 0.0 / 0.0 / 0.0 |
| A2 | 201 | 501.2 | 1038.2 | 507.3 | 0.988× | 2.047× | -11.8 | 3.14 / 6.84 / 3.18 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 704.9 | 1192.8 | 756.4 | 0.932× | 1.577× | +160.0 | 4.52 / 7.85 / 4.76 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 704.5 | 979.8 | 674.2 | 1.045× | 1.453× | +184.3 | 4.32 / 6.48 / 4.28 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 552.2 | 1377.1 | 625.5 | 0.883× | 2.202× | -63.0 | 3.39 / 9.29 / 3.88 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 892.6 | 960.5 | 574.7 | 1.553× | 1.671× | +94.5 | 5.93 / 6.49 / 3.62 | 0.0 / 2.8 / 0.0 |
| A7 | 120 | 868.8 | 966.5 | 531.6 | 1.634× | 1.818× | +48.4 | 5.46 / 6.43 / 3.32 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 523.0 | 1123.4 | 626.1 | 0.835× | 1.794× | +64.4 | 3.27 / 7.46 / 3.98 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 668.4 | 1067.7 | 600.6 | 1.113× | 1.778× | +66.7 | 4.23 / 7.04 / 3.71 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 540.8 | 1233.0 | 509.4 | 1.062× | 2.420× | -107.0 | 3.31 / 7.92 / 3.15 | 0.0 / 0.8 / 0.0 |
| A11 | 210 | 647.4 | 874.6 | 527.3 | 1.228× | 1.659× | +90.0 | 4.03 / 5.76 / 3.28 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 589.1 | 1165.4 | 542.9 | 1.085× | 2.147× | -39.8 | 3.61 / 7.79 / 3.30 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 927.5 | 1264.9 | 705.2 | 1.315× | 1.794× | +72.8 | 6.02 / 8.53 / 4.37 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 570.6 | 993.9 | 621.8 | 0.918× | 1.598× | +124.8 | 3.49 / 6.45 / 3.88 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 565.9 | 988.3 | 577.6 | 0.980× | 1.711× | +83.5 | 3.64 / 6.46 / 3.67 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 694.5 | 895.1 | 549.9 | 1.263× | 1.628× | +102.3 | 4.41 / 5.89 / 3.45 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 607.6 | 1039.1 | 849.2 | 0.716× | 1.224× | +329.6 | 3.73 / 6.83 / 5.49 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 552.6 | 1024.3 | 520.5 | 1.062× | 1.968× | +8.4 | 3.41 / 6.90 / 3.23 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 523.5 | 885.3 | 535.6 | 0.978× | 1.653× | +92.9 | 3.27 / 5.78 / 3.35 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 531.0 | 876.2 | 496.2 | 1.070× | 1.766× | +58.1 | 3.33 / 5.79 / 3.07 | 0.0 / 0.0 / 0.0 |
| B9 | 102 | 893.1 | 883.2 | 534.5 | 1.671× | 1.652× | +92.9 | 5.81 / 5.81 / 3.34 | 0.0 / 5.8 / 0.0 |
| B10 | 120 | 569.5 | 933.0 | 563.6 | 1.010× | 1.655× | +97.1 | 3.53 / 6.14 / 3.53 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 617.6 | 920.5 | 673.8 | 0.917× | 1.366× | +213.5 | 3.65 / 6.05 / 4.10 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 551.1 | 890.5 | 613.0 | 0.899× | 1.453× | +167.7 | 3.43 / 5.89 / 3.91 | 0.0 / 1.6 / 0.0 |

[Forward](alternate-sign48-a.csv) · [Reverse](alternate-sign48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-sign48-a-load](alternate-sign48-a-load.csv) | 30 | 0 | 1,334 | 7 | 15,373 | 16,528 | [Before](alternate-sign48-a-load-start.txt) · [After](alternate-sign48-a-load-end.txt) |
| [alternate-sign48-b-load](alternate-sign48-b-load.csv) | 17 | 0 | 540 | 7 | 17,636 | 15,668 | [Before](alternate-sign48-b-load-start.txt) · [After](alternate-sign48-b-load-end.txt) |
