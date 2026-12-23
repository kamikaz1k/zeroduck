# direct-index, v47 and DuckDB on matched sequences of 14 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

These 14 additional queries read original shards 92–99, with 7,997,497 rows in total. The file contents overlap the full suite. These queries use different columns and combinations. Their results are separate from the original 14 and expanded 18. Both v47 schedules matched independent DuckDB answers before timing.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.113× | 604.4 | 1157.6 | 1.915× | +25.6 | 1.883× | 5/12 | +36.4 |
| A | All | direct-index | 2.065× | 630.8 | 1157.6 | 1.835× | +52.0 | 1.840× | 4/12 | +56.9 |
| B | All | v47 | 1.908× | 545.5 | 951.8 | 1.745× | +69.6 | 1.766× | 0/12 | +63.0 |
| B | All | direct-index | 1.919× | 565.5 | 951.8 | 1.683× | +89.6 | 1.635× | 2/12 | +108.9 |
| Both | All | v47 | 1.973× | 577.9 | 1020.9 | 1.767× | +67.4 | 1.788× | 5/24 | +60.6 |
| Both | All | direct-index | 1.993× | 592.6 | 1020.9 | 1.723× | +82.1 | 1.729× | 6/24 | +86.4 |

## Paired change from v47

direct-index won 10 of 24 passes, with a median ratio of 0.955× and a paired time saving of -27.9 ms. 3 passes crossed 2× in the favorable direction and 2 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Users by OS | 19.53 | 41.35 | 21.50 | 0.857× | 1.032× | 0.987× | 2.005× | 12/24 | +0.82 |
| Users by agent | 20.59 | 38.20 | 20.75 | 0.973× | 1.029× | 1.016× | 2.027× | 12/24 | +1.65 |
| Users by language | 21.84 | 44.99 | 21.45 | 0.962× | 0.886× | 0.939× | 2.289× | 10/24 | -1.04 |
| Users by campaign source | 9.05 | 12.77 | 9.14 | 1.092× | 0.904× | 0.991× | 1.410× | 12/24 | +2.76 |
| Top titles by users | 138.84 | 294.58 | 135.24 | 0.954× | 0.987× | 0.954× | 2.183× | 11/24 | -12.05 |
| Country and OS | 20.46 | 25.85 | 19.96 | 1.011× | 0.973× | 0.973× | 1.266× | 11/24 | +7.03 |
| Minor version and OS | 25.20 | 25.96 | 24.21 | 0.901× | 1.147× | 0.982× | 1.043× | 12/24 | +11.23 |
| Original URL and search engine | 109.09 | 117.69 | 109.11 | 1.039× | 0.981× | 1.007× | 1.009× | 13/24 | +50.27 |
| Distinct original URLs | 76.32 | 99.40 | 86.43 | 0.950× | 0.976× | 0.961× | 1.215× | 9/24 | +36.72 |
| Distinct titles | 87.09 | 140.73 | 94.73 | 0.946× | 1.015× | 1.008× | 1.553× | 13/24 | +24.37 |
| Distinct campaigns | 2.02 | 7.72 | 1.98 | 0.935× | 1.107× | 1.040× | 3.901× | 15/24 | -1.88 |
| Distinct client addresses | 10.34 | 32.28 | 10.42 | 0.985× | 0.994× | 0.989× | 3.140× | 12/24 | -5.72 |
| Referer contains www. | 31.86 | 108.90 | 32.33 | 0.998× | 0.998× | 0.998× | 3.452× | 12/24 | -22.12 |
| Original URL starts with https:// | 5.59 | 30.43 | 5.32 | 1.021× | 1.026× | 1.026× | 5.137× | 15/24 | -9.89 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 948.5 | 1922.3 | 993.6 | 0.955× | 1.935× | +32.5 | 6.22 / 13.24 / 6.26 | 0.0 / 1.7 / 0.0 |
| A2 | 201 | 513.6 | 1590.4 | 530.7 | 0.968× | 2.997× | -264.5 | 3.20 / 10.28 / 3.27 | 0.0 / 0.0 / 0.0 |
| A3 | 012 | 798.1 | 1097.2 | 640.2 | 1.247× | 1.714× | +91.6 | 4.97 / 7.35 / 3.92 | 0.0 / 0.0 / 0.0 |
| A4 | 021 | 539.7 | 2531.2 | 570.8 | 0.945× | 4.434× | -694.7 | 3.32 / 17.60 / 3.53 | 0.0 / 0.0 / 0.0 |
| A5 | 210 | 641.2 | 1021.3 | 762.3 | 0.841× | 1.340× | +251.7 | 4.02 / 6.90 / 4.80 | 0.0 / 0.0 / 0.0 |
| A6 | 102 | 624.6 | 1186.0 | 532.6 | 1.173× | 2.227× | -60.3 | 3.75 / 7.93 / 3.28 | 0.0 / 0.0 / 0.0 |
| A7 | 120 | 1118.5 | 1015.5 | 708.6 | 1.578× | 1.433× | +200.8 | 6.77 / 6.66 / 4.45 | 0.0 / 0.0 / 0.0 |
| A8 | 201 | 596.0 | 1904.5 | 577.4 | 1.032× | 3.298× | -374.8 | 3.66 / 12.22 / 3.54 | 0.0 / 0.0 / 0.0 |
| A9 | 012 | 623.3 | 1990.0 | 1019.1 | 0.612× | 1.953× | +24.1 | 3.83 / 12.84 / 6.15 | 0.0 / 0.0 / 0.0 |
| A10 | 021 | 637.5 | 1110.0 | 636.2 | 1.002× | 1.745× | +81.2 | 3.98 / 7.51 / 3.86 | 0.0 / 0.0 / 0.0 |
| A11 | 210 | 619.9 | 1157.4 | 1226.0 | 0.506× | 0.944× | +647.3 | 3.78 / 7.83 / 7.37 | 0.0 / 0.0 / 0.0 |
| A12 | 102 | 602.4 | 1027.2 | 814.5 | 0.740× | 1.261× | +300.9 | 3.69 / 6.96 / 5.19 | 0.0 / 0.0 / 0.0 |
| B1 | 021 | 558.3 | 950.4 | 886.3 | 0.630× | 1.072× | +411.1 | 3.39 / 6.40 / 5.75 | 0.0 / 0.0 / 0.0 |
| B2 | 210 | 665.9 | 1011.9 | 629.7 | 1.057× | 1.607× | +123.8 | 4.05 / 6.72 / 3.73 | 0.0 / 0.0 / 0.0 |
| B3 | 102 | 530.1 | 967.5 | 554.7 | 0.956× | 1.744× | +71.0 | 3.35 / 6.44 / 3.41 | 0.0 / 0.0 / 0.0 |
| B4 | 120 | 544.6 | 962.0 | 583.1 | 0.934× | 1.650× | +102.1 | 3.32 / 6.41 / 3.46 | 0.0 / 0.0 / 0.0 |
| B5 | 201 | 520.8 | 1007.1 | 511.3 | 1.019× | 1.970× | +7.7 | 3.23 / 6.70 / 3.16 | 0.0 / 0.0 / 0.0 |
| B6 | 012 | 539.6 | 1032.1 | 637.1 | 0.847× | 1.620× | +121.0 | 3.33 / 6.87 / 3.99 | 0.0 / 0.0 / 0.0 |
| B7 | 021 | 520.8 | 951.4 | 591.4 | 0.881× | 1.609× | +115.7 | 3.22 / 6.20 / 3.72 | 0.0 / 0.0 / 0.0 |
| B8 | 210 | 619.9 | 1122.0 | 486.8 | 1.274× | 2.305× | -74.3 | 3.88 / 7.51 / 3.06 | 0.0 / 5.8 / 0.0 |
| B9 | 102 | 1087.1 | 1788.4 | 647.2 | 1.680× | 2.763× | -247.0 | 6.63 / 11.80 / 3.91 | 0.0 / 0.0 / 0.0 |
| B10 | 120 | 529.8 | 934.9 | 583.9 | 0.907× | 1.601× | +116.4 | 3.26 / 6.21 / 3.61 | 0.0 / 0.0 / 0.0 |
| B11 | 201 | 616.3 | 946.7 | 931.2 | 0.662× | 1.017× | +457.8 | 3.79 / 6.29 / 6.11 | 0.0 / 0.0 / 0.0 |
| B12 | 012 | 718.1 | 1157.1 | 585.4 | 1.227× | 1.977× | +6.8 | 4.55 / 7.82 / 3.55 | 0.0 / 0.0 / 0.0 |

[Forward](alternate-direct-list48-a.csv) · [Reverse](alternate-direct-list48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [alternate-direct-list48-a-load](alternate-direct-list48-a-load.csv) | 146 | 227 | 2,400 | 10 | 40,997 | 42,237 | [Before](alternate-direct-list48-a-load-start.txt) · [After](alternate-direct-list48-a-load-end.txt) |
| [alternate-direct-list48-b-load](alternate-direct-list48-b-load.csv) | 38 | 66 | 961 | 7 | 22,277 | 20,759 | [Before](alternate-direct-list48-b-load-start.txt) · [After](alternate-direct-list48-b-load-end.txt) |
