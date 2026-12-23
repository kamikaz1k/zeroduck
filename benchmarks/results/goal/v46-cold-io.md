### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 33.91 | 193.4 | 22.84 | 0 | 8/8 |
| Q2 count | v46 | 13.98 | 36.2 | 6.62 | 464 | 8/8 |
| Q8 grouped count | DuckDB | 38.69 | 220.5 | 22.84 | 0 | 8/8 |
| Q8 grouped count | v46 | 13.30 | 31.8 | 6.62 | 464 | 8/8 |
| Q37 URL ranking | DuckDB | 83.80 | 308.8 | 114.96 | 0 | 8/8 |
| Q37 URL ranking | v46 | 39.81 | 166.3 | 51.01 | 205 | 8/8 |
| Q38 Title ranking | DuckDB | 53.24 | 212.6 | 52.73 | 0 | 8/8 |
| Q38 Title ranking | v46 | 23.72 | 81.5 | 21.83 | 205 | 8/8 |
| Q5 distinct users | DuckDB | 408.91 | 3157.1 | 292.49 | 0 | 8/8 |
| Q5 distinct users | v46 | 162.84 | 935.2 | 276.30 | 203 | 8/8 |
| Q6 distinct phrases | DuckDB | 413.10 | 3170.4 | 424.67 | 0 | 8/8 |
| Q6 distinct phrases | v46 | 308.48 | 2034.0 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | DuckDB | 452.00 | 3410.3 | 424.67 | 0 | 8/8 |
| Q13 phrase ranking | v46 | 341.76 | 2186.2 | 376.53 | 202 | 8/8 |
| Q21 URL contains | DuckDB | 1798.11 | 14064.7 | 4,215.58 | 0 | 8/8 |
| Q21 URL contains | v46 | 785.65 | 4684.6 | 2,629.89 | 200 | 8/8 |

[v46-cold-a](v46-cold-a-stats.csv) · [v46-cold-b](v46-cold-b-stats.csv)
