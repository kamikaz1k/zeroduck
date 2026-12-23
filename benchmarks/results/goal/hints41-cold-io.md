### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 33.48 | 205.5 | 22.84 | 0 | 4/4 |
| Q2 count | scan-normal | 73.62 | 156.5 | 976.71 | 515.5 | 4/4 |
| Q2 count | scan-window | 14.51 | 37.7 | 6.62 | 464 | 4/4 |
| Q2 count | v41 | 13.90 | 35.5 | 6.62 | 464 | 4/4 |
| Q37 URL ranking | DuckDB | 91.09 | 378.8 | 114.96 | 0 | 4/4 |
| Q37 URL ranking | scan-normal | 40.37 | 161.1 | 137.58 | 216 | 4/4 |
| Q37 URL ranking | scan-window | 49.14 | 178.0 | 98.75 | 205 | 4/4 |
| Q37 URL ranking | v41 | 39.31 | 179.0 | 51.01 | 205 | 4/4 |
| Q38 Title ranking | DuckDB | 52.46 | 235.7 | 52.73 | 0 | 4/4 |
| Q38 Title ranking | scan-normal | 37.85 | 108.8 | 100.95 | 218 | 4/4 |
| Q38 Title ranking | scan-window | 41.05 | 116.3 | 36.51 | 205 | 4/4 |
| Q38 Title ranking | v41 | 23.29 | 72.1 | 21.83 | 205 | 4/4 |
| Q5 distinct users | DuckDB | 488.85 | 3674.2 | 292.49 | 0 | 4/4 |
| Q5 distinct users | scan-normal | 944.04 | 2482.9 | 2,878.74 | 526 | 4/4 |
| Q5 distinct users | scan-window | 478.45 | 2587.6 | 276.30 | 203 | 4/4 |
| Q5 distinct users | v41 | 222.55 | 1240.6 | 276.30 | 203 | 4/4 |
| Q6 distinct phrases | DuckDB | 673.73 | 5086.6 | 424.67 | 0 | 4/4 |
| Q6 distinct phrases | scan-normal | 1030.28 | 4992.0 | 3,301.92 | 526 | 4/4 |
| Q6 distinct phrases | scan-window | 868.26 | 5115.1 | 408.49 | 202 | 4/4 |
| Q6 distinct phrases | v41 | 377.97 | 2526.3 | 376.53 | 202 | 4/4 |
| Q21 URL contains | DuckDB | 3282.10 | 25463.1 | 4,215.60 | 0 | 4/4 |
| Q21 URL contains | scan-normal | 4023.45 | 22533.2 | 7,183.52 | 544.5 | 4/4 |
| Q21 URL contains | scan-window | 2515.79 | 13166.6 | 4,018.43 | 201 | 4/4 |
| Q21 URL contains | v41 | 1637.85 | 8054.2 | 2,629.89 | 200 | 4/4 |

[hints41-cold](hints41-cold-stats.csv)
