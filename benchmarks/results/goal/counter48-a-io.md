### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 66.04 | 266.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | counter-wide | 30.49 | 146.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | counter-half | 31.11 | 152.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | counter-two | 31.49 | 148.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 32.52 | 151.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 37.24 | 159.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | counter-wide | 14.77 | 65.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | counter-half | 13.80 | 62.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | counter-two | 14.02 | 61.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.98 | 63.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 433.40 | 3303.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | counter-wide | 260.70 | 1905.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | counter-half | 272.08 | 1963.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | counter-two | 265.11 | 1936.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 269.93 | 1943.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 488.02 | 3719.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | counter-wide | 308.48 | 2140.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | counter-half | 287.71 | 2078.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | counter-two | 332.72 | 2415.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 304.15 | 2171.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 665.27 | 5084.2 | 0.00 | 0 | 0/20 |
| report-Q15-100 | counter-wide | 479.45 | 3556.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | counter-half | 427.48 | 3160.1 | 0.00 | 0 | 1/20 |
| report-Q15-100 | counter-two | 434.75 | 3226.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 434.97 | 3191.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 64.62 | 420.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | counter-wide | 51.55 | 275.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | counter-half | 54.09 | 290.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | counter-two | 51.72 | 276.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 50.67 | 274.7 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 14.06 | 78.4 | 0.00 | 0 | 0/20 |
| mix-high | counter-wide | 21.97 | 139.5 | 0.00 | 0 | 0/20 |
| mix-high | counter-half | 18.26 | 112.5 | 0.00 | 0 | 0/20 |
| mix-high | counter-two | 20.62 | 123.1 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 18.78 | 108.5 | 0.00 | 0 | 0/20 |
| mix-dense | DuckDB | 7.46 | 31.6 | 0.00 | 0 | 0/20 |
| mix-dense | counter-wide | 12.08 | 75.4 | 0.00 | 0 | 0/20 |
| mix-dense | counter-half | 12.65 | 80.2 | 0.00 | 0 | 0/20 |
| mix-dense | counter-two | 12.64 | 79.5 | 0.00 | 0 | 0/20 |
| mix-dense | v47 | 12.00 | 77.3 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 12.43 | 69.5 | 0.00 | 0 | 0/20 |
| mix-low | counter-wide | 18.45 | 107.1 | 0.00 | 0 | 0/20 |
| mix-low | counter-half | 17.33 | 106.6 | 0.00 | 0 | 0/20 |
| mix-low | counter-two | 17.80 | 105.0 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 17.55 | 104.6 | 0.00 | 0 | 0/20 |
| mix-long | DuckDB | 17.88 | 108.9 | 0.00 | 0 | 0/20 |
| mix-long | counter-wide | 17.98 | 107.5 | 0.00 | 0 | 0/20 |
| mix-long | counter-half | 17.94 | 105.4 | 0.00 | 0 | 0/20 |
| mix-long | counter-two | 17.54 | 105.9 | 0.00 | 0 | 0/20 |
| mix-long | v47 | 18.09 | 108.4 | 0.00 | 0 | 0/20 |
| mix-many | DuckDB | 13.68 | 73.5 | 0.00 | 0 | 0/20 |
| mix-many | counter-wide | 18.81 | 115.2 | 0.00 | 0 | 0/20 |
| mix-many | counter-half | 19.04 | 113.9 | 0.00 | 0 | 0/20 |
| mix-many | counter-two | 19.09 | 114.5 | 0.00 | 0 | 0/20 |
| mix-many | v47 | 18.65 | 112.3 | 0.00 | 0 | 0/20 |
| mix-both | DuckDB | 12.91 | 66.9 | 0.00 | 0 | 0/20 |
| mix-both | counter-wide | 18.71 | 113.8 | 0.00 | 0 | 0/20 |
| mix-both | counter-half | 18.08 | 109.3 | 0.00 | 0 | 0/20 |
| mix-both | counter-two | 17.61 | 104.4 | 0.00 | 0 | 0/20 |
| mix-both | v47 | 18.86 | 116.4 | 0.00 | 0 | 0/20 |
| composite-one | DuckDB | 23.90 | 146.1 | 0.00 | 0 | 0/20 |
| composite-one | counter-wide | 23.66 | 157.1 | 0.00 | 0 | 0/20 |
| composite-one | counter-half | 22.84 | 145.6 | 0.00 | 0 | 0/20 |
| composite-one | counter-two | 22.81 | 153.4 | 0.00 | 0 | 0/20 |
| composite-one | v47 | 21.98 | 142.5 | 0.00 | 0 | 0/20 |
| composite-sparse | DuckDB | 6.29 | 29.3 | 0.00 | 0 | 0/20 |
| composite-sparse | counter-wide | 5.77 | 32.3 | 0.00 | 0 | 0/20 |
| composite-sparse | counter-half | 5.63 | 32.3 | 0.00 | 0 | 0/20 |
| composite-sparse | counter-two | 5.64 | 32.4 | 0.00 | 0 | 0/20 |
| composite-sparse | v47 | 5.62 | 32.0 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 19.88 | 126.3 | 0.00 | 0 | 0/20 |
| composite-wide | counter-wide | 30.69 | 186.5 | 0.00 | 0 | 0/20 |
| composite-wide | counter-half | 28.46 | 167.4 | 0.00 | 0 | 0/20 |
| composite-wide | counter-two | 28.10 | 165.9 | 0.00 | 0 | 0/20 |
| composite-wide | v47 | 27.73 | 164.0 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 8.63 | 44.8 | 0.00 | 0 | 0/20 |
| composite-hot | counter-wide | 6.85 | 41.2 | 0.00 | 0 | 0/20 |
| composite-hot | counter-half | 6.58 | 40.7 | 0.00 | 0 | 0/20 |
| composite-hot | counter-two | 6.58 | 42.0 | 0.00 | 0 | 0/20 |
| composite-hot | v47 | 7.05 | 45.1 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1586.97 | 12214.4 | 4.71 | 0 | 13/20 |
| report-Q14-100 | counter-wide | 621.78 | 4580.9 | 0.00 | 0 | 0/20 |
| report-Q14-100 | counter-half | 687.39 | 4954.2 | 0.00 | 0 | 0/20 |
| report-Q14-100 | counter-two | 627.66 | 4624.5 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 598.59 | 4397.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 161.32 | 1194.7 | 0.00 | 0 | 0/20 |
| report-Q11-100 | counter-wide | 61.84 | 445.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | counter-half | 63.50 | 452.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | counter-two | 63.08 | 446.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 63.45 | 450.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 721.00 | 5541.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | counter-wide | 372.18 | 2555.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | counter-half | 307.77 | 2119.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | counter-two | 276.94 | 1879.4 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 363.85 | 2553.2 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 49.45 | 338.3 | 0.00 | 0 | 0/20 |
| self-many-group | counter-wide | 53.43 | 362.8 | 0.00 | 0 | 0/20 |
| self-many-group | counter-half | 52.56 | 363.8 | 0.00 | 0 | 0/20 |
| self-many-group | counter-two | 52.19 | 356.3 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 53.01 | 367.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 241.29 | 1668.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | counter-wide | 176.70 | 1200.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | counter-half | 150.63 | 996.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | counter-two | 164.83 | 1031.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 144.91 | 972.2 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 20.74 | 127.0 | 0.00 | 0 | 0/20 |
| distinct-hot | counter-wide | 10.33 | 60.6 | 0.00 | 0 | 0/20 |
| distinct-hot | counter-half | 10.74 | 62.0 | 0.00 | 0 | 0/20 |
| distinct-hot | counter-two | 10.08 | 59.3 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 10.09 | 58.3 | 0.00 | 0 | 0/20 |
| pairs-runs | DuckDB | 19.76 | 120.2 | 0.00 | 0 | 0/20 |
| pairs-runs | counter-wide | 8.95 | 47.5 | 0.00 | 0 | 0/20 |
| pairs-runs | counter-half | 8.76 | 47.6 | 0.00 | 0 | 0/20 |
| pairs-runs | counter-two | 9.16 | 54.5 | 0.00 | 0 | 0/20 |
| pairs-runs | v47 | 8.43 | 47.0 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 133.14 | 994.8 | 0.00 | 0 | 0/20 |
| pairs-taxi | counter-wide | 227.95 | 1496.3 | 0.00 | 0 | 0/20 |
| pairs-taxi | counter-half | 225.57 | 1449.7 | 0.00 | 0 | 0/20 |
| pairs-taxi | counter-two | 288.48 | 1956.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 232.65 | 1517.9 | 0.00 | 0 | 0/20 |

[counter48-a](counter48-a-stats.csv)
