### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 33.37 | 235.7 | 0.00 | 0 | 0/20 |
| NYC taxi | v47 | 12.06 | 89.9 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 11.70 | 68.1 | 0.00 | 0 | 0/20 |
| Hits regions | v47 | 5.88 | 38.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 129.72 | 1005.4 | 0.00 | 0 | 1/20 |
| SF10 lineitem | v47 | 47.88 | 364.3 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 28.22 | 175.8 | 0.00 | 0 | 0/20 |
| Q2 count | v47 | 3.79 | 24.1 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 29.94 | 181.7 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v47 | 3.33 | 21.0 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 56.48 | 353.0 | 0.00 | 0 | 0/20 |
| URL nonempty | v47 | 11.26 | 44.2 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 83.49 | 526.0 | 0.00 | 0 | 0/20 |
| Title nonempty | v47 | 39.77 | 224.4 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.67 | 21.9 | 0.00 | 0 | 0/20 |
| Model nonempty | v47 | 1.11 | 4.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 54.35 | 219.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.36 | 121.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 40.34 | 173.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.99 | 65.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 320.48 | 2431.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 117.14 | 802.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 440.15 | 3320.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 278.69 | 2019.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 430.38 | 3221.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 266.82 | 1932.6 | 0.00 | 0 | 2/20 |
| Q21 URL contains | DuckDB | 1446.36 | 11282.4 | 0.00 | 0 | 2/20 |
| Q21 URL contains | v47 | 424.50 | 3323.1 | 0.00 | 0 | 4/20 |

[v47-third-direct-a](v47-third-direct-a-stats.csv) · [v47-third-direct-b](v47-third-direct-b-stats.csv)
