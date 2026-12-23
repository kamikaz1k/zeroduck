### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.96 | 229.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | tier-4 | 27.91 | 127.7 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | tier-16 | 28.58 | 131.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | tier-32 | 28.82 | 133.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 27.96 | 126.1 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 33.71 | 144.6 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | tier-4 | 13.96 | 62.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | tier-16 | 13.08 | 60.1 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | tier-32 | 12.92 | 58.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 13.29 | 59.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 465.06 | 3550.3 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | tier-4 | 287.73 | 2068.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | tier-16 | 260.64 | 1942.7 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | tier-32 | 265.67 | 1965.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 294.45 | 2184.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 599.33 | 4538.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | tier-4 | 296.24 | 2153.3 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | tier-16 | 309.45 | 2290.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | tier-32 | 330.38 | 2432.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 347.98 | 2550.9 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1515.88 | 11627.9 | 4.99 | 0 | 8/10 |
| report-Q14-100 | tier-4 | 690.23 | 4909.2 | 0.00 | 0 | 0/10 |
| report-Q14-100 | tier-16 | 600.98 | 4496.9 | 0.00 | 0 | 0/10 |
| report-Q14-100 | tier-32 | 498.11 | 3647.7 | 0.00 | 0 | 2/10 |
| report-Q14-100 | slot-double | 453.56 | 3338.1 | 0.00 | 0 | 2/10 |
| report-Q15-100 | DuckDB | 865.97 | 6644.8 | 0.00 | 0 | 0/10 |
| report-Q15-100 | tier-4 | 608.56 | 4571.6 | 0.00 | 0 | 0/10 |
| report-Q15-100 | tier-16 | 541.98 | 4120.6 | 0.00 | 0 | 0/10 |
| report-Q15-100 | tier-32 | 487.28 | 3660.9 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 505.10 | 3748.2 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 48.41 | 323.1 | 0.00 | 0 | 0/10 |
| phrases8 | tier-4 | 33.45 | 184.9 | 0.00 | 0 | 0/10 |
| phrases8 | tier-16 | 35.31 | 208.1 | 0.00 | 0 | 0/10 |
| phrases8 | tier-32 | 34.24 | 201.1 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 35.38 | 199.5 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 41.33 | 271.2 | 0.00 | 0 | 0/10 |
| top8 | tier-4 | 34.50 | 168.0 | 0.00 | 0 | 0/10 |
| top8 | tier-16 | 35.35 | 177.8 | 0.00 | 0 | 0/10 |
| top8 | tier-32 | 34.92 | 174.3 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 34.41 | 169.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 83.87 | 569.1 | 0.00 | 0 | 1/10 |
| report-Q14-8 | tier-4 | 52.93 | 279.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tier-16 | 51.52 | 271.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tier-32 | 51.31 | 281.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 53.62 | 289.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 71.83 | 477.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tier-4 | 55.00 | 300.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tier-16 | 54.82 | 299.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tier-32 | 59.62 | 333.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 65.08 | 363.0 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 20.02 | 124.2 | 0.00 | 0 | 0/10 |
| self-spread-group | tier-4 | 13.58 | 89.8 | 0.00 | 0 | 0/10 |
| self-spread-group | tier-16 | 13.49 | 91.1 | 0.00 | 0 | 0/10 |
| self-spread-group | tier-32 | 13.31 | 89.8 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 13.62 | 92.1 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 57.02 | 405.4 | 0.00 | 0 | 0/10 |
| self-many-group | tier-4 | 56.81 | 387.0 | 0.00 | 0 | 0/10 |
| self-many-group | tier-16 | 56.54 | 381.4 | 0.00 | 0 | 0/10 |
| self-many-group | tier-32 | 55.15 | 378.2 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 53.54 | 372.9 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 21.87 | 139.5 | 0.00 | 0 | 0/10 |
| self-hot-group | tier-4 | 14.76 | 100.1 | 0.00 | 0 | 0/10 |
| self-hot-group | tier-16 | 14.33 | 97.0 | 0.00 | 0 | 0/10 |
| self-hot-group | tier-32 | 15.44 | 101.6 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-double | 14.48 | 99.5 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 42.75 | 296.1 | 0.00 | 0 | 0/10 |
| self-many-exact | tier-4 | 33.13 | 228.8 | 0.00 | 0 | 0/10 |
| self-many-exact | tier-16 | 33.08 | 230.3 | 0.00 | 0 | 0/10 |
| self-many-exact | tier-32 | 34.36 | 235.5 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 35.21 | 240.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 56.16 | 359.7 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | tier-4 | 89.74 | 613.8 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | tier-16 | 90.09 | 644.8 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | tier-32 | 92.69 | 643.2 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 91.22 | 639.0 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 185.97 | 1270.2 | 0.00 | 0 | 0/10 |
| exact-Title-8 | tier-4 | 142.05 | 878.0 | 0.00 | 0 | 0/10 |
| exact-Title-8 | tier-16 | 137.85 | 806.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | tier-32 | 134.32 | 842.7 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 133.60 | 857.9 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 206.72 | 1419.0 | 0.00 | 0 | 0/10 |
| exact-URL-8 | tier-4 | 129.92 | 793.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | tier-16 | 146.00 | 907.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | tier-32 | 122.51 | 736.7 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 126.28 | 778.0 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | DuckDB | 238.43 | 1691.4 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | tier-4 | 182.56 | 1155.3 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | tier-16 | 156.25 | 946.5 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | tier-32 | 162.65 | 1039.0 | 0.00 | 0 | 1/10 |
| exact-Referer-8 | slot-double | 138.71 | 830.6 | 0.00 | 0 | 0/10 |
| short-be7-group | DuckDB | 6.56 | 27.3 | 0.00 | 0 | 0/10 |
| short-be7-group | tier-4 | 4.07 | 19.8 | 0.00 | 0 | 0/10 |
| short-be7-group | tier-16 | 4.01 | 19.3 | 0.00 | 0 | 0/10 |
| short-be7-group | tier-32 | 3.97 | 20.4 | 0.00 | 0 | 0/10 |
| short-be7-group | slot-double | 4.00 | 19.6 | 0.00 | 0 | 0/10 |
| short-collisions-exact | DuckDB | 5.00 | 17.8 | 0.00 | 0 | 0/10 |
| short-collisions-exact | tier-4 | 4.47 | 21.3 | 0.00 | 0 | 0/10 |
| short-collisions-exact | tier-16 | 4.52 | 21.2 | 0.00 | 0 | 0/10 |
| short-collisions-exact | tier-32 | 4.70 | 21.4 | 0.00 | 0 | 0/10 |
| short-collisions-exact | slot-double | 4.24 | 20.0 | 0.00 | 0 | 0/10 |

[tier46-a](tier46-a-stats.csv)
