### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 31.73 | 234.0 | 0.00 | 0 | 0/20 |
| NYC taxi | v37 | 13.75 | 84.7 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 10.49 | 62.3 | 0.00 | 0 | 0/20 |
| Hits regions | v37 | 5.76 | 31.7 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 121.61 | 951.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v37 | 67.95 | 419.7 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 27.02 | 175.5 | 0.00 | 0 | 0/20 |
| Q2 count | v37 | 3.71 | 22.5 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 31.81 | 207.1 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v37 | 3.49 | 20.7 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 45.51 | 296.5 | 0.00 | 0 | 0/20 |
| URL nonempty | v37 | 27.14 | 163.4 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 79.52 | 508.9 | 0.00 | 0 | 0/20 |
| Title nonempty | v37 | 64.38 | 311.5 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 5.33 | 22.0 | 0.00 | 0 | 0/20 |
| Model nonempty | v37 | 1.33 | 4.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 54.89 | 215.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v37 | 34.81 | 168.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 32.88 | 131.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v37 | 16.56 | 73.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 306.03 | 2369.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v37 | 108.41 | 733.2 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | DuckDB | 398.73 | 3053.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v37 | 304.86 | 2172.2 | 0.00 | 0 | 2/20 |
| Q13 phrase ranking | DuckDB | 392.16 | 2998.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v37 | 344.60 | 2285.2 | 0.00 | 0 | 4/20 |
| Q21 URL contains | DuckDB | 1220.37 | 9545.3 | 0.00 | 0 | 2/20 |
| Q21 URL contains | v37 | 443.67 | 3382.3 | 0.00 | 0 | 3/20 |

[v37-a](v37-a-stats.csv) · [v37-b](v37-b-stats.csv)
