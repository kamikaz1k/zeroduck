### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 35.56 | 249.5 | 0.00 | 0 | 0/20 |
| NYC taxi | v45 | 12.96 | 90.2 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 11.14 | 64.4 | 0.00 | 0 | 0/20 |
| Hits regions | v45 | 5.34 | 35.9 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 127.80 | 962.7 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v45 | 50.53 | 395.2 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 29.58 | 174.8 | 0.00 | 0 | 0/20 |
| Q2 count | v45 | 3.94 | 23.7 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 47.46 | 294.9 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v45 | 5.11 | 29.6 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 58.91 | 364.1 | 0.00 | 0 | 0/20 |
| URL nonempty | v45 | 11.81 | 46.3 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 105.67 | 678.9 | 0.00 | 0 | 0/20 |
| Title nonempty | v45 | 52.73 | 340.0 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.79 | 22.5 | 0.00 | 0 | 0/20 |
| Model nonempty | v45 | 1.10 | 4.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 72.19 | 299.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v45 | 39.14 | 193.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 41.70 | 184.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v45 | 17.06 | 78.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 567.15 | 4289.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v45 | 171.38 | 1189.2 | 0.00 | 0 | 2/20 |
| Q6 distinct phrases | DuckDB | 507.20 | 3849.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v45 | 429.17 | 3144.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 757.38 | 5645.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v45 | 536.04 | 3658.5 | 0.00 | 0 | 3/20 |
| Q21 URL contains | DuckDB | 2005.04 | 15721.3 | 0.00 | 0 | 3/20 |
| Q21 URL contains | v45 | 839.95 | 6386.5 | 0.00 | 0 | 6/20 |

[v45-busy-direct-a](v45-busy-direct-a-stats.csv) · [v45-busy-direct-b](v45-busy-direct-b-stats.csv)
