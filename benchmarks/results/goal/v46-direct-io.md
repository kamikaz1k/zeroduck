### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 31.00 | 223.0 | 0.00 | 0 | 0/20 |
| NYC taxi | v46 | 11.29 | 83.6 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 9.31 | 55.1 | 0.00 | 0 | 0/20 |
| Hits regions | v46 | 4.60 | 32.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 133.86 | 1040.0 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v46 | 49.37 | 384.0 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 27.15 | 171.8 | 0.00 | 0 | 0/20 |
| Q2 count | v46 | 3.62 | 24.0 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 27.90 | 177.5 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v46 | 3.09 | 19.5 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 49.74 | 325.1 | 0.00 | 0 | 0/20 |
| URL nonempty | v46 | 24.20 | 163.9 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 87.08 | 558.0 | 0.00 | 0 | 0/20 |
| Title nonempty | v46 | 51.66 | 334.5 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.08 | 19.4 | 0.00 | 0 | 0/20 |
| Model nonempty | v46 | 0.90 | 4.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 57.14 | 230.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v46 | 27.46 | 127.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 42.60 | 175.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v46 | 14.05 | 65.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 312.70 | 2391.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v46 | 114.62 | 796.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 502.61 | 3770.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v46 | 334.62 | 2433.1 | 0.00 | 0 | 4/20 |
| Q13 phrase ranking | DuckDB | 457.44 | 3503.1 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | v46 | 299.94 | 2204.8 | 0.00 | 0 | 1/20 |
| Q21 URL contains | DuckDB | 1495.42 | 11662.4 | 0.00 | 0 | 2/20 |
| Q21 URL contains | v46 | 470.30 | 3674.4 | 0.00 | 0 | 4/20 |

[v46-direct-a](v46-direct-a-stats.csv) · [v46-direct-b](v46-direct-b-stats.csv)
