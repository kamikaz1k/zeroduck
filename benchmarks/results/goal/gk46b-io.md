### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 57.20 | 230.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-keys | 28.03 | 139.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 27.93 | 132.6 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 35.56 | 146.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gate-keys | 13.96 | 63.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 14.08 | 63.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 448.41 | 3438.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gate-keys | 275.04 | 1959.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v45 | 296.73 | 2113.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 431.61 | 3329.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-keys | 279.31 | 1995.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v45 | 307.27 | 1952.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 703.42 | 5413.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gate-keys | 440.94 | 3278.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v45 | 809.56 | 5434.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 961.76 | 7406.1 | 4.23 | 0 | 9/12 |
| report-Q14-100 | gate-keys | 501.37 | 3673.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v45 | 719.54 | 5112.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 132.24 | 990.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | gate-keys | 71.04 | 516.6 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v45 | 67.69 | 487.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 64.55 | 407.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | gate-keys | 50.86 | 261.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v45 | 53.30 | 270.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 73.03 | 491.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | gate-keys | 46.87 | 243.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v45 | 49.87 | 255.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 15.69 | 85.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | gate-keys | 13.15 | 63.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 12.47 | 63.9 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 19.50 | 120.8 | 0.00 | 0 | 0/12 |
| distinct-hot | gate-keys | 10.07 | 59.8 | 0.00 | 0 | 0/12 |
| distinct-hot | v45 | 10.79 | 62.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 7.68 | 39.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | gate-keys | 7.12 | 40.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | v45 | 7.58 | 42.4 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 20.97 | 131.3 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-keys | 15.86 | 101.8 | 0.00 | 0 | 0/12 |
| distinct-wide | v45 | 16.13 | 102.2 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 30.16 | 204.5 | 0.00 | 0 | 0/12 |
| distinct-one | gate-keys | 25.33 | 158.2 | 0.00 | 0 | 0/12 |
| distinct-one | v45 | 26.58 | 165.3 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.71 | 41.3 | 0.00 | 0 | 0/12 |
| composite-hot | gate-keys | 6.62 | 40.8 | 0.00 | 0 | 0/12 |
| composite-hot | v45 | 6.69 | 41.8 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 6.99 | 33.3 | 0.00 | 0 | 0/12 |
| composite-sparse | gate-keys | 5.48 | 31.8 | 0.00 | 0 | 0/12 |
| composite-sparse | v45 | 6.88 | 36.3 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 26.62 | 164.1 | 0.00 | 0 | 0/12 |
| composite-wide | gate-keys | 33.28 | 198.8 | 0.00 | 0 | 0/12 |
| composite-wide | v45 | 58.25 | 393.2 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 23.26 | 137.0 | 0.00 | 0 | 0/12 |
| composite-one | gate-keys | 25.56 | 162.9 | 0.00 | 0 | 0/12 |
| composite-one | v45 | 26.28 | 171.8 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 17.72 | 92.0 | 0.00 | 0 | 0/12 |
| mix-high | gate-keys | 65.01 | 455.2 | 0.00 | 0 | 0/12 |
| mix-high | v45 | 25.93 | 155.8 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 30.08 | 134.8 | 0.00 | 0 | 0/12 |
| mix-both | gate-keys | 59.36 | 352.3 | 0.00 | 0 | 0/12 |
| mix-both | v45 | 82.32 | 612.4 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 41.79 | 179.5 | 0.00 | 0 | 0/12 |
| mix-long | gate-keys | 89.57 | 638.6 | 0.00 | 0 | 0/12 |
| mix-long | v45 | 63.16 | 361.3 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 11.30 | 65.1 | 0.00 | 0 | 0/12 |
| mix-low | gate-keys | 16.27 | 97.0 | 0.00 | 0 | 0/12 |
| mix-low | v45 | 15.82 | 95.0 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 5.68 | 26.6 | 0.00 | 0 | 0/12 |
| mix-dense | gate-keys | 11.20 | 74.8 | 0.00 | 0 | 0/12 |
| mix-dense | v45 | 11.16 | 73.1 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 18.95 | 123.1 | 0.00 | 0 | 0/12 |
| self-spread-group | gate-keys | 13.66 | 93.3 | 0.00 | 0 | 0/12 |
| self-spread-group | v45 | 13.81 | 94.5 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 6.21 | 31.1 | 0.00 | 0 | 0/12 |
| self-dict-group | gate-keys | 3.87 | 24.8 | 0.00 | 0 | 0/12 |
| self-dict-group | v45 | 3.92 | 25.4 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 20.29 | 126.7 | 0.00 | 0 | 0/12 |
| self-hot-group | gate-keys | 14.47 | 102.3 | 0.00 | 0 | 0/12 |
| self-hot-group | v45 | 14.18 | 100.5 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 52.48 | 351.2 | 0.00 | 0 | 0/12 |
| self-many-group | gate-keys | 50.99 | 351.8 | 0.00 | 0 | 0/12 |
| self-many-group | v45 | 53.06 | 357.9 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 55.53 | 351.5 | 0.00 | 0 | 0/12 |
| top8 | gate-keys | 38.69 | 216.7 | 0.00 | 0 | 0/12 |
| top8 | v45 | 56.82 | 281.2 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 63.77 | 415.7 | 0.00 | 0 | 0/12 |
| phrases8 | gate-keys | 44.03 | 248.3 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 59.57 | 379.1 | 0.00 | 0 | 0/12 |

[gk46b](gk46b-stats.csv)
