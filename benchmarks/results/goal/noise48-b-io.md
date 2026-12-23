### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 26.05 | 119.3 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 55.19 | 214.4 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | stream-direct | 26.12 | 117.5 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | control-copy | 26.22 | 117.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 13.54 | 59.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 36.12 | 146.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | stream-direct | 13.53 | 61.9 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | control-copy | 13.96 | 62.1 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v47 | 260.70 | 1867.7 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 430.90 | 3303.7 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | stream-direct | 260.18 | 1841.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | control-copy | 276.35 | 1970.8 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 268.90 | 1958.2 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | DuckDB | 409.31 | 3124.8 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | stream-direct | 289.23 | 1967.0 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | control-copy | 262.01 | 1890.3 | 0.00 | 0 | 0/24 |
| mix-dense | v47 | 10.61 | 68.2 | 0.00 | 0 | 0/24 |
| mix-dense | DuckDB | 5.83 | 26.3 | 0.00 | 0 | 0/24 |
| mix-dense | stream-direct | 10.82 | 69.3 | 0.00 | 0 | 0/24 |
| mix-dense | control-copy | 10.60 | 67.9 | 0.00 | 0 | 0/24 |
| mix-long | v47 | 16.46 | 96.8 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 17.61 | 103.8 | 0.00 | 0 | 0/24 |
| mix-long | stream-direct | 16.28 | 93.7 | 0.00 | 0 | 0/24 |
| mix-long | control-copy | 16.43 | 94.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 49.37 | 251.5 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 59.42 | 379.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | stream-direct | 46.77 | 237.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | control-copy | 50.24 | 259.6 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 45.24 | 231.5 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 73.77 | 493.0 | 0.00 | 0 | 0/24 |
| report-Q14-8 | stream-direct | 43.58 | 218.0 | 0.00 | 0 | 0/24 |
| report-Q14-8 | control-copy | 44.94 | 228.6 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 52.55 | 361.9 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 122.37 | 902.1 | 0.00 | 0 | 0/24 |
| report-Q11-100 | stream-direct | 50.58 | 354.9 | 0.00 | 0 | 0/24 |
| report-Q11-100 | control-copy | 53.10 | 369.2 | 0.00 | 0 | 0/24 |
| report-Q9-100 | v47 | 226.52 | 1512.0 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 402.65 | 3112.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | stream-direct | 211.65 | 1408.5 | 0.00 | 0 | 0/24 |
| report-Q9-100 | control-copy | 217.92 | 1467.4 | 0.00 | 0 | 0/24 |
| report-Q15-100 | v47 | 382.44 | 2789.5 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 607.61 | 4662.3 | 0.00 | 0 | 0/24 |
| report-Q15-100 | stream-direct | 351.80 | 2533.2 | 0.00 | 0 | 0/24 |
| report-Q15-100 | control-copy | 356.39 | 2603.4 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 407.39 | 2887.1 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 821.01 | 6351.9 | 0.42 | 0 | 12/24 |
| report-Q14-100 | stream-direct | 382.95 | 2737.6 | 0.00 | 0 | 0/24 |
| report-Q14-100 | control-copy | 388.59 | 2808.0 | 0.00 | 0 | 0/24 |

[noise48-b](noise48-b-stats.csv)
