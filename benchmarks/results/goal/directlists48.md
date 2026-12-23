# direct-index, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.186× | 4586.8 | 7650.0 | 1.668× | +761.8 | 1.729× | 2/12 | +627.8 |
| A | All | direct-index | 2.176× | 4105.7 | 7650.0 | 1.863× | +280.7 | 1.786× | 4/12 | +440.4 |
| A | Core | v47 | 2.430× | 2849.9 | 4769.4 | 1.674× | +465.2 | 1.960× | 6/12 | +52.0 |
| A | Core | direct-index | 2.267× | 2700.1 | 4769.4 | 1.766× | +315.4 | 1.794× | 5/12 | +322.7 |
| A | Added | v47 | 1.508× | 1736.9 | 2880.6 | 1.658× | +296.6 | 1.579× | 3/12 | +409.5 |
| A | Added | direct-index | 1.887× | 1405.6 | 2880.6 | 2.049× | -34.7 | 2.187× | 7/12 | -130.6 |
| B | All | v47 | 2.641× | 4123.6 | 8682.6 | 2.106× | -217.7 | 1.862× | 6/12 | +169.9 |
| B | All | direct-index | 2.526× | 3792.5 | 8682.6 | 2.289× | -548.8 | 2.266× | 7/12 | -474.9 |
| B | Core | v47 | 2.927× | 2668.7 | 5570.8 | 2.087× | -116.7 | 2.080× | 6/12 | -138.3 |
| B | Core | direct-index | 2.746× | 2344.1 | 5570.8 | 2.377× | -441.3 | 2.182× | 8/12 | -194.4 |
| B | Added | v47 | 1.842× | 1454.8 | 3111.8 | 2.139× | -101.1 | 1.735× | 4/12 | +212.4 |
| B | Added | direct-index | 1.885× | 1448.4 | 3111.8 | 2.148× | -107.5 | 1.817× | 4/12 | +129.5 |
| Both | All | v47 | 2.371× | 4368.4 | 8233.7 | 1.885× | +251.5 | 1.729× | 8/24 | +627.8 |
| Both | All | direct-index | 2.355× | 3982.0 | 8233.7 | 2.068× | -134.9 | 1.969× | 11/24 | +62.9 |
| Both | Core | v47 | 2.632× | 2716.7 | 5210.3 | 1.918× | +111.6 | 2.011× | 12/24 | -14.8 |
| Both | Core | direct-index | 2.493× | 2566.9 | 5210.3 | 2.030× | -38.3 | 2.010× | 13/24 | -13.7 |
| Both | Added | v47 | 1.646× | 1651.7 | 3023.4 | 1.831× | +140.0 | 1.636× | 7/24 | +334.8 |
| Both | Added | direct-index | 1.931× | 1415.1 | 3023.4 | 2.137× | -96.6 | 1.898× | 11/24 | +82.5 |

## Paired change from v47

direct-index won 15 of 24 passes, with a median ratio of 1.045× and a paired time saving of +219.0 ms. 5 passes crossed 2× in the favorable direction and 2 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 44.52 | 100.13 | 40.36 | 1.303× | 1.151× | 1.303× | 2.528× | 16/24 | -9.70 |
| Hits regions | 8.78 | 15.32 | 7.39 | 1.215× | 1.019× | 1.134× | 2.020× | 16/24 | -0.27 |
| SF10 lineitem | 149.93 | 234.88 | 139.19 | 1.131× | 0.997× | 1.098× | 1.633× | 14/24 | +21.75 |
| Q2 count | 6.15 | 48.83 | 7.13 | 1.019× | 0.848× | 0.900× | 6.366× | 8/24 | -17.28 |
| Q8 grouped count | 4.30 | 57.92 | 4.62 | 1.041× | 0.949× | 1.017× | 11.828× | 12/24 | -24.34 |
| URL nonempty | 46.29 | 104.54 | 45.87 | 0.909× | 1.367× | 1.069× | 2.289× | 13/24 | -6.41 |
| Title nonempty | 100.22 | 150.51 | 102.52 | 0.667× | 1.238× | 0.861× | 1.560× | 10/24 | +27.27 |
| Model nonempty | 2.03 | 6.20 | 1.90 | 1.010× | 1.276× | 1.061× | 3.436× | 15/24 | -1.20 |
| Q37 URL ranking | 37.02 | 78.44 | 38.44 | 1.007× | 0.967× | 0.974× | 1.982× | 11/24 | -0.78 |
| Q38 Title ranking | 15.74 | 44.97 | 16.72 | 0.912× | 1.200× | 0.930× | 2.383× | 10/24 | -5.77 |
| Q5 distinct users | 175.41 | 438.78 | 189.49 | 0.842× | 0.764× | 0.776× | 2.208× | 8/24 | -29.91 |
| Q6 distinct phrases | 448.33 | 519.15 | 433.83 | 1.044× | 0.948× | 0.989× | 1.223× | 12/24 | +174.25 |
| Q13 phrase ranking | 445.94 | 703.94 | 383.92 | 1.272× | 1.891× | 1.283× | 1.788× | 17/24 | +31.95 |
| Q21 URL contains | 1232.05 | 2706.68 | 1155.49 | 0.915× | 1.018× | 0.915× | 2.037× | 10/24 | -197.86 |
| Q9 distinct users by region | 395.83 | 599.56 | 345.75 | 1.241× | 1.302× | 1.302× | 1.692× | 16/24 | +45.97 |
| Q11 distinct users by model | 90.38 | 175.14 | 72.06 | 1.279× | 0.900× | 1.194× | 2.324× | 13/24 | -15.51 |
| Q14 distinct users by phrase | 656.41 | 1234.64 | 484.23 | 1.158× | 0.997× | 1.072× | 2.150× | 14/24 | -133.09 |
| Q15 engine and phrase ranking | 509.06 | 1014.09 | 513.06 | 1.082× | 0.909× | 0.939× | 1.643× | 10/24 | +6.01 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 4767.7 | 12002.8 | 4894.3 | 0.974× | 2.452× | -1107.1 | 28.55 / 86.13 / 30.86 | 1648.8 / 3187.2 / 1789.7 |
| A2 | 201 | 6334.9 | 8372.1 | 4279.4 | 1.480× | 1.956× | +93.4 | 40.71 / 62.36 / 24.89 | 1852.7 / 3633.1 / 2527.9 |
| A3 | 012 | 12494.6 | 11920.6 | 3556.1 | 3.514× | 3.352× | -2404.2 | 85.33 / 88.90 / 20.57 | 1718.4 / 3743.2 / 1591.4 |
| A4 | 021 | 4733.4 | 7961.6 | 5613.1 | 0.843× | 1.418× | +1632.3 | 24.62 / 56.64 / 37.38 | 3283.6 / 3838.1 / 1873.0 |
| A5 | 210 | 5472.4 | 10075.3 | 4619.8 | 1.185× | 2.181× | -417.9 | 34.58 / 72.93 / 29.20 | 1738.4 / 3286.1 / 1927.0 |
| A6 | 102 | 4479.5 | 7953.0 | 4443.2 | 1.008× | 1.790× | +466.7 | 28.93 / 59.09 / 26.61 | 1675.8 / 3957.8 / 2898.1 |
| A7 | 120 | 5170.6 | 7505.8 | 5599.1 | 0.923× | 1.341× | +1846.2 | 31.93 / 54.71 / 34.79 | 1825.4 / 2663.4 / 2870.7 |
| A8 | 201 | 4361.4 | 6802.8 | 3815.5 | 1.143× | 1.783× | +414.1 | 28.80 / 50.22 / 21.67 | 1873.1 / 3760.3 / 3056.6 |
| A9 | 012 | 3664.1 | 12122.1 | 5123.1 | 0.715× | 2.366× | -938.0 | 20.94 / 90.56 / 32.48 | 1984.5 / 4079.5 / 1719.4 |
| A10 | 021 | 4649.2 | 8458.2 | 5994.8 | 0.776× | 1.411× | +1765.7 | 29.33 / 63.09 / 35.88 | 2234.8 / 3335.3 / 2243.0 |
| A11 | 210 | 3743.8 | 7036.1 | 4366.9 | 0.857× | 1.611× | +848.8 | 21.06 / 52.13 / 27.22 | 2074.7 / 3867.8 / 1671.0 |
| A12 | 102 | 9570.4 | 6366.3 | 3797.9 | 2.520× | 1.676× | +614.7 | 63.28 / 47.00 / 20.10 | 1639.6 / 4519.0 / 3021.9 |
| B1 | 021 | 7027.3 | 8337.3 | 3921.5 | 1.792× | 2.126× | -247.2 | 49.16 / 61.03 / 25.60 | 1164.3 / 3474.5 / 1576.7 |
| B2 | 210 | 7989.1 | 16950.4 | 6703.6 | 1.192× | 2.529× | -1771.6 | 50.78 / 126.92 / 39.56 | 1873.1 / 4086.7 / 1973.1 |
| B3 | 102 | 6644.6 | 8321.5 | 3458.1 | 1.921× | 2.406× | -702.7 | 45.98 / 62.88 / 23.55 | 1834.3 / 3273.2 / 747.5 |
| B4 | 120 | 3549.6 | 8714.8 | 3498.7 | 1.015× | 2.491× | -858.7 | 23.64 / 65.39 / 23.76 | 1688.4 / 3534.1 / 1524.2 |
| B5 | 201 | 5634.6 | 8758.0 | 3339.2 | 1.687× | 2.623× | -1039.8 | 39.76 / 65.39 / 23.11 | 1285.1 / 3757.0 / 1466.8 |
| B6 | 012 | 7283.8 | 10818.7 | 7073.7 | 1.030× | 1.529× | +1664.4 | 51.81 / 79.64 / 51.02 | 1244.3 / 3424.3 / 944.7 |
| B7 | 021 | 3040.7 | 12508.8 | 3720.2 | 0.817× | 3.362× | -2534.2 | 20.94 / 93.71 / 23.06 | 813.9 / 2349.1 / 1088.5 |
| B8 | 210 | 3235.9 | 11538.8 | 12014.7 | 0.269× | 0.960× | +6245.3 | 20.76 / 85.76 / 86.86 | 1359.3 / 3643.8 / 1167.6 |
| B9 | 102 | 4160.0 | 6668.2 | 3366.5 | 1.236× | 1.981× | +32.4 | 28.30 / 50.25 / 23.39 | 1841.3 / 4114.1 / 933.1 |
| B10 | 120 | 3524.5 | 8750.8 | 5470.5 | 0.644× | 1.600× | +1095.1 | 24.54 / 64.54 / 35.17 | 806.4 / 3727.1 / 1612.9 |
| B11 | 201 | 3968.8 | 9340.0 | 3740.8 | 1.061× | 2.497× | -929.2 | 25.89 / 68.51 / 24.65 | 791.9 / 4449.9 / 1189.2 |
| B12 | 012 | 7154.1 | 6890.5 | 4064.4 | 1.760× | 1.695× | +619.1 | 48.24 / 52.03 / 24.73 | 1534.4 / 3294.2 / 1889.4 |

[Forward](directlists48-a.csv) · [Reverse](directlists48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [directlists48-a-load](directlists48-a-load.csv) | 168 | 2 | 39,552 | 60 | 344,763 | 340,987 | [Before](directlists48-a-load-start.txt) · [After](directlists48-a-load-end.txt) |
| [directlists48-b-load](directlists48-b-load.csv) | 325 | 232 | 43,788 | 49 | 356,544 | 353,507 | [Before](directlists48-b-load-start.txt) · [After](directlists48-b-load-end.txt) |
