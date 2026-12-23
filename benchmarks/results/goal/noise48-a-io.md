### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 25.84 | 117.8 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 56.24 | 218.3 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | control-copy | 25.75 | 116.6 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | stream-direct | 25.96 | 118.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 13.01 | 57.7 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 34.27 | 140.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | control-copy | 12.99 | 57.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | stream-direct | 13.09 | 58.7 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v47 | 239.62 | 1719.6 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 370.36 | 2828.0 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | control-copy | 243.55 | 1741.3 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | stream-direct | 238.27 | 1720.1 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 260.07 | 1878.8 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | DuckDB | 394.95 | 3031.6 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | control-copy | 263.25 | 1880.1 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | stream-direct | 261.58 | 1888.1 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 381.47 | 2714.8 | 0.00 | 0 | 4/24 |
| report-Q14-100 | DuckDB | 887.37 | 6826.4 | 3.85 | 0 | 20/24 |
| report-Q14-100 | control-copy | 382.61 | 2736.0 | 0.00 | 0 | 5/24 |
| report-Q14-100 | stream-direct | 367.70 | 2609.0 | 0.00 | 0 | 4/24 |
| report-Q15-100 | v47 | 362.43 | 2642.5 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 587.38 | 4530.7 | 0.00 | 0 | 0/24 |
| report-Q15-100 | control-copy | 371.02 | 2720.9 | 0.00 | 0 | 0/24 |
| report-Q15-100 | stream-direct | 352.17 | 2522.3 | 0.00 | 0 | 0/24 |
| report-Q9-100 | v47 | 211.99 | 1402.0 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 407.97 | 3154.9 | 0.00 | 0 | 0/24 |
| report-Q9-100 | control-copy | 213.45 | 1406.4 | 0.00 | 0 | 0/24 |
| report-Q9-100 | stream-direct | 215.32 | 1429.3 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 51.70 | 361.2 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 120.53 | 913.1 | 0.00 | 0 | 0/24 |
| report-Q11-100 | control-copy | 52.48 | 362.2 | 0.00 | 0 | 0/24 |
| report-Q11-100 | stream-direct | 53.08 | 359.5 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 48.41 | 260.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 87.28 | 575.3 | 0.00 | 0 | 1/24 |
| report-Q14-8 | control-copy | 48.02 | 258.5 | 0.00 | 0 | 0/24 |
| report-Q14-8 | stream-direct | 47.19 | 249.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 53.95 | 294.1 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 62.09 | 407.9 | 0.00 | 0 | 0/24 |
| report-Q15-8 | control-copy | 50.28 | 263.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | stream-direct | 49.16 | 259.8 | 0.00 | 0 | 0/24 |
| mix-long | v47 | 16.19 | 94.7 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 16.63 | 97.8 | 0.00 | 0 | 0/24 |
| mix-long | control-copy | 16.19 | 91.5 | 0.00 | 0 | 0/24 |
| mix-long | stream-direct | 16.30 | 92.7 | 0.00 | 0 | 0/24 |
| mix-dense | v47 | 10.70 | 66.9 | 0.00 | 0 | 0/24 |
| mix-dense | DuckDB | 5.55 | 25.3 | 0.00 | 0 | 0/24 |
| mix-dense | control-copy | 10.56 | 67.8 | 0.00 | 0 | 0/24 |
| mix-dense | stream-direct | 10.52 | 68.0 | 0.00 | 0 | 0/24 |

[noise48-a](noise48-a-stats.csv)
