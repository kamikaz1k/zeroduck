### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.51 | 223.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-rank | 27.80 | 133.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | gate-keys | 26.25 | 123.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v45 | 27.19 | 126.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 34.05 | 138.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gate-rank | 12.78 | 56.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | gate-keys | 12.57 | 55.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v45 | 12.64 | 56.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 380.68 | 2897.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gate-rank | 239.78 | 1743.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | gate-keys | 232.27 | 1685.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v45 | 253.32 | 1779.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 421.47 | 3230.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-rank | 258.60 | 1824.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | gate-keys | 272.53 | 1991.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v45 | 292.21 | 1940.2 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 36.26 | 226.8 | 0.00 | 0 | 0/12 |
| phrases8 | gate-rank | 28.25 | 148.9 | 0.00 | 0 | 0/12 |
| phrases8 | gate-keys | 28.22 | 149.5 | 0.00 | 0 | 0/12 |
| phrases8 | v45 | 30.75 | 158.7 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 38.95 | 248.2 | 0.00 | 0 | 0/12 |
| top8 | gate-rank | 32.37 | 156.8 | 0.00 | 0 | 0/12 |
| top8 | gate-keys | 32.94 | 163.0 | 0.00 | 0 | 0/12 |
| top8 | v45 | 35.70 | 182.2 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 41.79 | 285.0 | 0.00 | 0 | 0/12 |
| self-many-group | gate-rank | 40.44 | 282.4 | 0.00 | 0 | 0/12 |
| self-many-group | gate-keys | 42.47 | 295.8 | 0.00 | 0 | 0/12 |
| self-many-group | v45 | 41.78 | 288.5 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 20.14 | 125.2 | 0.00 | 0 | 0/12 |
| self-hot-group | gate-rank | 13.83 | 96.6 | 0.00 | 0 | 0/12 |
| self-hot-group | gate-keys | 13.12 | 92.7 | 0.00 | 0 | 0/12 |
| self-hot-group | v45 | 13.10 | 91.4 | 0.00 | 0 | 0/12 |
| self-dict-group | DuckDB | 6.09 | 30.9 | 0.00 | 0 | 0/12 |
| self-dict-group | gate-rank | 3.69 | 23.7 | 0.00 | 0 | 0/12 |
| self-dict-group | gate-keys | 3.57 | 23.3 | 0.00 | 0 | 0/12 |
| self-dict-group | v45 | 3.57 | 23.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 20.41 | 124.3 | 0.00 | 0 | 0/12 |
| self-spread-group | gate-rank | 12.86 | 87.6 | 0.00 | 0 | 0/12 |
| self-spread-group | gate-keys | 13.01 | 87.6 | 0.00 | 0 | 0/12 |
| self-spread-group | v45 | 12.69 | 87.7 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 5.27 | 25.0 | 0.00 | 0 | 0/12 |
| mix-dense | gate-rank | 10.80 | 69.3 | 0.00 | 0 | 0/12 |
| mix-dense | gate-keys | 10.46 | 68.4 | 0.00 | 0 | 0/12 |
| mix-dense | v45 | 10.53 | 69.2 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 11.43 | 63.1 | 0.00 | 0 | 0/12 |
| mix-low | gate-rank | 15.44 | 88.7 | 0.00 | 0 | 0/12 |
| mix-low | gate-keys | 15.26 | 89.5 | 0.00 | 0 | 0/12 |
| mix-low | v45 | 14.60 | 85.8 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 13.17 | 78.8 | 0.00 | 0 | 0/12 |
| mix-long | gate-rank | 15.23 | 89.6 | 0.00 | 0 | 0/12 |
| mix-long | gate-keys | 15.48 | 90.3 | 0.00 | 0 | 0/12 |
| mix-long | v45 | 15.36 | 89.7 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 10.63 | 58.1 | 0.00 | 0 | 0/12 |
| mix-both | gate-rank | 15.62 | 94.1 | 0.00 | 0 | 0/12 |
| mix-both | gate-keys | 15.40 | 92.2 | 0.00 | 0 | 0/12 |
| mix-both | v45 | 15.05 | 88.5 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 9.76 | 55.6 | 0.00 | 0 | 0/12 |
| mix-high | gate-rank | 15.46 | 89.7 | 0.00 | 0 | 0/12 |
| mix-high | gate-keys | 14.94 | 87.7 | 0.00 | 0 | 0/12 |
| mix-high | v45 | 14.63 | 85.8 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 19.06 | 116.6 | 0.00 | 0 | 0/12 |
| composite-one | gate-rank | 22.84 | 143.4 | 0.00 | 0 | 0/12 |
| composite-one | gate-keys | 21.15 | 138.7 | 0.00 | 0 | 0/12 |
| composite-one | v45 | 20.73 | 135.1 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 17.21 | 109.4 | 0.00 | 0 | 0/12 |
| composite-wide | gate-rank | 27.09 | 158.6 | 0.00 | 0 | 0/12 |
| composite-wide | gate-keys | 23.89 | 138.1 | 0.00 | 0 | 0/12 |
| composite-wide | v45 | 28.36 | 164.1 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 6.04 | 28.2 | 0.00 | 0 | 0/12 |
| composite-sparse | gate-rank | 5.03 | 30.1 | 0.00 | 0 | 0/12 |
| composite-sparse | gate-keys | 5.36 | 30.7 | 0.00 | 0 | 0/12 |
| composite-sparse | v45 | 6.08 | 35.1 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 8.27 | 45.2 | 0.00 | 0 | 0/12 |
| composite-hot | gate-rank | 6.85 | 42.5 | 0.00 | 0 | 0/12 |
| composite-hot | gate-keys | 7.17 | 44.7 | 0.00 | 0 | 0/12 |
| composite-hot | v45 | 7.03 | 41.6 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 28.47 | 192.7 | 0.00 | 0 | 0/12 |
| distinct-one | gate-rank | 22.38 | 142.7 | 0.00 | 0 | 0/12 |
| distinct-one | gate-keys | 24.42 | 149.9 | 0.00 | 0 | 0/12 |
| distinct-one | v45 | 25.24 | 157.2 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.61 | 114.8 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-rank | 15.57 | 103.2 | 0.00 | 0 | 0/12 |
| distinct-wide | gate-keys | 14.23 | 93.1 | 0.00 | 0 | 0/12 |
| distinct-wide | v45 | 14.63 | 89.1 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.40 | 30.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | gate-rank | 5.76 | 32.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | gate-keys | 5.55 | 32.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | v45 | 6.27 | 35.9 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 19.24 | 122.7 | 0.00 | 0 | 0/12 |
| distinct-hot | gate-rank | 11.26 | 61.0 | 0.00 | 0 | 0/12 |
| distinct-hot | gate-keys | 10.49 | 61.4 | 0.00 | 0 | 0/12 |
| distinct-hot | v45 | 10.06 | 59.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.38 | 65.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | gate-rank | 10.13 | 50.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | gate-keys | 9.93 | 50.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 9.90 | 48.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.24 | 492.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | gate-rank | 49.12 | 250.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | gate-keys | 47.99 | 253.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v45 | 51.92 | 258.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 58.16 | 391.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | gate-rank | 52.60 | 283.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | gate-keys | 53.19 | 280.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v45 | 56.39 | 293.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 114.89 | 856.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | gate-rank | 70.47 | 502.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | gate-keys | 63.93 | 459.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v45 | 64.53 | 474.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 928.24 | 7079.0 | 0.00 | 0 | 4/12 |
| report-Q14-100 | gate-rank | 497.44 | 3670.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | gate-keys | 442.29 | 3188.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v45 | 711.92 | 5052.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 553.36 | 4253.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gate-rank | 388.68 | 2908.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | gate-keys | 403.96 | 3019.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v45 | 457.39 | 3143.6 | 0.00 | 0 | 0/12 |

[gk46a](gk46a-stats.csv)
