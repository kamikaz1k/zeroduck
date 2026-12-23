### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 77.62 | 327.9 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | double-header | 34.42 | 164.7 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | fill-slab | 33.76 | 142.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | fill-initial | 32.47 | 159.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 33.31 | 163.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 39.80 | 167.0 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | double-header | 15.97 | 71.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | fill-slab | 14.45 | 64.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | fill-initial | 14.51 | 64.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 14.78 | 66.6 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 550.74 | 4236.2 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | double-header | 326.58 | 2343.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | fill-slab | 284.87 | 2005.1 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | fill-initial | 333.96 | 2401.6 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 376.27 | 2801.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 532.13 | 4096.0 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | double-header | 357.53 | 2666.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | fill-slab | 377.40 | 2619.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | fill-initial | 338.68 | 2447.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 303.42 | 2216.2 | 0.00 | 0 | 0/10 |
| self-hot-exact | DuckDB | 19.97 | 127.4 | 0.00 | 0 | 0/10 |
| self-hot-exact | double-header | 9.42 | 61.0 | 0.00 | 0 | 0/10 |
| self-hot-exact | fill-slab | 10.22 | 59.5 | 0.00 | 0 | 0/10 |
| self-hot-exact | fill-initial | 9.31 | 59.1 | 0.00 | 0 | 0/10 |
| self-hot-exact | slot-double | 9.32 | 59.5 | 0.00 | 0 | 0/10 |
| short-be7-exact | DuckDB | 4.06 | 15.1 | 0.00 | 0 | 0/10 |
| short-be7-exact | double-header | 2.05 | 8.5 | 0.00 | 0 | 0/10 |
| short-be7-exact | fill-slab | 2.00 | 8.7 | 0.00 | 0 | 0/10 |
| short-be7-exact | fill-initial | 2.01 | 8.5 | 0.00 | 0 | 0/10 |
| short-be7-exact | slot-double | 2.00 | 8.4 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | DuckDB | 6.02 | 25.8 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | double-header | 1.46 | 5.7 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | fill-slab | 1.63 | 5.9 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | fill-initial | 1.51 | 5.8 | 0.00 | 0 | 0/10 |
| exact-MobilePhoneModel-8 | slot-double | 1.43 | 5.6 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | DuckDB | 181.70 | 1284.0 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | double-header | 142.02 | 811.0 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | fill-slab | 137.41 | 799.7 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | fill-initial | 130.34 | 767.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | slot-double | 127.69 | 794.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 183.74 | 1204.4 | 0.00 | 0 | 0/10 |
| exact-URL-8 | double-header | 133.10 | 790.9 | 0.00 | 0 | 0/10 |
| exact-URL-8 | fill-slab | 120.08 | 776.9 | 0.00 | 0 | 0/10 |
| exact-URL-8 | fill-initial | 123.68 | 731.8 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 118.76 | 720.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 262.67 | 1696.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | double-header | 178.54 | 1150.7 | 0.00 | 0 | 0/10 |
| exact-Title-8 | fill-slab | 169.40 | 1119.3 | 0.00 | 0 | 0/10 |
| exact-Title-8 | fill-initial | 147.29 | 938.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 171.04 | 1092.8 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | DuckDB | 23.70 | 138.8 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | double-header | 26.87 | 170.2 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | fill-slab | 25.31 | 152.0 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | fill-initial | 27.41 | 160.5 | 0.00 | 0 | 0/10 |
| many-sparse-SNAPPY-group | slot-double | 27.75 | 169.3 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 45.80 | 319.3 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | double-header | 83.16 | 579.1 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | fill-slab | 92.62 | 645.4 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | fill-initial | 88.87 | 603.5 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 87.31 | 606.8 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 42.42 | 279.0 | 0.00 | 0 | 0/10 |
| self-many-exact | double-header | 35.13 | 242.9 | 0.00 | 0 | 0/10 |
| self-many-exact | fill-slab | 35.78 | 242.9 | 0.00 | 0 | 0/10 |
| self-many-exact | fill-initial | 34.74 | 237.4 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 34.24 | 239.2 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 52.20 | 353.2 | 0.00 | 0 | 0/10 |
| self-many-group | double-header | 56.97 | 402.4 | 0.00 | 0 | 0/10 |
| self-many-group | fill-slab | 53.22 | 367.2 | 0.00 | 0 | 0/10 |
| self-many-group | fill-initial | 55.61 | 385.6 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 59.87 | 397.4 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 22.32 | 142.7 | 0.00 | 0 | 0/10 |
| self-spread-group | double-header | 14.10 | 96.8 | 0.00 | 0 | 0/10 |
| self-spread-group | fill-slab | 14.37 | 98.1 | 0.00 | 0 | 0/10 |
| self-spread-group | fill-initial | 14.40 | 98.5 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 14.05 | 95.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 60.87 | 407.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | double-header | 57.14 | 312.2 | 0.00 | 0 | 1/10 |
| report-Q15-8 | fill-slab | 53.59 | 286.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | fill-initial | 54.22 | 288.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 55.75 | 313.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 82.42 | 562.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | double-header | 51.49 | 277.9 | 0.00 | 0 | 0/10 |
| report-Q14-8 | fill-slab | 53.53 | 278.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | fill-initial | 50.54 | 276.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 51.76 | 279.1 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 48.75 | 311.7 | 0.00 | 0 | 0/10 |
| top8 | double-header | 38.18 | 203.9 | 0.00 | 0 | 0/10 |
| top8 | fill-slab | 35.33 | 182.6 | 0.00 | 0 | 0/10 |
| top8 | fill-initial | 39.27 | 192.5 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 35.39 | 182.9 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 50.58 | 307.8 | 0.00 | 0 | 0/10 |
| phrases8 | double-header | 32.94 | 175.8 | 0.00 | 0 | 0/10 |
| phrases8 | fill-slab | 34.00 | 180.1 | 0.00 | 0 | 0/10 |
| phrases8 | fill-initial | 34.34 | 182.4 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 30.66 | 164.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 789.19 | 6080.8 | 0.00 | 0 | 1/10 |
| report-Q15-100 | double-header | 442.22 | 3269.1 | 0.00 | 0 | 1/10 |
| report-Q15-100 | fill-slab | 515.59 | 3779.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | fill-initial | 515.78 | 3857.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 510.61 | 3804.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1148.26 | 8723.3 | 11.03 | 0 | 10/10 |
| report-Q14-100 | double-header | 686.85 | 5156.8 | 0.00 | 0 | 2/10 |
| report-Q14-100 | fill-slab | 644.63 | 4579.7 | 0.00 | 0 | 2/10 |
| report-Q14-100 | fill-initial | 512.46 | 3772.3 | 0.00 | 0 | 1/10 |
| report-Q14-100 | slot-double | 566.81 | 4109.6 | 0.00 | 0 | 1/10 |

[fill46-b](fill46-b-stats.csv)
