# direct-lend, v47 and DuckDB on matched sequences of 18 queries

Each engine finishes a full list before the next starts. Each six-list cycle has every ordering of the three engines once, and every preceding engine equally often across lists. A uses forward query order and B reverses it. The first complete list per engine in each direction warms the files and supplies reference answers. Subsequent calls are all included. The guest compares all answers with the saved warmup and the audit verifies the digests against the saved references.

The two ZeroLang readers start from scratch on every query.

The Apple guest uses local Parquet files and eight virtual CPUs. DuckDB 2.0.1 keeps one running CLI with eight threads per direction. Timers include output and any CLI launch and teardown. Guest disk reads can hit the host cache. No time is adjusted for system load.

## Whole passes and per-query medians

Geometric gives equal weight to paired query speedups. Summed divides the sum of DuckDB medians by the sum of reader medians. A pass uses the measured total for each engine in that round. Gaps are milliseconds above half the DuckDB time. Negative gaps meet the target.

| Order | Subset | Reader | Geometric | Reader ms | DuckDB ms | Summed | Sum gap ms | Median pass | Passes ≥ 2× | Median pass gap ms |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | All | v47 | 2.288× | 6340.7 | 12730.0 | 2.008× | -24.3 | 2.109× | 6/12 | -516.8 |
| A | All | direct-lend | 2.438× | 6391.2 | 12730.0 | 1.992× | +26.2 | 2.342× | 7/12 | -1125.8 |
| A | Core | v47 | 2.526× | 3654.9 | 7954.4 | 2.176× | -322.3 | 2.394× | 9/12 | -700.7 |
| A | Core | direct-lend | 2.623× | 4070.7 | 7954.4 | 1.954× | +93.5 | 2.456× | 7/12 | -765.4 |
| A | Added | v47 | 1.619× | 2685.8 | 4775.7 | 1.778× | +297.9 | 1.717× | 6/12 | +409.2 |
| A | Added | direct-lend | 1.887× | 2320.6 | 4775.7 | 2.058× | -67.3 | 2.263× | 6/12 | -450.6 |
| B | All | v47 | 3.310× | 5199.7 | 15067.9 | 2.898× | -2334.3 | 3.080× | 8/12 | -3156.6 |
| B | All | direct-lend | 3.319× | 5391.4 | 15067.9 | 2.795× | -2142.5 | 3.167× | 10/12 | -3599.8 |
| B | Core | v47 | 3.731× | 3242.6 | 11191.3 | 3.451× | -2353.1 | 3.232× | 10/12 | -2436.2 |
| B | Core | direct-lend | 3.938× | 2855.9 | 11191.3 | 3.919× | -2739.7 | 4.132× | 11/12 | -3049.5 |
| B | Added | v47 | 2.175× | 1957.1 | 3876.6 | 1.981× | +18.8 | 2.109× | 6/12 | -7.2 |
| B | Added | direct-lend | 1.823× | 2535.5 | 3876.6 | 1.529× | +597.2 | 1.915× | 5/12 | +92.1 |
| Both | All | v47 | 2.791× | 5515.6 | 13336.1 | 2.418× | -1152.5 | 2.288× | 14/24 | -1364.1 |
| Both | All | direct-lend | 2.824× | 5604.0 | 13336.1 | 2.380× | -1064.1 | 2.674× | 17/24 | -2184.9 |
| Both | Core | v47 | 3.143× | 3356.3 | 9324.5 | 2.778× | -1305.9 | 2.758× | 19/24 | -1066.9 |
| Both | Core | direct-lend | 3.207× | 3294.3 | 9324.5 | 2.830× | -1367.9 | 2.999× | 18/24 | -1437.8 |
| Both | Added | v47 | 1.843× | 2159.2 | 4011.6 | 1.858× | +153.4 | 1.923× | 12/24 | +139.1 |
| Both | Added | direct-lend | 1.807× | 2309.6 | 4011.6 | 1.737× | +303.8 | 1.915× | 11/24 | +92.1 |

## Paired change from v47

direct-lend won 12 of 24 passes, with a median ratio of 1.025× and a paired time saving of +142.7 ms. 4 passes crossed 2× in the favorable direction and 1 crossed in the other direction.

A and B show the median paired ratio over v47. Times are medians in milliseconds. The final column uses the individual engine medians. A negative value is a contribution toward the 2× objective.

| Query | v47 | DuckDB | Trial | A | B | vs v47 | vs DuckDB | Won vs v47 | Gap ms |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| NYC taxi | 63.58 | 133.27 | 51.15 | 1.180× | 1.529× | 1.242× | 2.808× | 17/24 | -15.49 |
| Hits regions | 11.34 | 18.48 | 10.80 | 0.924× | 1.200× | 0.998× | 2.031× | 12/24 | +1.56 |
| SF10 lineitem | 204.39 | 355.12 | 187.96 | 1.114× | 1.440× | 1.250× | 1.306× | 15/24 | +10.40 |
| Q2 count | 7.17 | 62.49 | 6.20 | 1.331× | 0.984× | 1.030× | 9.653× | 14/24 | -25.04 |
| Q8 grouped count | 5.54 | 72.44 | 4.93 | 1.329× | 0.877× | 1.169× | 13.434× | 14/24 | -31.29 |
| URL nonempty | 97.40 | 235.89 | 108.29 | 1.048× | 1.177× | 1.177× | 3.390× | 14/24 | -9.65 |
| Title nonempty | 152.86 | 303.69 | 153.15 | 0.768× | 1.016× | 0.886× | 2.604× | 9/24 | +1.31 |
| Model nonempty | 2.20 | 9.25 | 1.83 | 1.057× | 0.971× | 1.048× | 4.951× | 13/24 | -2.79 |
| Q37 URL ranking | 47.65 | 108.61 | 46.99 | 0.798× | 0.996× | 0.885× | 2.384× | 11/24 | -7.31 |
| Q38 Title ranking | 18.05 | 58.92 | 22.85 | 0.811× | 0.943× | 0.901× | 2.986× | 9/24 | -6.61 |
| Q5 distinct users | 204.83 | 616.33 | 183.45 | 0.822× | 1.212× | 0.915× | 3.486× | 11/24 | -124.72 |
| Q6 distinct phrases | 433.49 | 736.85 | 377.97 | 0.950× | 1.050× | 1.008× | 1.848× | 12/24 | +9.54 |
| Q13 phrase ranking | 461.57 | 1113.06 | 439.20 | 1.070× | 1.027× | 1.070× | 2.035× | 13/24 | -117.33 |
| Q21 URL contains | 1646.25 | 5500.09 | 1699.58 | 1.105× | 0.987× | 1.009× | 3.096× | 13/24 | -1050.47 |
| Q9 distinct users by region | 521.98 | 956.63 | 448.19 | 1.781× | 1.193× | 1.257× | 1.972× | 15/24 | -30.12 |
| Q11 distinct users by model | 113.27 | 216.29 | 122.47 | 1.227× | 0.851× | 0.991× | 2.013× | 11/24 | +14.33 |
| Q14 distinct users by phrase | 848.36 | 1755.71 | 892.58 | 1.124× | 0.711× | 0.861× | 1.880× | 10/24 | +14.72 |
| Q15 engine and phrase ranking | 675.63 | 1082.98 | 846.40 | 0.982× | 0.790× | 0.928× | 1.429× | 10/24 | +304.91 |

## Actual pass totals

Seat numbers 0, 1 and 2 stand for v47, DuckDB and the candidate. CPU seconds and disk reads list v47, DuckDB and the candidate in that fixed order regardless of seats. These counters cover all guest activity.

| Pass | Seats | v47 ms | DuckDB ms | Trial ms | vs v47 | vs DuckDB | Gap ms | Guest CPU s | Read MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| A1 | 120 | 8032.4 | 18195.2 | 5980.7 | 1.343× | 3.042× | -3116.9 | 47.36 / 135.42 / 31.88 | 2833.3 / 3051.6 / 1926.4 |
| A2 | 201 | 4805.5 | 9547.7 | 14587.4 | 0.329× | 0.655× | +9813.5 | 25.77 / 68.76 / 96.51 | 2889.6 / 3469.5 / 2021.2 |
| A3 | 012 | 6527.2 | 7662.2 | 6056.9 | 1.078× | 1.265× | +2225.8 | 36.36 / 54.42 / 34.17 | 2443.0 / 2990.6 / 2387.7 |
| A4 | 021 | 4494.1 | 17158.2 | 6721.3 | 0.669× | 2.553× | -1857.9 | 23.93 / 127.77 / 40.71 | 2265.3 / 2757.5 / 1810.4 |
| A5 | 210 | 7443.2 | 9996.9 | 5767.9 | 1.290× | 1.733× | +769.4 | 48.03 / 75.13 / 31.90 | 1812.3 / 3300.3 / 2173.4 |
| A6 | 102 | 7123.4 | 12768.2 | 5990.3 | 1.189× | 2.131× | -393.8 | 41.40 / 94.16 / 37.47 | 2028.0 / 3864.5 / 2507.0 |
| A7 | 120 | 3790.0 | 11251.4 | 7482.7 | 0.506× | 1.504× | +1857.0 | 23.46 / 84.51 / 46.87 | 2305.6 / 2701.4 / 1852.1 |
| A8 | 201 | 5361.1 | 14048.1 | 4512.2 | 1.188× | 3.113× | -2511.8 | 33.28 / 105.21 / 28.17 | 1755.5 / 2841.0 / 1572.0 |
| A9 | 012 | 13925.2 | 21273.5 | 7988.4 | 1.743× | 2.663× | -2648.3 | 95.38 / 159.68 / 47.35 | 2056.2 / 3436.6 / 1719.2 |
| A10 | 021 | 9086.2 | 25404.6 | 4708.2 | 1.930× | 5.396× | -7994.1 | 61.79 / 186.27 / 27.11 | 2403.8 / 3538.6 / 2431.8 |
| A11 | 210 | 12686.4 | 18029.4 | 17384.7 | 0.730× | 1.037× | +8370.0 | 86.36 / 135.21 / 123.41 | 1548.2 / 3388.4 / 1752.2 |
| A12 | 102 | 16539.2 | 36916.0 | 11883.4 | 1.392× | 3.107× | -6574.6 | 115.87 / 271.74 / 73.13 | 1288.4 / 4055.3 / 1899.0 |
| B1 | 021 | 11353.2 | 10326.6 | 3847.0 | 2.951× | 2.684× | -1316.3 | 78.71 / 75.58 / 23.63 | 922.3 / 2638.6 / 638.5 |
| B2 | 210 | 5877.5 | 27756.0 | 7250.6 | 0.811× | 3.828× | -6627.4 | 41.68 / 204.85 / 49.35 | 525.4 / 3576.5 / 706.8 |
| B3 | 102 | 6342.2 | 19682.1 | 4955.8 | 1.280× | 3.972× | -4885.3 | 44.06 / 145.17 / 33.75 | 560.6 / 3321.8 / 437.9 |
| B4 | 120 | 3444.9 | 21512.3 | 5757.2 | 0.598× | 3.737× | -4999.0 | 21.41 / 159.26 / 40.92 | 589.2 / 3587.0 / 552.5 |
| B5 | 201 | 5989.8 | 23480.0 | 6443.8 | 0.930× | 3.644× | -5296.2 | 40.23 / 175.42 / 43.00 | 463.6 / 3139.5 / 406.3 |
| B6 | 012 | 5322.8 | 16274.0 | 7330.8 | 0.726× | 2.220× | -806.2 | 32.69 / 119.18 / 49.96 | 987.0 / 2118.5 / 831.1 |
| B7 | 021 | 6020.1 | 19599.7 | 5691.3 | 1.058× | 3.444× | -4108.6 | 41.67 / 145.29 / 39.00 | 559.2 / 3465.5 / 575.3 |
| B8 | 210 | 10553.6 | 20896.1 | 7231.5 | 1.459× | 2.890× | -3216.6 | 73.29 / 151.85 / 48.20 | 872.1 / 4159.7 / 800.5 |
| B9 | 102 | 8764.1 | 11677.7 | 11094.8 | 0.790× | 1.053× | +5255.9 | 56.97 / 84.57 / 78.90 | 1258.1 / 3805.5 / 769.2 |
| B10 | 120 | 5545.6 | 12815.4 | 6208.1 | 0.893× | 2.064× | -199.6 | 33.81 / 92.59 / 42.22 | 940.9 / 3083.9 / 827.3 |
| B11 | 201 | 6291.7 | 9859.4 | 6335.1 | 0.993× | 1.556× | +1405.4 | 43.07 / 72.70 / 42.92 | 551.1 / 2250.5 / 632.7 |
| B12 | 012 | 3827.4 | 16351.5 | 4192.8 | 0.913× | 3.900× | -3982.9 | 22.96 / 120.24 / 27.20 | 862.8 / 2840.7 / 814.7 |

[Forward](main-lent48-a.csv) · [Reverse](main-lent48-b.csv)

## Host paging during complete benchmark orders

System-wide changes in macOS VM counters in MiB of pages. They include all other applications and the guest. Compressed pages use their original page size. These counts cannot identify an individual engine or physical disk traffic. No measurements were removed or adjusted.

| Order | Swapped in | Swapped out | Paged in | Paged out | Compressed | Decompressed | Snapshots |
|---|---:|---:|---:|---:|---:|---:|---|
| [main-lent48-a-load](main-lent48-a-load.csv) | 10,785 | 10,169 | 44,892 | 72 | 739,395 | 733,624 | [Before](main-lent48-a-load-start.txt) · [After](main-lent48-a-load-end.txt) |
| [main-lent48-b-load](main-lent48-b-load.csv) | 8,332 | 8,413 | 28,018 | 61 | 676,536 | 671,516 | [Before](main-lent48-b-load-start.txt) · [After](main-lent48-b-load-end.txt) |
