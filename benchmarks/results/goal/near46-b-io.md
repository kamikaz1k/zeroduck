### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 62.92 | 243.4 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-twin | 29.59 | 137.6 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 29.70 | 134.8 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-near | 29.14 | 136.7 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | span-int | 27.60 | 132.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 34.56 | 137.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-twin | 13.26 | 58.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 13.18 | 58.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-near | 13.17 | 57.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | span-int | 13.06 | 58.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 618.25 | 4688.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-twin | 289.42 | 2067.4 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 285.88 | 2105.2 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-near | 354.17 | 2587.2 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | span-int | 375.78 | 2780.7 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 490.84 | 3795.3 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-twin | 258.81 | 1889.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 262.05 | 1915.2 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-near | 293.41 | 2155.0 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | span-int | 282.80 | 2069.7 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 21.23 | 131.6 | 0.01 | 0 | 5/10 |
| distinct-hot | slot-twin | 9.72 | 58.2 | 0.00 | 0 | 0/10 |
| distinct-hot | slot-double | 10.90 | 61.7 | 0.00 | 0 | 0/10 |
| distinct-hot | slot-near | 11.44 | 65.2 | 0.00 | 0 | 0/10 |
| distinct-hot | span-int | 11.17 | 61.9 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 20.63 | 127.3 | 0.00 | 0 | 0/10 |
| composite-wide | slot-twin | 29.26 | 167.9 | 0.00 | 0 | 0/10 |
| composite-wide | slot-double | 27.09 | 160.5 | 0.00 | 0 | 0/10 |
| composite-wide | slot-near | 26.25 | 152.0 | 0.00 | 0 | 0/10 |
| composite-wide | span-int | 26.45 | 156.6 | 0.00 | 0 | 0/10 |
| mix-many | DuckDB | 11.40 | 65.1 | 0.00 | 0 | 0/10 |
| mix-many | slot-twin | 17.56 | 106.8 | 0.00 | 0 | 0/10 |
| mix-many | slot-double | 16.60 | 103.2 | 0.00 | 0 | 0/10 |
| mix-many | slot-near | 17.15 | 103.2 | 0.00 | 0 | 0/10 |
| mix-many | span-int | 16.96 | 103.9 | 0.00 | 0 | 0/10 |
| short-le3-group | DuckDB | 5.98 | 24.6 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-twin | 3.35 | 17.9 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-double | 3.53 | 19.0 | 0.00 | 0 | 0/10 |
| short-le3-group | slot-near | 3.51 | 19.8 | 0.00 | 0 | 0/10 |
| short-le3-group | span-int | 3.45 | 18.4 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | DuckDB | 6.82 | 30.6 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-twin | 1.90 | 7.4 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-double | 1.69 | 6.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-near | 1.72 | 6.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | span-int | 1.67 | 6.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 199.11 | 1346.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-twin | 144.08 | 914.8 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 127.00 | 801.0 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-near | 139.52 | 893.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | span-int | 169.22 | 945.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 172.33 | 1201.7 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-twin | 130.91 | 776.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 116.40 | 755.4 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-near | 125.95 | 769.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | span-int | 126.39 | 781.6 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | DuckDB | 20.18 | 118.1 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-twin | 24.26 | 149.9 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-double | 20.88 | 127.5 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-near | 20.81 | 131.3 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | span-int | 20.88 | 131.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 81.18 | 549.5 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-twin | 132.97 | 926.8 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 141.96 | 998.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-near | 139.54 | 1002.2 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | span-int | 149.09 | 1069.7 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 44.34 | 306.3 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-twin | 36.94 | 257.7 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 35.25 | 236.5 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-near | 38.57 | 255.6 | 0.00 | 0 | 0/10 |
| self-many-exact | span-int | 35.89 | 247.3 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 49.90 | 341.0 | 0.00 | 0 | 0/10 |
| self-many-group | slot-twin | 51.63 | 351.8 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 51.36 | 349.1 | 0.00 | 0 | 0/10 |
| self-many-group | slot-near | 51.17 | 352.3 | 0.00 | 0 | 0/10 |
| self-many-group | span-int | 52.36 | 359.8 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 20.07 | 120.2 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-twin | 12.08 | 80.3 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 11.94 | 81.0 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-near | 12.13 | 81.5 | 0.00 | 0 | 0/10 |
| self-spread-group | span-int | 12.60 | 84.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 63.39 | 416.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-twin | 58.08 | 307.8 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 56.04 | 296.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-near | 53.99 | 282.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | span-int | 53.94 | 288.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 80.77 | 527.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-twin | 52.04 | 273.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 49.60 | 272.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-near | 48.82 | 253.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-int | 48.05 | 257.8 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 42.62 | 278.7 | 0.00 | 0 | 0/10 |
| top8 | slot-twin | 35.24 | 169.9 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 32.47 | 158.1 | 0.00 | 0 | 0/10 |
| top8 | slot-near | 32.83 | 169.6 | 0.00 | 0 | 0/10 |
| top8 | span-int | 33.28 | 164.5 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 40.10 | 261.7 | 0.00 | 0 | 0/10 |
| phrases8 | slot-twin | 31.24 | 166.8 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 29.36 | 164.5 | 0.00 | 0 | 0/10 |
| phrases8 | slot-near | 28.76 | 155.6 | 0.00 | 0 | 0/10 |
| phrases8 | span-int | 28.98 | 153.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 652.92 | 5067.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-twin | 434.87 | 3249.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 386.05 | 2887.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-near | 413.57 | 3102.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | span-int | 447.50 | 3280.2 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1069.20 | 8310.7 | 26.38 | 0 | 8/10 |
| report-Q14-100 | slot-twin | 472.69 | 3480.9 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-double | 467.69 | 3449.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-near | 435.28 | 3206.2 | 0.00 | 0 | 0/10 |
| report-Q14-100 | span-int | 530.04 | 3862.9 | 0.00 | 0 | 0/10 |

[near46-b](near46-b-stats.csv)
