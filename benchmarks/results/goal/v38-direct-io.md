### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 32.95 | 243.5 | 0.00 | 0 | 0/20 |
| NYC taxi | v38 | 12.44 | 93.4 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 8.17 | 50.7 | 0.00 | 0 | 0/20 |
| Hits regions | v38 | 3.96 | 27.0 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 118.86 | 925.7 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v38 | 45.09 | 351.5 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 28.66 | 181.2 | 0.00 | 0 | 0/20 |
| Q2 count | v38 | 3.91 | 23.9 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 28.59 | 184.1 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v38 | 3.26 | 20.3 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 49.96 | 325.7 | 0.00 | 0 | 0/20 |
| URL nonempty | v38 | 28.81 | 188.4 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 85.00 | 542.3 | 0.00 | 0 | 0/20 |
| Title nonempty | v38 | 53.31 | 339.9 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.36 | 21.8 | 0.00 | 0 | 0/20 |
| Model nonempty | v38 | 1.19 | 4.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 54.35 | 213.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v38 | 35.06 | 171.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 36.23 | 149.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v38 | 18.38 | 89.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 299.35 | 2322.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v38 | 106.86 | 724.9 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | DuckDB | 392.35 | 2968.1 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | v38 | 296.70 | 2121.1 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | DuckDB | 445.29 | 3426.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v38 | 321.21 | 2135.8 | 0.00 | 0 | 2/20 |
| Q21 URL contains | DuckDB | 1312.54 | 10231.0 | 0.00 | 0 | 1/20 |
| Q21 URL contains | v38 | 426.34 | 3344.1 | 0.00 | 0 | 6/20 |

[v38-a](v38-a-stats.csv) · [v38-b](v38-b-stats.csv)
