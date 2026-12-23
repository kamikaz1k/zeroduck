### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 49.09 | 257.1 | 22.84 | 0 | 8/8 |
| Q2 count | v40 | 23.01 | 44.6 | 6.62 | 464 | 8/8 |
| Q8 grouped count | DuckDB | 32.17 | 202.3 | 22.84 | 0 | 8/8 |
| Q8 grouped count | v40 | 13.62 | 31.3 | 6.62 | 464 | 8/8 |
| Q37 URL ranking | DuckDB | 64.27 | 249.6 | 114.96 | 0 | 8/8 |
| Q37 URL ranking | v40 | 32.24 | 137.7 | 51.01 | 205 | 8/8 |
| Q38 Title ranking | DuckDB | 41.88 | 172.1 | 52.73 | 0 | 8/8 |
| Q38 Title ranking | v40 | 19.14 | 67.2 | 21.83 | 205 | 8/8 |
| Q5 distinct users | DuckDB | 399.77 | 3070.0 | 292.49 | 0 | 8/8 |
| Q5 distinct users | v40 | 173.31 | 996.0 | 276.30 | 203 | 8/8 |
| Q6 distinct phrases | DuckDB | 440.50 | 3385.8 | 424.67 | 0 | 8/8 |
| Q6 distinct phrases | v40 | 386.89 | 2488.7 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | DuckDB | 459.25 | 3500.6 | 424.67 | 0 | 8/8 |
| Q13 phrase ranking | v40 | 378.37 | 2331.1 | 376.53 | 202 | 8/8 |
| Q21 URL contains | DuckDB | 2281.13 | 17428.2 | 4,215.88 | 0 | 8/8 |
| Q21 URL contains | v40 | 794.94 | 4778.5 | 2,629.90 | 200.5 | 8/8 |

[v40-cold-a](v40-cold-a-stats.csv) · [v40-cold-b](v40-cold-b-stats.csv)
