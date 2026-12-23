### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 62.70 | 254.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | counter-two | 30.10 | 150.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | counter-half | 30.36 | 138.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | counter-wide | 30.77 | 143.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 31.61 | 150.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 40.78 | 173.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | counter-two | 14.82 | 68.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | counter-half | 15.59 | 70.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | counter-wide | 15.85 | 67.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 16.15 | 77.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 487.74 | 3679.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | counter-two | 310.38 | 2273.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | counter-half | 307.31 | 2233.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | counter-wide | 338.69 | 2451.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 341.11 | 2446.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 562.86 | 4324.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | counter-two | 317.57 | 2286.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | counter-half | 316.11 | 2284.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | counter-wide | 314.39 | 2318.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 323.36 | 2371.0 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 118.76 | 871.3 | 0.00 | 0 | 0/20 |
| pairs-taxi | counter-two | 248.00 | 1672.7 | 0.00 | 0 | 0/20 |
| pairs-taxi | counter-half | 241.31 | 1588.8 | 0.00 | 0 | 0/20 |
| pairs-taxi | counter-wide | 226.50 | 1507.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 244.08 | 1640.5 | 0.00 | 0 | 0/20 |
| pairs-runs | DuckDB | 18.14 | 115.6 | 0.00 | 0 | 0/20 |
| pairs-runs | counter-two | 8.06 | 47.2 | 0.00 | 0 | 0/20 |
| pairs-runs | counter-half | 8.32 | 49.2 | 0.00 | 0 | 0/20 |
| pairs-runs | counter-wide | 8.67 | 49.6 | 0.00 | 0 | 0/20 |
| pairs-runs | v47 | 8.72 | 48.6 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 19.58 | 121.9 | 0.00 | 0 | 0/20 |
| distinct-hot | counter-two | 9.77 | 55.8 | 0.00 | 0 | 0/20 |
| distinct-hot | counter-half | 9.63 | 54.7 | 0.00 | 0 | 0/20 |
| distinct-hot | counter-wide | 9.76 | 56.3 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 10.11 | 57.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 164.79 | 1160.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | counter-two | 120.75 | 756.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | counter-half | 124.86 | 764.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | counter-wide | 135.91 | 793.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 115.45 | 706.4 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 53.65 | 378.8 | 0.00 | 0 | 0/20 |
| self-many-group | counter-two | 51.43 | 344.0 | 0.00 | 0 | 0/20 |
| self-many-group | counter-half | 52.65 | 349.0 | 0.00 | 0 | 0/20 |
| self-many-group | counter-wide | 55.41 | 372.9 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 52.35 | 366.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 490.68 | 3778.1 | 0.00 | 0 | 0/20 |
| report-Q9-100 | counter-two | 235.84 | 1577.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | counter-half | 255.90 | 1747.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | counter-wide | 244.75 | 1672.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 285.95 | 2008.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 137.92 | 1030.1 | 0.00 | 0 | 1/20 |
| report-Q11-100 | counter-two | 60.81 | 424.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | counter-half | 61.43 | 445.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | counter-wide | 58.89 | 403.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 57.18 | 409.6 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1252.30 | 9521.4 | 10.01 | 0 | 16/20 |
| report-Q14-100 | counter-two | 553.49 | 4011.2 | 0.00 | 0 | 1/20 |
| report-Q14-100 | counter-half | 628.28 | 4650.0 | 0.00 | 0 | 1/20 |
| report-Q14-100 | counter-wide | 559.86 | 4146.8 | 0.00 | 0 | 1/20 |
| report-Q14-100 | v47 | 594.42 | 4324.1 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 8.22 | 43.6 | 0.00 | 0 | 0/20 |
| composite-hot | counter-two | 6.49 | 38.5 | 0.00 | 0 | 0/20 |
| composite-hot | counter-half | 6.48 | 40.9 | 0.00 | 0 | 0/20 |
| composite-hot | counter-wide | 6.45 | 40.0 | 0.00 | 0 | 0/20 |
| composite-hot | v47 | 7.02 | 45.0 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 22.99 | 142.0 | 0.00 | 0 | 0/20 |
| composite-wide | counter-two | 32.13 | 194.4 | 0.00 | 0 | 0/20 |
| composite-wide | counter-half | 30.34 | 181.0 | 0.00 | 0 | 0/20 |
| composite-wide | counter-wide | 35.17 | 201.1 | 0.00 | 0 | 0/20 |
| composite-wide | v47 | 33.87 | 205.0 | 0.00 | 0 | 0/20 |
| composite-sparse | DuckDB | 6.52 | 30.7 | 0.00 | 0 | 0/20 |
| composite-sparse | counter-two | 5.58 | 32.7 | 0.00 | 0 | 0/20 |
| composite-sparse | counter-half | 5.88 | 32.3 | 0.00 | 0 | 0/20 |
| composite-sparse | counter-wide | 5.75 | 32.8 | 0.00 | 0 | 0/20 |
| composite-sparse | v47 | 5.56 | 33.1 | 0.00 | 0 | 0/20 |
| composite-one | DuckDB | 20.46 | 129.5 | 0.00 | 0 | 0/20 |
| composite-one | counter-two | 20.90 | 136.7 | 0.00 | 0 | 0/20 |
| composite-one | counter-half | 20.46 | 135.3 | 0.00 | 0 | 0/20 |
| composite-one | counter-wide | 21.24 | 137.5 | 0.00 | 0 | 0/20 |
| composite-one | v47 | 20.34 | 132.9 | 0.00 | 0 | 0/20 |
| mix-both | DuckDB | 16.63 | 90.7 | 0.00 | 0 | 0/20 |
| mix-both | counter-two | 25.56 | 153.3 | 0.00 | 0 | 0/20 |
| mix-both | counter-half | 25.12 | 145.3 | 0.00 | 0 | 0/20 |
| mix-both | counter-wide | 20.07 | 122.3 | 0.00 | 0 | 0/20 |
| mix-both | v47 | 29.10 | 173.4 | 0.00 | 0 | 0/20 |
| mix-many | DuckDB | 14.38 | 81.7 | 0.00 | 0 | 0/20 |
| mix-many | counter-two | 19.82 | 117.8 | 0.00 | 0 | 0/20 |
| mix-many | counter-half | 20.58 | 121.4 | 0.00 | 0 | 0/20 |
| mix-many | counter-wide | 20.61 | 125.3 | 0.00 | 0 | 0/20 |
| mix-many | v47 | 21.05 | 127.5 | 0.00 | 0 | 0/20 |
| mix-long | DuckDB | 18.71 | 110.7 | 0.00 | 0 | 0/20 |
| mix-long | counter-two | 17.74 | 105.3 | 0.00 | 0 | 0/20 |
| mix-long | counter-half | 18.58 | 108.8 | 0.00 | 0 | 0/20 |
| mix-long | counter-wide | 18.92 | 112.2 | 0.00 | 0 | 0/20 |
| mix-long | v47 | 17.97 | 112.7 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 18.81 | 100.2 | 0.00 | 0 | 0/20 |
| mix-low | counter-two | 31.89 | 195.6 | 0.00 | 0 | 0/20 |
| mix-low | counter-half | 25.49 | 147.9 | 0.00 | 0 | 0/20 |
| mix-low | counter-wide | 33.94 | 229.0 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 28.37 | 172.9 | 0.00 | 0 | 0/20 |
| mix-dense | DuckDB | 6.55 | 30.1 | 0.00 | 0 | 0/20 |
| mix-dense | counter-two | 10.96 | 70.2 | 0.00 | 0 | 0/20 |
| mix-dense | counter-half | 12.05 | 75.3 | 0.00 | 0 | 0/20 |
| mix-dense | counter-wide | 11.25 | 71.3 | 0.00 | 0 | 0/20 |
| mix-dense | v47 | 11.70 | 73.0 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 13.27 | 74.6 | 0.00 | 0 | 0/20 |
| mix-high | counter-two | 18.17 | 108.4 | 0.00 | 0 | 0/20 |
| mix-high | counter-half | 18.49 | 113.0 | 0.00 | 0 | 0/20 |
| mix-high | counter-wide | 17.51 | 108.5 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 17.28 | 103.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 63.29 | 401.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | counter-two | 49.87 | 265.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | counter-half | 51.07 | 271.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | counter-wide | 49.97 | 271.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.37 | 259.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 715.21 | 5491.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | counter-two | 472.53 | 3493.0 | 0.00 | 0 | 0/20 |
| report-Q15-100 | counter-half | 465.02 | 3453.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | counter-wide | 525.12 | 3912.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 485.87 | 3586.4 | 0.00 | 0 | 0/20 |

[counter48-b](counter48-b-stats.csv)
