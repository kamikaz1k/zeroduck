### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 30.47 | 221.5 | 0.00 | 0 | 0/20 |
| NYC taxi | v42 | 11.14 | 83.5 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 10.15 | 58.2 | 0.00 | 0 | 0/20 |
| Hits regions | v42 | 5.00 | 34.3 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 109.08 | 844.5 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v42 | 42.79 | 325.3 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 27.26 | 173.8 | 0.00 | 0 | 0/20 |
| Q2 count | v42 | 3.84 | 24.7 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 27.94 | 179.1 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v42 | 3.17 | 19.6 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 50.45 | 341.0 | 0.00 | 0 | 0/20 |
| URL nonempty | v42 | 10.86 | 43.3 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 80.73 | 518.6 | 0.00 | 0 | 0/20 |
| Title nonempty | v42 | 37.25 | 210.5 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.08 | 18.9 | 0.00 | 0 | 0/20 |
| Model nonempty | v42 | 0.93 | 4.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 52.63 | 208.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v42 | 25.29 | 114.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 34.95 | 144.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v42 | 12.89 | 59.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 310.70 | 2393.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v42 | 112.85 | 781.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 369.59 | 2845.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v42 | 282.47 | 2022.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 413.20 | 3147.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v42 | 319.81 | 2106.6 | 0.00 | 0 | 0/20 |
| Q21 URL contains | DuckDB | 1376.79 | 10752.2 | 0.00 | 0 | 3/20 |
| Q21 URL contains | v42 | 438.85 | 3420.5 | 0.00 | 0 | 3/20 |

[v42-direct-a](v42-direct-a-stats.csv) · [v42-direct-b](v42-direct-b-stats.csv)
