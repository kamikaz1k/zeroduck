### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 29.87 | 212.4 | 0.00 | 0 | 0/20 |
| NYC taxi | v44 | 11.24 | 82.5 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 9.03 | 53.8 | 0.00 | 0 | 0/20 |
| Hits regions | v44 | 4.30 | 29.2 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 135.37 | 1053.2 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v44 | 47.92 | 370.7 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 27.86 | 177.0 | 0.00 | 0 | 0/20 |
| Q2 count | v44 | 3.67 | 23.3 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 28.29 | 178.6 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v44 | 3.26 | 19.4 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 51.69 | 320.6 | 0.00 | 0 | 0/20 |
| URL nonempty | v44 | 10.57 | 41.1 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 87.06 | 574.5 | 0.00 | 0 | 0/20 |
| Title nonempty | v44 | 41.30 | 234.7 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.97 | 23.3 | 0.00 | 0 | 0/20 |
| Model nonempty | v44 | 1.23 | 5.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 55.18 | 220.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v44 | 26.35 | 121.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 37.44 | 162.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v44 | 14.64 | 67.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 337.37 | 2604.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v44 | 109.56 | 761.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 436.18 | 3350.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v44 | 344.79 | 2478.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 483.13 | 3687.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v44 | 360.61 | 2478.6 | 0.00 | 0 | 0/20 |
| Q21 URL contains | DuckDB | 1521.75 | 11954.0 | 0.00 | 0 | 1/20 |
| Q21 URL contains | v44 | 532.69 | 4174.9 | 0.00 | 0 | 3/20 |

[v44-direct-a](v44-direct-a-stats.csv) · [v44-direct-b](v44-direct-b-stats.csv)
