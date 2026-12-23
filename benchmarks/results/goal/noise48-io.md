### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 25.92 | 118.4 | 0.00 | 0 | 0/48 |
| Q37 URL ranking | DuckDB | 55.66 | 217.8 | 0.00 | 0 | 0/48 |
| Q37 URL ranking | control-copy | 25.96 | 117.5 | 0.00 | 0 | 0/48 |
| Q37 URL ranking | stream-direct | 26.08 | 117.7 | 0.00 | 0 | 0/48 |
| Q38 Title ranking | v47 | 13.04 | 58.4 | 0.00 | 0 | 0/48 |
| Q38 Title ranking | DuckDB | 34.84 | 141.7 | 0.00 | 0 | 0/48 |
| Q38 Title ranking | control-copy | 13.39 | 59.4 | 0.00 | 0 | 0/48 |
| Q38 Title ranking | stream-direct | 13.20 | 59.2 | 0.00 | 0 | 0/48 |
| Q6 distinct phrases | v47 | 248.49 | 1804.6 | 0.00 | 0 | 0/48 |
| Q6 distinct phrases | DuckDB | 397.28 | 3038.4 | 0.00 | 0 | 0/48 |
| Q6 distinct phrases | control-copy | 251.34 | 1778.9 | 0.00 | 0 | 0/48 |
| Q6 distinct phrases | stream-direct | 245.60 | 1763.5 | 0.00 | 0 | 0/48 |
| Q13 phrase ranking | v47 | 264.43 | 1929.5 | 0.00 | 0 | 0/48 |
| Q13 phrase ranking | DuckDB | 403.73 | 3081.4 | 0.00 | 0 | 0/48 |
| Q13 phrase ranking | control-copy | 262.56 | 1887.4 | 0.00 | 0 | 0/48 |
| Q13 phrase ranking | stream-direct | 269.22 | 1934.0 | 0.00 | 0 | 0/48 |
| report-Q14-100 | v47 | 387.81 | 2820.0 | 0.00 | 0 | 4/48 |
| report-Q14-100 | DuckDB | 878.71 | 6753.5 | 1.46 | 0 | 32/48 |
| report-Q14-100 | control-copy | 386.62 | 2782.0 | 0.00 | 0 | 5/48 |
| report-Q14-100 | stream-direct | 372.58 | 2684.0 | 0.00 | 0 | 4/48 |
| report-Q15-100 | v47 | 364.57 | 2664.0 | 0.00 | 0 | 0/48 |
| report-Q15-100 | DuckDB | 599.64 | 4629.6 | 0.00 | 0 | 0/48 |
| report-Q15-100 | control-copy | 362.69 | 2646.4 | 0.00 | 0 | 0/48 |
| report-Q15-100 | stream-direct | 352.12 | 2523.8 | 0.00 | 0 | 0/48 |
| report-Q9-100 | v47 | 216.48 | 1425.9 | 0.00 | 0 | 0/48 |
| report-Q9-100 | DuckDB | 403.33 | 3113.8 | 0.00 | 0 | 0/48 |
| report-Q9-100 | control-copy | 215.78 | 1440.2 | 0.00 | 0 | 0/48 |
| report-Q9-100 | stream-direct | 213.38 | 1415.1 | 0.00 | 0 | 0/48 |
| report-Q11-100 | v47 | 52.55 | 361.2 | 0.00 | 0 | 0/48 |
| report-Q11-100 | DuckDB | 121.16 | 903.9 | 0.00 | 0 | 0/48 |
| report-Q11-100 | control-copy | 53.10 | 364.7 | 0.00 | 0 | 0/48 |
| report-Q11-100 | stream-direct | 51.93 | 357.9 | 0.00 | 0 | 0/48 |
| report-Q14-8 | v47 | 46.06 | 234.8 | 0.00 | 0 | 0/48 |
| report-Q14-8 | DuckDB | 74.22 | 499.0 | 0.00 | 0 | 1/48 |
| report-Q14-8 | control-copy | 45.40 | 230.8 | 0.00 | 0 | 0/48 |
| report-Q14-8 | stream-direct | 43.97 | 223.7 | 0.00 | 0 | 0/48 |
| report-Q15-8 | v47 | 50.46 | 264.7 | 0.00 | 0 | 0/48 |
| report-Q15-8 | DuckDB | 61.81 | 389.9 | 0.00 | 0 | 0/48 |
| report-Q15-8 | control-copy | 50.24 | 262.6 | 0.00 | 0 | 0/48 |
| report-Q15-8 | stream-direct | 48.16 | 252.6 | 0.00 | 0 | 0/48 |
| mix-long | v47 | 16.39 | 95.9 | 0.00 | 0 | 0/48 |
| mix-long | DuckDB | 16.86 | 98.9 | 0.00 | 0 | 0/48 |
| mix-long | control-copy | 16.27 | 92.4 | 0.00 | 0 | 0/48 |
| mix-long | stream-direct | 16.30 | 93.2 | 0.00 | 0 | 0/48 |
| mix-dense | v47 | 10.64 | 67.9 | 0.00 | 0 | 0/48 |
| mix-dense | DuckDB | 5.63 | 25.6 | 0.00 | 0 | 0/48 |
| mix-dense | control-copy | 10.57 | 67.8 | 0.00 | 0 | 0/48 |
| mix-dense | stream-direct | 10.72 | 68.6 | 0.00 | 0 | 0/48 |

[noise48-a](noise48-a-stats.csv) · [noise48-b](noise48-b-stats.csv)
