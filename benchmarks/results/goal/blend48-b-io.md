### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 28.64 | 130.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 56.15 | 223.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-blend | 28.16 | 130.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-seven | 30.71 | 138.2 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 12.88 | 57.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 33.52 | 138.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-blend | 12.91 | 58.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-seven | 12.91 | 56.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 276.75 | 1978.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 509.37 | 3915.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-blend | 269.79 | 1964.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-seven | 303.91 | 2170.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 335.26 | 2462.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 597.38 | 4554.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-blend | 308.12 | 2244.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-seven | 272.02 | 1971.2 | 0.00 | 0 | 0/12 |
| composite-wide | v46 | 25.51 | 146.2 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 18.40 | 117.1 | 0.00 | 0 | 0/12 |
| composite-wide | grow-blend | 26.62 | 149.4 | 0.00 | 0 | 0/12 |
| composite-wide | grow-seven | 26.02 | 148.5 | 0.00 | 0 | 0/12 |
| mix-long | v46 | 16.25 | 94.5 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 15.21 | 96.6 | 0.00 | 0 | 0/12 |
| mix-long | grow-blend | 17.42 | 107.6 | 0.00 | 0 | 0/12 |
| mix-long | grow-seven | 16.13 | 93.2 | 0.00 | 0 | 0/12 |
| mix-high | v46 | 16.08 | 95.4 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 10.29 | 58.5 | 0.00 | 0 | 0/12 |
| mix-high | grow-blend | 16.00 | 94.8 | 0.00 | 0 | 0/12 |
| mix-high | grow-seven | 15.41 | 92.7 | 0.00 | 0 | 0/12 |
| short-be3-group | v46 | 2.93 | 15.3 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 4.68 | 16.1 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-blend | 2.65 | 15.2 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-seven | 2.66 | 15.1 | 0.00 | 0 | 0/12 |
| large-12-exact | v46 | 235.80 | 1688.9 | 0.00 | 0 | 0/12 |
| large-12-exact | DuckDB | 127.34 | 952.2 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-blend | 195.76 | 1389.0 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-seven | 218.82 | 1552.0 | 0.00 | 0 | 0/12 |
| large-4-exact | v46 | 58.15 | 372.5 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 47.17 | 328.7 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-blend | 80.68 | 526.4 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-seven | 71.84 | 460.4 | 0.00 | 0 | 0/12 |
| large-2-exact | v46 | 28.45 | 174.8 | 0.00 | 0 | 0/12 |
| large-2-exact | DuckDB | 23.13 | 142.9 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-blend | 26.76 | 174.2 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-seven | 27.87 | 176.8 | 0.00 | 0 | 0/12 |
| large-1-exact | v46 | 14.92 | 89.4 | 0.00 | 0 | 0/12 |
| large-1-exact | DuckDB | 13.15 | 65.7 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-blend | 14.32 | 89.4 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-seven | 13.96 | 89.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v46 | 2.61 | 15.8 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.07 | 11.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-blend | 2.80 | 15.9 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-seven | 2.82 | 15.9 | 0.00 | 0 | 0/12 |
| short-be7-group | v46 | 2.61 | 15.2 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 3.99 | 15.7 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-blend | 2.59 | 15.1 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-seven | 2.86 | 15.3 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v46 | 123.68 | 771.6 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 162.85 | 1155.4 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-blend | 159.12 | 974.3 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-seven | 135.14 | 810.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v46 | 115.30 | 705.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 173.62 | 1156.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-blend | 123.96 | 798.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-seven | 126.91 | 815.8 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v46 | 118.99 | 763.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 180.97 | 1230.8 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-blend | 135.90 | 838.6 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-seven | 142.36 | 854.4 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v46 | 82.22 | 566.9 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 46.42 | 324.9 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-blend | 80.17 | 554.0 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-seven | 83.49 | 572.2 | 0.00 | 0 | 0/12 |
| self-many-exact | v46 | 27.93 | 195.0 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 35.55 | 246.5 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-blend | 27.56 | 193.7 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-seven | 27.59 | 194.4 | 0.00 | 0 | 0/12 |
| self-hot-group | v46 | 13.97 | 94.0 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.79 | 126.8 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-blend | 13.62 | 94.8 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-seven | 13.67 | 95.5 | 0.00 | 0 | 0/12 |
| self-many-group | v46 | 44.45 | 312.7 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 40.26 | 285.5 | 0.00 | 0 | 0/12 |
| self-many-group | grow-blend | 45.00 | 311.7 | 0.00 | 0 | 0/12 |
| self-many-group | grow-seven | 44.43 | 311.0 | 0.00 | 0 | 0/12 |
| self-spread-group | v46 | 12.40 | 83.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.83 | 123.0 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-blend | 12.91 | 86.9 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-seven | 12.27 | 83.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 51.73 | 268.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 61.14 | 404.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-blend | 51.77 | 274.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-seven | 53.43 | 279.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 48.65 | 257.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 81.68 | 556.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-blend | 49.75 | 251.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-seven | 47.69 | 248.3 | 0.00 | 0 | 0/12 |
| top8 | v46 | 33.41 | 170.5 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 46.01 | 289.6 | 0.00 | 0 | 0/12 |
| top8 | grow-blend | 34.01 | 165.4 | 0.00 | 0 | 0/12 |
| top8 | grow-seven | 33.22 | 162.5 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 28.88 | 158.7 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 38.10 | 244.3 | 0.00 | 0 | 0/12 |
| phrases8 | grow-blend | 28.62 | 159.9 | 0.00 | 0 | 0/12 |
| phrases8 | grow-seven | 28.38 | 157.6 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v46 | 397.06 | 2953.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 701.91 | 5324.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-blend | 490.33 | 3657.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-seven | 440.14 | 3279.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 559.29 | 4143.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 937.55 | 7213.0 | 3.96 | 0 | 8/12 |
| report-Q14-100 | grow-blend | 429.98 | 3165.8 | 0.00 | 0 | 0/12 |
| report-Q14-100 | grow-seven | 489.16 | 3597.9 | 0.00 | 0 | 0/12 |
| large-27-exact | v46 | 983.74 | 7412.7 | 0.00 | 0 | 0/12 |
| large-27-exact | DuckDB | 517.28 | 3909.9 | 0.00 | 0 | 0/12 |
| large-27-exact | grow-blend | 854.07 | 6373.8 | 0.00 | 0 | 0/12 |
| large-27-exact | grow-seven | 929.11 | 6824.0 | 0.00 | 0 | 0/12 |
| large-24-exact | v46 | 673.24 | 5084.7 | 0.00 | 0 | 0/12 |
| large-24-exact | DuckDB | 388.91 | 3005.9 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-blend | 593.49 | 4402.5 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-seven | 596.46 | 4338.5 | 0.00 | 0 | 0/12 |
| large-17-group | v46 | 447.25 | 3287.0 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 265.10 | 2043.2 | 0.00 | 0 | 0/12 |
| large-17-group | grow-blend | 362.23 | 2616.4 | 0.00 | 0 | 0/12 |
| large-17-group | grow-seven | 328.99 | 2390.1 | 0.00 | 0 | 0/12 |
| large-8-exact | v46 | 153.12 | 1057.7 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 90.08 | 670.8 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-blend | 166.16 | 1155.1 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-seven | 130.49 | 890.7 | 0.00 | 0 | 0/12 |

[blend48-b](blend48-b-stats.csv)
