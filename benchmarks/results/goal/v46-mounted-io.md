### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 34.28 | 246.7 | 0.00 | 0 | 0/8 |
| NYC taxi | v46 | 13.49 | 99.5 | 0.00 | 0 | 0/8 |
| Hits regions | DuckDB | 8.91 | 53.6 | 0.00 | 0 | 0/8 |
| Hits regions | v46 | 4.09 | 28.5 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 124.36 | 962.1 | 0.00 | 0 | 0/8 |
| SF10 lineitem | v46 | 49.39 | 380.2 | 0.00 | 0 | 0/8 |
| Q2 count | DuckDB | 48.78 | 213.8 | 0.00 | 0 | 0/8 |
| Q2 count | v46 | 18.77 | 39.3 | 0.00 | 479 | 0/8 |
| Q8 grouped count | DuckDB | 53.07 | 211.8 | 0.00 | 0 | 0/8 |
| Q8 grouped count | v46 | 16.54 | 30.5 | 0.00 | 480 | 0/8 |
| URL nonempty | DuckDB | 58.91 | 363.0 | 0.00 | 0 | 0/8 |
| URL nonempty | v46 | 25.77 | 173.9 | 0.00 | 0 | 0/8 |
| Title nonempty | DuckDB | 82.55 | 518.0 | 0.00 | 0 | 0/8 |
| Title nonempty | v46 | 47.35 | 298.7 | 0.00 | 0 | 0/8 |
| Model nonempty | DuckDB | 4.18 | 19.2 | 0.00 | 0 | 0/8 |
| Model nonempty | v46 | 0.97 | 4.2 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 78.95 | 246.9 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v46 | 39.20 | 142.6 | 0.00 | 304 | 0/8 |
| Q38 Title ranking | DuckDB | 50.03 | 176.5 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v46 | 23.56 | 69.6 | 0.00 | 254.5 | 0/8 |
| Q5 distinct users | DuckDB | 354.06 | 2552.9 | 0.00 | 0 | 0/8 |
| Q5 distinct users | v46 | 252.55 | 966.5 | 0.00 | 623 | 0/8 |
| Q6 distinct phrases | DuckDB | 517.02 | 3499.4 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | v46 | 465.01 | 2497.6 | 0.00 | 601.5 | 0/8 |
| Q13 phrase ranking | DuckDB | 527.12 | 3718.1 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | v46 | 456.57 | 2593.3 | 0.00 | 600 | 0/8 |
| Q21 URL contains | DuckDB | 1987.79 | 12063.1 | 0.00 | 0 | 0/8 |
| Q21 URL contains | v46 | 1339.33 | 4044.3 | 0.00 | 6141 | 0/8 |

[v46-mounted-a](v46-mounted-a-stats.csv) · [v46-mounted-b](v46-mounted-b-stats.csv)
