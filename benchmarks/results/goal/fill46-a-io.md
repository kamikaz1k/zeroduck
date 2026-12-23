### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 65.52 | 276.7 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | fill-initial | 36.00 | 173.2 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | fill-slab | 34.28 | 144.6 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | double-header | 33.36 | 165.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 37.35 | 162.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 37.61 | 161.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | fill-initial | 14.49 | 64.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | fill-slab | 15.18 | 65.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | double-header | 14.00 | 64.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 13.54 | 63.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 447.72 | 3446.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | fill-initial | 293.43 | 2188.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | fill-slab | 273.47 | 1958.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | double-header | 257.88 | 1916.8 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 278.45 | 2038.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 587.08 | 4525.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | fill-initial | 305.81 | 2273.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | fill-slab | 301.38 | 2178.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | double-header | 287.73 | 2077.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 306.14 | 2226.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1239.54 | 9577.0 | 24.64 | 0 | 9/10 |
| report-Q14-100 | fill-initial | 540.11 | 3933.5 | 0.00 | 0 | 0/10 |
| report-Q14-100 | fill-slab | 555.71 | 4040.0 | 0.00 | 0 | 0/10 |
| report-Q14-100 | double-header | 505.45 | 3673.4 | 0.00 | 0 | 0/10 |
| report-Q14-100 | slot-double | 572.81 | 4201.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 813.17 | 6223.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | fill-initial | 519.14 | 3723.3 | 0.00 | 0 | 1/10 |
| report-Q15-100 | fill-slab | 512.31 | 3768.8 | 0.00 | 0 | 0/10 |
| report-Q15-100 | double-header | 587.36 | 4389.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 466.46 | 3471.4 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 41.74 | 270.1 | 0.00 | 0 | 0/10 |
| phrases8 | fill-initial | 35.59 | 206.5 | 0.00 | 0 | 0/10 |
| phrases8 | fill-slab | 30.34 | 160.6 | 0.00 | 0 | 0/10 |
| phrases8 | double-header | 29.59 | 158.1 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 33.24 | 185.0 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 47.65 | 315.5 | 0.00 | 0 | 0/10 |
| top8 | fill-initial | 34.55 | 181.0 | 0.00 | 0 | 0/10 |
| top8 | fill-slab | 39.10 | 193.9 | 0.00 | 0 | 0/10 |
| top8 | double-header | 38.54 | 188.7 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 38.83 | 204.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 90.86 | 626.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | fill-initial | 51.28 | 267.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | fill-slab | 49.45 | 266.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | double-header | 50.66 | 271.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 49.38 | 265.8 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 66.93 | 449.6 | 0.00 | 0 | 0/10 |
| report-Q15-8 | fill-initial | 53.80 | 296.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | fill-slab | 54.92 | 290.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | double-header | 55.26 | 311.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 54.45 | 306.9 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 19.73 | 123.7 | 0.00 | 0 | 0/10 |
| self-spread-group | fill-initial | 13.46 | 91.9 | 0.00 | 0 | 0/10 |
| self-spread-group | fill-slab | 13.44 | 92.0 | 0.00 | 0 | 0/10 |
| self-spread-group | double-header | 13.29 | 92.1 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 13.31 | 90.3 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 44.70 | 318.5 | 0.00 | 0 | 0/10 |
| self-many-group | fill-initial | 52.51 | 356.6 | 0.00 | 0 | 0/10 |
| self-many-group | fill-slab | 52.96 | 360.5 | 0.00 | 0 | 0/10 |
| self-many-group | double-header | 51.38 | 352.1 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 50.28 | 345.5 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 40.98 | 273.9 | 0.00 | 0 | 0/10 |
| self-many-exact | fill-initial | 34.12 | 233.2 | 0.00 | 0 | 0/10 |
| self-many-exact | fill-slab | 31.83 | 219.2 | 0.00 | 0 | 0/10 |
| self-many-exact | double-header | 36.06 | 251.9 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 38.13 | 267.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 54.54 | 379.5 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | fill-initial | 96.14 | 681.9 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | fill-slab | 111.43 | 775.8 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | double-header | 90.06 | 614.8 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 89.55 | 620.2 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | DuckDB | 18.32 | 114.3 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | fill-initial | 23.10 | 141.2 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | fill-slab | 23.98 | 147.7 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | double-header | 22.93 | 141.4 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-double | 23.44 | 144.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 222.11 | 1468.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | fill-initial | 140.72 | 858.4 | 0.00 | 0 | 0/10 |
| exact-Title-8 | fill-slab | 141.42 | 912.1 | 0.00 | 0 | 0/10 |
| exact-Title-8 | double-header | 200.16 | 1321.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 148.66 | 938.4 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 178.05 | 1225.4 | 0.00 | 0 | 0/10 |
| exact-URL-8 | fill-initial | 128.35 | 738.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | fill-slab | 120.23 | 765.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | double-header | 118.66 | 718.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 129.99 | 797.1 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | DuckDB | 205.51 | 1432.8 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | fill-initial | 138.84 | 813.0 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | fill-slab | 152.20 | 944.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | double-header | 133.16 | 852.4 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | slot-double | 138.87 | 846.1 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | DuckDB | 6.08 | 27.1 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | fill-initial | 1.57 | 5.9 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | fill-slab | 1.66 | 6.1 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | double-header | 1.43 | 5.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-double | 1.47 | 5.7 | 0.00 | 0 | 0/10 |
| short-be7-exact | DuckDB | 4.78 | 18.6 | 0.00 | 0 | 0/10 |
| short-be7-exact | fill-initial | 2.44 | 10.2 | 0.00 | 0 | 0/10 |
| short-be7-exact | fill-slab | 2.48 | 10.8 | 0.00 | 0 | 0/10 |
| short-be7-exact | double-header | 2.54 | 10.3 | 0.00 | 0 | 0/10 |
| short-be7-exact | slot-double | 2.53 | 10.1 | 0.00 | 0 | 0/10 |
| self-hot-exact | DuckDB | 26.73 | 166.3 | 0.00 | 0 | 0/10 |
| self-hot-exact | fill-initial | 10.88 | 67.3 | 0.00 | 0 | 0/10 |
| self-hot-exact | fill-slab | 13.72 | 83.8 | 0.00 | 0 | 0/10 |
| self-hot-exact | double-header | 13.92 | 92.2 | 0.00 | 0 | 0/10 |
| self-hot-exact | slot-double | 11.72 | 77.1 | 0.00 | 0 | 0/10 |

[fill46-a](fill46-a-stats.csv)
