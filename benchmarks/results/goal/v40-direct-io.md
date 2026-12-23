### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 31.49 | 229.2 | 0.00 | 0 | 0/20 |
| NYC taxi | v40 | 12.05 | 89.9 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 9.47 | 59.2 | 0.00 | 0 | 0/20 |
| Hits regions | v40 | 4.65 | 30.9 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 124.28 | 960.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v40 | 46.41 | 363.7 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 29.35 | 183.6 | 0.00 | 0 | 0/20 |
| Q2 count | v40 | 4.06 | 26.2 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 31.89 | 201.4 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v40 | 3.62 | 21.6 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 52.88 | 355.3 | 0.00 | 0 | 0/20 |
| URL nonempty | v40 | 10.58 | 40.9 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 81.63 | 531.1 | 0.00 | 0 | 0/20 |
| Title nonempty | v40 | 38.33 | 215.7 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.02 | 19.2 | 0.00 | 0 | 0/20 |
| Model nonempty | v40 | 0.98 | 4.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 58.59 | 239.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v40 | 28.41 | 130.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.85 | 150.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v40 | 13.37 | 60.1 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 323.80 | 2496.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v40 | 120.36 | 824.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 412.97 | 3178.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v40 | 329.38 | 2367.9 | 0.00 | 0 | 2/20 |
| Q13 phrase ranking | DuckDB | 511.16 | 3933.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v40 | 448.74 | 3107.2 | 0.00 | 0 | 4/20 |
| Q21 URL contains | DuckDB | 1601.81 | 12417.6 | 0.00 | 0 | 1/20 |
| Q21 URL contains | v40 | 577.68 | 4513.9 | 0.00 | 0 | 4/20 |

[v40-a](v40-a-stats.csv) · [v40-b](v40-b-stats.csv)
