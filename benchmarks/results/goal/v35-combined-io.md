### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 39.31 | 282.2 | 0.00 | 0 | 0/20 |
| NYC taxi | v35 | 15.99 | 99.1 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 13.53 | 84.4 | 0.00 | 0 | 0/20 |
| Hits regions | v35 | 7.79 | 42.6 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 159.36 | 1249.7 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v35 | 75.99 | 476.2 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 31.42 | 188.3 | 0.00 | 0 | 0/20 |
| Q2 count | v35 | 3.97 | 25.7 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 32.51 | 207.0 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v35 | 3.44 | 21.8 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 63.01 | 412.3 | 0.00 | 0 | 0/20 |
| URL nonempty | v35 | 35.54 | 218.0 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 136.36 | 929.0 | 0.00 | 0 | 0/20 |
| Title nonempty | v35 | 89.59 | 437.5 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 16.08 | 56.8 | 0.00 | 0 | 0/20 |
| Model nonempty | v35 | 5.02 | 13.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 64.96 | 265.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v35 | 52.39 | 275.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 36.02 | 150.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v35 | 20.83 | 96.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 469.34 | 3626.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v35 | 295.50 | 2158.4 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 466.39 | 3598.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v35 | 541.97 | 3974.0 | 0.00 | 0 | 5/20 |
| Q13 phrase ranking | DuckDB | 435.10 | 3362.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v35 | 632.62 | 4382.6 | 0.00 | 0 | 4/20 |
| Q21 URL contains | DuckDB | 1370.34 | 10707.3 | 0.00 | 0 | 0/20 |
| Q21 URL contains | v35 | 471.28 | 3626.4 | 0.00 | 0 | 0/20 |

[v35-direct](v35-direct-stats.csv) · [v35-direct-reverse](v35-direct-reverse-stats.csv)
