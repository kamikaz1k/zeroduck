### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 65.45 | 272.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-near | 30.45 | 143.6 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 30.38 | 136.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-twin | 31.04 | 138.2 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | span-int | 28.40 | 127.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 66.64 | 299.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-near | 22.14 | 96.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 23.23 | 109.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-twin | 25.79 | 119.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | span-int | 22.78 | 110.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 492.13 | 3756.1 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-near | 285.72 | 2090.3 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | slot-double | 264.96 | 1967.1 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-twin | 286.33 | 2054.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | span-int | 282.70 | 2064.8 | 0.00 | 0 | 1/10 |
| Q13 phrase ranking | DuckDB | 424.43 | 3243.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-near | 268.17 | 1866.5 | 0.00 | 0 | 3/10 |
| Q13 phrase ranking | slot-double | 248.66 | 1830.4 | 0.00 | 0 | 4/10 |
| Q13 phrase ranking | slot-twin | 263.34 | 1929.2 | 0.00 | 0 | 4/10 |
| Q13 phrase ranking | span-int | 264.95 | 1950.7 | 0.00 | 0 | 4/10 |
| report-Q14-100 | DuckDB | 1148.80 | 8864.0 | 7.64 | 0 | 9/10 |
| report-Q14-100 | slot-near | 605.00 | 4495.2 | 0.00 | 0 | 2/10 |
| report-Q14-100 | slot-double | 462.53 | 3391.5 | 0.00 | 0 | 2/10 |
| report-Q14-100 | slot-twin | 474.87 | 3462.1 | 0.00 | 0 | 2/10 |
| report-Q14-100 | span-int | 537.36 | 3899.4 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 701.68 | 5260.4 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-near | 465.74 | 3481.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 523.08 | 3927.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-twin | 482.35 | 3593.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | span-int | 457.54 | 3389.6 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 49.10 | 324.4 | 0.00 | 0 | 0/10 |
| phrases8 | slot-near | 30.70 | 167.1 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 33.61 | 182.7 | 0.00 | 0 | 0/10 |
| phrases8 | slot-twin | 35.01 | 183.2 | 0.00 | 0 | 0/10 |
| phrases8 | span-int | 30.64 | 177.6 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 48.90 | 309.7 | 0.00 | 0 | 0/10 |
| top8 | slot-near | 34.72 | 176.6 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 39.20 | 191.4 | 0.00 | 0 | 0/10 |
| top8 | slot-twin | 39.55 | 198.2 | 0.00 | 0 | 0/10 |
| top8 | span-int | 38.66 | 206.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 78.11 | 530.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-near | 49.16 | 263.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 49.36 | 262.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-twin | 51.79 | 260.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-int | 49.41 | 254.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 58.68 | 390.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-near | 52.68 | 263.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 52.70 | 266.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-twin | 55.66 | 279.8 | 0.00 | 0 | 0/10 |
| report-Q15-8 | span-int | 54.12 | 290.1 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 20.32 | 122.0 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-near | 13.51 | 87.2 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 12.98 | 86.0 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-twin | 12.42 | 82.4 | 0.00 | 0 | 0/10 |
| self-spread-group | span-int | 12.68 | 86.3 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 46.94 | 329.7 | 0.00 | 0 | 0/10 |
| self-many-group | slot-near | 50.95 | 350.5 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 51.44 | 340.4 | 0.00 | 0 | 0/10 |
| self-many-group | slot-twin | 51.42 | 354.2 | 0.00 | 0 | 0/10 |
| self-many-group | span-int | 58.28 | 397.0 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 39.62 | 266.3 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-near | 31.28 | 215.5 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 35.25 | 243.2 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-twin | 32.34 | 220.8 | 0.00 | 0 | 0/10 |
| self-many-exact | span-int | 31.92 | 219.7 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 46.28 | 322.3 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-near | 81.24 | 566.1 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 87.20 | 576.2 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-twin | 77.77 | 545.9 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | span-int | 80.41 | 574.0 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | DuckDB | 21.93 | 133.3 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-near | 26.90 | 160.8 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-double | 23.22 | 136.7 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-twin | 23.96 | 149.3 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | span-int | 25.49 | 148.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 178.69 | 1164.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-near | 131.75 | 807.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 129.74 | 794.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-twin | 119.99 | 764.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | span-int | 119.10 | 771.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 150.33 | 1026.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-near | 118.46 | 721.1 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 117.52 | 744.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-twin | 107.69 | 672.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | span-int | 116.11 | 676.9 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | DuckDB | 6.78 | 30.5 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-near | 1.58 | 6.4 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-double | 1.52 | 6.1 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-twin | 1.72 | 6.4 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | span-int | 1.70 | 6.3 | 0.00 | 0 | 0/10 |
| short-le3-group | DuckDB | 5.97 | 25.4 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-near | 3.61 | 16.7 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-double | 3.64 | 17.6 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-twin | 3.42 | 15.7 | 0.00 | 0 | 0/10 |
| short-le3-group | span-int | 3.36 | 17.2 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 10.73 | 62.2 | 0.00 | 0 | 0/10 |
| mix-many | slot-near | 18.20 | 107.7 | 0.00 | 0 | 0/10 |
| mix-many | slot-double | 17.05 | 103.2 | 0.00 | 0 | 0/10 |
| mix-many | slot-twin | 16.82 | 102.3 | 0.00 | 0 | 0/10 |
| mix-many | span-int | 17.69 | 105.8 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 23.40 | 150.8 | 0.00 | 0 | 0/10 |
| composite-wide | slot-near | 27.50 | 167.8 | 0.00 | 0 | 0/10 |
| composite-wide | slot-double | 31.45 | 195.4 | 0.00 | 0 | 0/10 |
| composite-wide | slot-twin | 26.36 | 154.4 | 0.00 | 0 | 0/10 |
| composite-wide | span-int | 29.06 | 173.2 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 17.66 | 110.6 | 0.00 | 0 | 0/10 |
| distinct-hot | slot-near | 8.98 | 51.5 | 0.00 | 0 | 0/10 |
| distinct-hot | slot-double | 9.24 | 52.1 | 0.00 | 0 | 0/10 |
| distinct-hot | slot-twin | 9.39 | 52.1 | 0.00 | 0 | 0/10 |
| distinct-hot | span-int | 9.13 | 52.8 | 0.00 | 0 | 0/10 |

[near46-a](near46-a-stats.csv)
