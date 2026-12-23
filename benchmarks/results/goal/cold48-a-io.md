### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 31.48 | 187.2 | 22.84 | 0 | 4/4 |
| Q2 count | read-next | 15.33 | 37.4 | 6.62 | 464 | 4/4 |
| Q2 count | read-ready | 13.57 | 34.4 | 6.62 | 464 | 4/4 |
| Q2 count | v47 | 13.53 | 33.1 | 6.62 | 464 | 4/4 |
| Q8 grouped count | DuckDB | 34.39 | 195.2 | 22.84 | 0 | 4/4 |
| Q8 grouped count | read-next | 12.99 | 30.9 | 6.62 | 464 | 4/4 |
| Q8 grouped count | read-ready | 12.51 | 29.5 | 6.62 | 464 | 4/4 |
| Q8 grouped count | v47 | 12.84 | 30.1 | 6.62 | 464 | 4/4 |
| Q37 URL ranking | DuckDB | 73.00 | 255.2 | 114.96 | 0 | 4/4 |
| Q37 URL ranking | read-next | 37.02 | 145.5 | 51.01 | 205 | 4/4 |
| Q37 URL ranking | read-ready | 33.14 | 138.9 | 51.01 | 205 | 4/4 |
| Q37 URL ranking | v47 | 30.86 | 130.6 | 51.01 | 205 | 4/4 |
| Q38 Title ranking | DuckDB | 35.68 | 143.8 | 52.73 | 0 | 4/4 |
| Q38 Title ranking | read-next | 19.74 | 68.3 | 21.83 | 205 | 4/4 |
| Q38 Title ranking | read-ready | 18.91 | 64.2 | 21.83 | 205 | 4/4 |
| Q38 Title ranking | v47 | 16.92 | 60.1 | 21.83 | 205 | 4/4 |
| Q5 distinct users | DuckDB | 459.60 | 3487.5 | 292.49 | 0 | 4/4 |
| Q5 distinct users | read-next | 148.03 | 839.4 | 276.30 | 203 | 4/4 |
| Q5 distinct users | read-ready | 172.53 | 975.8 | 276.30 | 203 | 4/4 |
| Q5 distinct users | v47 | 171.05 | 998.8 | 276.30 | 203 | 4/4 |
| Q6 distinct phrases | DuckDB | 508.30 | 3873.9 | 424.67 | 0 | 4/4 |
| Q6 distinct phrases | read-next | 329.72 | 2094.9 | 376.53 | 202 | 4/4 |
| Q6 distinct phrases | read-ready | 257.77 | 1723.1 | 376.53 | 202 | 4/4 |
| Q6 distinct phrases | v47 | 256.92 | 1749.0 | 376.53 | 202 | 4/4 |
| Q13 phrase ranking | DuckDB | 463.13 | 3533.7 | 424.67 | 0 | 4/4 |
| Q13 phrase ranking | read-next | 388.39 | 2362.4 | 376.53 | 202 | 4/4 |
| Q13 phrase ranking | read-ready | 360.98 | 2343.9 | 376.53 | 202 | 4/4 |
| Q13 phrase ranking | v47 | 286.54 | 1939.1 | 376.53 | 202 | 4/4 |
| Q21 URL contains | DuckDB | 1633.74 | 12746.0 | 4,215.59 | 0 | 4/4 |
| Q21 URL contains | read-next | 708.49 | 4240.7 | 2,629.90 | 201 | 4/4 |
| Q21 URL contains | read-ready | 579.15 | 3246.6 | 2,629.90 | 200.5 | 4/4 |
| Q21 URL contains | v47 | 472.51 | 3110.3 | 2,629.90 | 201 | 4/4 |

[cold48-a](cold48-a-stats.csv)
