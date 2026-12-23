### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 58.92 | 242.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | tier-32 | 28.46 | 127.7 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | tier-16 | 28.26 | 131.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | tier-4 | 28.17 | 131.4 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | slot-double | 27.95 | 126.6 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 34.96 | 145.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | tier-32 | 13.70 | 59.8 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | tier-16 | 13.17 | 59.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | tier-4 | 13.29 | 59.5 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | slot-double | 12.68 | 58.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 425.59 | 3273.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | tier-32 | 296.57 | 2205.9 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | tier-16 | 296.00 | 2127.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | tier-4 | 289.73 | 2116.8 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | slot-double | 294.05 | 2156.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 524.40 | 4061.2 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | tier-32 | 299.19 | 2168.1 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | tier-16 | 279.65 | 2044.7 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | tier-4 | 324.97 | 2373.6 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | slot-double | 322.15 | 2389.0 | 0.00 | 0 | 0/10 |
| short-collisions-exact | DuckDB | 4.04 | 14.2 | 0.00 | 0 | 0/10 |
| short-collisions-exact | tier-32 | 4.00 | 17.9 | 0.00 | 0 | 0/10 |
| short-collisions-exact | tier-16 | 4.03 | 17.6 | 0.00 | 0 | 0/10 |
| short-collisions-exact | tier-4 | 4.06 | 18.1 | 0.00 | 0 | 0/10 |
| short-collisions-exact | slot-double | 3.70 | 16.8 | 0.00 | 0 | 0/10 |
| short-be7-group | DuckDB | 4.51 | 17.0 | 0.00 | 0 | 0/10 |
| short-be7-group | tier-32 | 3.08 | 16.7 | 0.00 | 0 | 0/10 |
| short-be7-group | tier-16 | 2.99 | 16.5 | 0.00 | 0 | 0/10 |
| short-be7-group | tier-4 | 2.92 | 15.9 | 0.00 | 0 | 0/10 |
| short-be7-group | slot-double | 2.88 | 16.3 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | DuckDB | 181.84 | 1261.6 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | tier-32 | 147.12 | 850.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | tier-16 | 126.45 | 789.2 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | tier-4 | 121.54 | 729.3 | 0.00 | 0 | 0/10 |
| exact-Referer-8 | slot-double | 117.08 | 703.6 | 0.00 | 0 | 0/10 |
| exact-URL-8 | DuckDB | 201.32 | 1383.5 | 0.00 | 0 | 0/10 |
| exact-URL-8 | tier-32 | 139.38 | 876.2 | 0.00 | 0 | 0/10 |
| exact-URL-8 | tier-16 | 137.90 | 824.3 | 0.00 | 0 | 0/10 |
| exact-URL-8 | tier-4 | 126.95 | 800.9 | 0.00 | 0 | 0/10 |
| exact-URL-8 | slot-double | 124.34 | 766.6 | 0.00 | 0 | 0/10 |
| exact-Title-8 | DuckDB | 207.71 | 1373.1 | 0.00 | 0 | 0/10 |
| exact-Title-8 | tier-32 | 152.50 | 938.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | tier-16 | 138.97 | 879.5 | 0.00 | 0 | 0/10 |
| exact-Title-8 | tier-4 | 155.95 | 975.8 | 0.00 | 0 | 0/10 |
| exact-Title-8 | slot-double | 170.55 | 1113.2 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | DuckDB | 69.66 | 466.0 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | tier-32 | 106.64 | 747.5 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | tier-16 | 97.02 | 662.3 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | tier-4 | 97.41 | 691.9 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-group | slot-double | 90.27 | 630.6 | 0.00 | 0 | 0/10 |
| self-many-exact | DuckDB | 42.66 | 296.2 | 0.00 | 0 | 0/10 |
| self-many-exact | tier-32 | 33.92 | 232.9 | 0.00 | 0 | 0/10 |
| self-many-exact | tier-16 | 33.38 | 225.8 | 0.00 | 0 | 0/10 |
| self-many-exact | tier-4 | 33.38 | 229.3 | 0.00 | 0 | 0/10 |
| self-many-exact | slot-double | 32.37 | 223.5 | 0.00 | 0 | 0/10 |
| self-hot-group | DuckDB | 28.66 | 194.4 | 0.00 | 0 | 0/10 |
| self-hot-group | tier-32 | 15.36 | 105.5 | 0.00 | 0 | 0/10 |
| self-hot-group | tier-16 | 15.04 | 102.6 | 0.00 | 0 | 0/10 |
| self-hot-group | tier-4 | 15.58 | 107.3 | 0.00 | 0 | 0/10 |
| self-hot-group | slot-double | 15.80 | 108.4 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 52.82 | 363.8 | 0.00 | 0 | 0/10 |
| self-many-group | tier-32 | 54.74 | 378.8 | 0.00 | 0 | 0/10 |
| self-many-group | tier-16 | 53.62 | 366.3 | 0.00 | 0 | 0/10 |
| self-many-group | tier-4 | 63.04 | 434.9 | 0.00 | 0 | 0/10 |
| self-many-group | slot-double | 59.64 | 406.2 | 0.00 | 0 | 0/10 |
| self-spread-group | DuckDB | 22.14 | 139.1 | 0.00 | 0 | 0/10 |
| self-spread-group | tier-32 | 14.92 | 101.4 | 0.00 | 0 | 0/10 |
| self-spread-group | tier-16 | 15.19 | 102.7 | 0.00 | 0 | 0/10 |
| self-spread-group | tier-4 | 15.04 | 100.8 | 0.00 | 0 | 0/10 |
| self-spread-group | slot-double | 15.26 | 103.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 76.96 | 487.4 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tier-32 | 68.71 | 396.6 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tier-16 | 66.03 | 377.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | tier-4 | 59.90 | 344.5 | 0.00 | 0 | 0/10 |
| report-Q15-8 | slot-double | 60.97 | 321.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 95.36 | 655.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tier-32 | 59.10 | 305.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tier-16 | 52.34 | 288.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | tier-4 | 58.37 | 312.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | slot-double | 59.55 | 307.3 | 0.00 | 0 | 0/10 |
| top8 | DuckDB | 43.69 | 295.7 | 0.00 | 0 | 0/10 |
| top8 | tier-32 | 34.45 | 180.1 | 0.00 | 0 | 0/10 |
| top8 | tier-16 | 35.78 | 175.8 | 0.00 | 0 | 0/10 |
| top8 | tier-4 | 34.97 | 174.8 | 0.00 | 0 | 0/10 |
| top8 | slot-double | 33.81 | 171.2 | 0.00 | 0 | 0/10 |
| phrases8 | DuckDB | 38.73 | 251.7 | 0.00 | 0 | 0/10 |
| phrases8 | tier-32 | 30.23 | 168.6 | 0.00 | 0 | 0/10 |
| phrases8 | tier-16 | 29.29 | 160.5 | 0.00 | 0 | 0/10 |
| phrases8 | tier-4 | 29.77 | 160.5 | 0.00 | 0 | 0/10 |
| phrases8 | slot-double | 29.56 | 159.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 702.72 | 5413.4 | 0.00 | 0 | 1/10 |
| report-Q15-100 | tier-32 | 530.18 | 3921.0 | 0.00 | 0 | 0/10 |
| report-Q15-100 | tier-16 | 444.84 | 3302.5 | 0.00 | 0 | 0/10 |
| report-Q15-100 | tier-4 | 488.33 | 3571.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | slot-double | 476.64 | 3498.8 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 1352.44 | 10479.5 | 4.23 | 0 | 9/10 |
| report-Q14-100 | tier-32 | 568.48 | 4178.6 | 0.00 | 0 | 3/10 |
| report-Q14-100 | tier-16 | 479.25 | 3520.1 | 0.00 | 0 | 2/10 |
| report-Q14-100 | tier-4 | 505.64 | 3690.5 | 0.00 | 0 | 1/10 |
| report-Q14-100 | slot-double | 468.36 | 3424.6 | 0.00 | 0 | 1/10 |

[tier46-b](tier46-b-stats.csv)
