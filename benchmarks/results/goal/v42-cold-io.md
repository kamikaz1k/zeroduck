### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 32.41 | 199.4 | 22.84 | 0 | 8/8 |
| Q2 count | v42 | 13.58 | 35.5 | 6.62 | 464 | 8/8 |
| Q8 grouped count | DuckDB | 32.75 | 196.9 | 22.84 | 0 | 8/8 |
| Q8 grouped count | v42 | 13.56 | 30.8 | 6.62 | 464 | 8/8 |
| Q37 URL ranking | DuckDB | 61.57 | 237.1 | 114.96 | 0 | 8/8 |
| Q37 URL ranking | v42 | 34.36 | 138.0 | 51.01 | 205 | 8/8 |
| Q38 Title ranking | DuckDB | 39.43 | 153.9 | 52.73 | 0 | 8/8 |
| Q38 Title ranking | v42 | 19.64 | 68.7 | 21.83 | 205 | 8/8 |
| Q5 distinct users | DuckDB | 346.25 | 2630.8 | 292.49 | 0 | 8/8 |
| Q5 distinct users | v42 | 158.72 | 874.0 | 276.30 | 203 | 8/8 |
| Q6 distinct phrases | DuckDB | 443.69 | 3409.8 | 424.67 | 0 | 8/8 |
| Q6 distinct phrases | v42 | 365.21 | 2305.9 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | DuckDB | 459.13 | 3487.9 | 424.67 | 0 | 8/8 |
| Q13 phrase ranking | v42 | 365.84 | 2241.4 | 376.53 | 202 | 8/8 |
| Q21 URL contains | DuckDB | 1728.38 | 13487.0 | 4,215.58 | 0 | 8/8 |
| Q21 URL contains | v42 | 585.09 | 4037.3 | 2,629.90 | 200.5 | 8/8 |

[v42-cold-a](v42-cold-a-stats.csv) · [v42-cold-b](v42-cold-b-stats.csv)
