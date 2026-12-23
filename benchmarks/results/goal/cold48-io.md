### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 32.32 | 196.5 | 22.84 | 0 | 8/8 |
| Q2 count | read-next | 14.28 | 37.2 | 6.62 | 464 | 8/8 |
| Q2 count | read-ready | 14.10 | 36.3 | 6.62 | 464 | 8/8 |
| Q2 count | v47 | 14.03 | 35.0 | 6.62 | 464 | 8/8 |
| Q8 grouped count | DuckDB | 33.60 | 198.7 | 22.84 | 0 | 8/8 |
| Q8 grouped count | read-next | 12.99 | 30.9 | 6.62 | 464 | 8/8 |
| Q8 grouped count | read-ready | 12.70 | 29.9 | 6.62 | 464 | 8/8 |
| Q8 grouped count | v47 | 12.72 | 30.1 | 6.62 | 464 | 8/8 |
| Q37 URL ranking | DuckDB | 69.59 | 246.4 | 114.96 | 0 | 8/8 |
| Q37 URL ranking | read-next | 31.31 | 132.6 | 51.01 | 205 | 8/8 |
| Q37 URL ranking | read-ready | 31.32 | 137.5 | 51.01 | 205 | 8/8 |
| Q37 URL ranking | v47 | 30.47 | 126.6 | 51.01 | 205 | 8/8 |
| Q38 Title ranking | DuckDB | 35.68 | 146.8 | 52.73 | 0 | 8/8 |
| Q38 Title ranking | read-next | 18.05 | 62.8 | 21.83 | 205 | 8/8 |
| Q38 Title ranking | read-ready | 19.11 | 64.2 | 21.83 | 205 | 8/8 |
| Q38 Title ranking | v47 | 17.44 | 60.7 | 21.83 | 205 | 8/8 |
| Q5 distinct users | DuckDB | 376.41 | 2852.6 | 292.49 | 0 | 8/8 |
| Q5 distinct users | read-next | 135.72 | 776.2 | 276.30 | 203 | 8/8 |
| Q5 distinct users | read-ready | 164.51 | 953.8 | 276.30 | 203 | 8/8 |
| Q5 distinct users | v47 | 148.05 | 888.8 | 276.30 | 203 | 8/8 |
| Q6 distinct phrases | DuckDB | 508.30 | 3873.9 | 424.67 | 0 | 8/8 |
| Q6 distinct phrases | read-next | 329.72 | 2094.9 | 376.53 | 202 | 8/8 |
| Q6 distinct phrases | read-ready | 259.79 | 1746.2 | 376.53 | 202 | 8/8 |
| Q6 distinct phrases | v47 | 271.00 | 1806.5 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | DuckDB | 491.22 | 3752.2 | 424.67 | 0 | 8/8 |
| Q13 phrase ranking | read-next | 390.80 | 2458.0 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | read-ready | 343.21 | 2273.5 | 376.53 | 202 | 8/8 |
| Q13 phrase ranking | v47 | 298.91 | 2020.0 | 376.53 | 202 | 8/8 |
| Q21 URL contains | DuckDB | 1965.44 | 15326.8 | 4,215.59 | 0 | 8/8 |
| Q21 URL contains | read-next | 629.21 | 3938.7 | 2,629.90 | 201 | 8/8 |
| Q21 URL contains | read-ready | 638.40 | 3425.1 | 2,629.90 | 201 | 8/8 |
| Q21 URL contains | v47 | 472.51 | 3115.0 | 2,629.90 | 201 | 8/8 |

[cold48-a](cold48-a-stats.csv) · [cold48-b](cold48-b-stats.csv)
