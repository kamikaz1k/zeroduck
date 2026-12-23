### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 45.59 | 199.8 | 0.00 | 0 | 0/4 |
| Q2 count | file-device | 30.83 | 40.5 | 0.00 | 526 | 0/4 |
| Q2 count | file-lazy | 19.19 | 41.4 | 0.00 | 476.5 | 0/4 |
| Q2 count | v41 | 25.08 | 41.9 | 0.00 | 480.5 | 0/4 |
| Q8 grouped count | DuckDB | 44.53 | 204.2 | 0.00 | 0 | 0/4 |
| Q8 grouped count | file-device | 22.49 | 33.7 | 0.00 | 529 | 0/4 |
| Q8 grouped count | file-lazy | 16.76 | 32.1 | 0.00 | 477.5 | 0/4 |
| Q8 grouped count | v41 | 16.50 | 30.7 | 0.00 | 483.5 | 0/4 |
| Q37 URL ranking | DuckDB | 95.15 | 268.7 | 0.00 | 0 | 0/4 |
| Q37 URL ranking | file-device | 41.78 | 143.9 | 0.00 | 301 | 0/4 |
| Q37 URL ranking | file-lazy | 40.01 | 141.4 | 0.00 | 302.5 | 0/4 |
| Q37 URL ranking | v41 | 129.27 | 209.0 | 0.00 | 5803.5 | 0/4 |
| Q38 Title ranking | DuckDB | 47.90 | 159.5 | 0.00 | 0 | 0/4 |
| Q38 Title ranking | file-device | 25.30 | 67.4 | 0.00 | 262 | 0/4 |
| Q38 Title ranking | file-lazy | 23.03 | 64.1 | 0.00 | 256 | 0/4 |
| Q38 Title ranking | v41 | 42.11 | 78.2 | 0.00 | 1467 | 0/4 |
| users8 | DuckDB | 29.72 | 150.7 | 0.00 | 0 | 0/4 |
| users8 | file-device | 14.82 | 55.9 | 0.00 | 53 | 0/4 |
| users8 | file-lazy | 15.74 | 57.6 | 0.00 | 54.5 | 0/4 |
| users8 | v41 | 56.77 | 86.8 | 0.00 | 3444 | 0/4 |
| phrases8 | DuckDB | 48.87 | 241.1 | 0.00 | 0 | 0/4 |
| phrases8 | file-device | 37.26 | 179.0 | 0.00 | 64 | 0/4 |
| phrases8 | file-lazy | 36.93 | 176.7 | 0.00 | 57 | 0/4 |
| phrases8 | v41 | 136.75 | 241.8 | 0.00 | 7989 | 0/4 |
| top8 | DuckDB | 47.43 | 249.5 | 0.00 | 0 | 0/4 |
| top8 | file-device | 42.92 | 186.6 | 0.00 | 63 | 0/4 |
| top8 | file-lazy | 42.03 | 186.3 | 0.00 | 59.5 | 0/4 |
| top8 | v41 | 145.24 | 250.8 | 0.00 | 7990 | 0/4 |
| google8 | DuckDB | 174.82 | 864.9 | 0.00 | 0 | 0/4 |
| google8 | file-device | 118.82 | 383.1 | 0.00 | 376.5 | 0/4 |
| google8 | file-lazy | 83.32 | 324.8 | 0.00 | 341 | 0/4 |
| google8 | v41 | 712.30 | 825.0 | 0.00 | 46245.5 | 0/4 |

[lazy41-apple](lazy41-apple-stats.csv)
