### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 37.48 | 262.9 | 0.00 | 0 | 0/20 |
| NYC taxi | v45 | 13.90 | 95.5 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 12.30 | 73.0 | 0.00 | 0 | 0/20 |
| Hits regions | v45 | 7.95 | 47.6 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 139.15 | 1072.2 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v45 | 52.07 | 406.2 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 38.91 | 220.7 | 0.00 | 0 | 0/20 |
| Q2 count | v45 | 5.32 | 30.1 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 37.26 | 216.9 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v45 | 4.58 | 27.4 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 65.82 | 402.4 | 0.00 | 0 | 0/20 |
| URL nonempty | v45 | 12.21 | 50.4 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 109.55 | 687.2 | 0.00 | 0 | 0/20 |
| Title nonempty | v45 | 45.33 | 261.4 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 6.47 | 33.1 | 0.00 | 0 | 0/20 |
| Model nonempty | v45 | 1.46 | 6.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 60.70 | 244.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v45 | 31.50 | 149.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 36.83 | 151.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v45 | 13.93 | 63.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 356.25 | 2733.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v45 | 132.42 | 908.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 510.54 | 3869.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v45 | 431.02 | 3153.6 | 0.00 | 0 | 3/20 |
| Q13 phrase ranking | DuckDB | 450.70 | 3455.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v45 | 432.49 | 3003.2 | 0.00 | 0 | 3/20 |
| Q21 URL contains | DuckDB | 1361.51 | 10696.2 | 0.00 | 0 | 0/20 |
| Q21 URL contains | v45 | 484.87 | 3781.4 | 0.00 | 0 | 0/20 |

[v45-direct-a](v45-direct-a-stats.csv) · [v45-direct-b](v45-direct-b-stats.csv)
