### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 34.31 | 197.2 | 22.84 | 0 | 4/4 |
| Q2 count | read-ready | 14.72 | 37.5 | 6.62 | 464 | 4/4 |
| Q2 count | read-next | 14.28 | 36.6 | 6.62 | 464 | 4/4 |
| Q2 count | v47 | 14.86 | 36.3 | 6.62 | 464 | 4/4 |
| Q8 grouped count | DuckDB | 33.15 | 200.4 | 22.84 | 0 | 4/4 |
| Q8 grouped count | read-ready | 14.07 | 30.3 | 6.62 | 464 | 4/4 |
| Q8 grouped count | read-next | 13.83 | 31.5 | 6.62 | 464 | 4/4 |
| Q8 grouped count | v47 | 12.71 | 30.1 | 6.62 | 464 | 4/4 |
| Q37 URL ranking | DuckDB | 63.91 | 237.3 | 114.96 | 0 | 4/4 |
| Q37 URL ranking | read-ready | 30.41 | 133.4 | 51.01 | 205 | 4/4 |
| Q37 URL ranking | read-next | 29.57 | 126.7 | 51.01 | 205 | 4/4 |
| Q37 URL ranking | v47 | 30.47 | 126.6 | 51.01 | 205 | 4/4 |
| Q38 Title ranking | DuckDB | 36.52 | 157.1 | 52.73 | 0 | 4/4 |
| Q38 Title ranking | read-ready | 23.67 | 65.4 | 21.83 | 205 | 4/4 |
| Q38 Title ranking | read-next | 17.86 | 62.2 | 21.83 | 205 | 4/4 |
| Q38 Title ranking | v47 | 19.67 | 68.8 | 21.83 | 205 | 4/4 |
| Q5 distinct users | DuckDB | 376.41 | 2852.6 | 292.49 | 0 | 4/4 |
| Q5 distinct users | read-ready | 145.11 | 864.5 | 276.30 | 203 | 4/4 |
| Q5 distinct users | read-next | 123.07 | 744.2 | 276.30 | 203 | 4/4 |
| Q5 distinct users | v47 | 129.23 | 771.1 | 276.30 | 203 | 4/4 |
| Q6 distinct phrases | DuckDB | 521.50 | 4009.1 | 424.67 | 0 | 4/4 |
| Q6 distinct phrases | read-ready | 301.90 | 1964.5 | 376.53 | 202 | 4/4 |
| Q6 distinct phrases | read-next | 317.12 | 2075.1 | 376.53 | 202 | 4/4 |
| Q6 distinct phrases | v47 | 287.87 | 1912.5 | 376.53 | 202 | 4/4 |
| Q13 phrase ranking | DuckDB | 613.49 | 4728.1 | 424.67 | 0 | 4/4 |
| Q13 phrase ranking | read-ready | 329.28 | 2203.3 | 376.53 | 202 | 4/4 |
| Q13 phrase ranking | read-next | 393.43 | 2596.1 | 376.53 | 202 | 4/4 |
| Q13 phrase ranking | v47 | 319.69 | 2147.6 | 376.53 | 202 | 4/4 |
| Q21 URL contains | DuckDB | 2074.68 | 16122.0 | 4,215.60 | 0 | 4/4 |
| Q21 URL contains | read-ready | 638.40 | 3546.4 | 2,629.90 | 201 | 4/4 |
| Q21 URL contains | read-next | 629.21 | 3836.9 | 2,629.90 | 201 | 4/4 |
| Q21 URL contains | v47 | 475.31 | 3203.9 | 2,629.90 | 201 | 4/4 |

[cold48-b](cold48-b-stats.csv)
