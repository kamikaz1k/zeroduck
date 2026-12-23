### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 41.31 | 213.8 | 22.84 | 0 | 8/8 |
| Q2 count | v47 | 13.83 | 36.8 | 6.62 | 464 | 8/8 |
| Q8 grouped count | DuckDB | 37.17 | 213.8 | 22.84 | 0 | 8/8 |
| Q8 grouped count | v47 | 13.54 | 31.6 | 6.62 | 464 | 8/8 |
| Q37 URL ranking | DuckDB | 87.38 | 326.0 | 114.96 | 0 | 8/8 |
| Q37 URL ranking | v47 | 53.08 | 225.5 | 51.01 | 205 | 8/8 |
| Q38 Title ranking | DuckDB | 63.49 | 280.8 | 52.73 | 0 | 8/8 |
| Q38 Title ranking | v47 | 35.63 | 120.2 | 21.83 | 205 | 8/8 |
| Q5 distinct users | DuckDB | 721.03 | 5431.6 | 292.49 | 0 | 8/8 |
| Q5 distinct users | v47 | 284.47 | 1483.9 | 276.30 | 203 | 8/8 |
| Q6 distinct phrases | DuckDB | 1387.57 | 10375.0 | 424.67 | 0 | 8/8 |
| Q6 distinct phrases | v47 | 2333.10 | 14337.3 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | DuckDB | 698.33 | 5332.7 | 424.67 | 0 | 8/8 |
| Q13 phrase ranking | v47 | 794.66 | 4821.3 | 376.53 | 202 | 8/8 |
| Q21 URL contains | DuckDB | 9346.03 | 71888.6 | 4,207.67 | 0 | 8/8 |
| Q21 URL contains | v47 | 3250.10 | 18727.2 | 2,629.89 | 200 | 8/8 |

[v47-cold-a](v47-cold-a-stats.csv) · [v47-cold-b](v47-cold-b-stats.csv)
