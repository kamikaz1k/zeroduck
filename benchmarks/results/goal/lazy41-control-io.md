### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 74.78 | 327.1 | 0.00 | 0 | 0/4 |
| Q2 count | file-device | 33.88 | 51.0 | 0.00 | 526 | 0/4 |
| Q2 count | file-lazy | 28.99 | 51.9 | 0.00 | 477.5 | 0/4 |
| Q2 count | v41 | 31.51 | 45.0 | 0.00 | 482 | 0/4 |
| Q8 grouped count | DuckDB | 53.21 | 265.1 | 0.00 | 0 | 0/4 |
| Q8 grouped count | file-device | 39.16 | 41.2 | 0.00 | 529 | 0/4 |
| Q8 grouped count | file-lazy | 21.07 | 42.6 | 0.00 | 478 | 0/4 |
| Q8 grouped count | v41 | 18.43 | 37.1 | 0.00 | 481 | 0/4 |
| Q37 URL ranking | DuckDB | 134.05 | 414.3 | 0.00 | 0 | 0/4 |
| Q37 URL ranking | file-device | 68.86 | 214.7 | 0.00 | 307.5 | 0/4 |
| Q37 URL ranking | file-lazy | 54.48 | 181.9 | 0.00 | 304.5 | 0/4 |
| Q37 URL ranking | v41 | 136.37 | 233.1 | 0.00 | 5803 | 0/4 |
| Q38 Title ranking | DuckDB | 57.14 | 197.1 | 0.00 | 0 | 0/4 |
| Q38 Title ranking | file-device | 23.75 | 68.0 | 0.00 | 261 | 0/4 |
| Q38 Title ranking | file-lazy | 25.10 | 73.0 | 0.00 | 257.5 | 0/4 |
| Q38 Title ranking | v41 | 45.09 | 82.3 | 0.00 | 1468 | 0/4 |
| users8 | DuckDB | 55.39 | 274.7 | 0.00 | 0 | 0/4 |
| users8 | file-device | 15.61 | 55.5 | 0.00 | 58 | 0/4 |
| users8 | file-lazy | 16.16 | 53.4 | 0.00 | 56.5 | 0/4 |
| users8 | v41 | 63.27 | 99.1 | 0.00 | 3444 | 0/4 |
| phrases8 | DuckDB | 64.97 | 373.4 | 0.00 | 0 | 0/4 |
| phrases8 | file-device | 40.65 | 188.2 | 0.00 | 69.5 | 0/4 |
| phrases8 | file-lazy | 41.47 | 188.4 | 0.00 | 65.5 | 0/4 |
| phrases8 | v41 | 148.77 | 266.0 | 0.00 | 7989.5 | 0/4 |
| top8 | DuckDB | 69.91 | 392.1 | 0.00 | 0 | 0/4 |
| top8 | file-device | 45.83 | 197.0 | 0.00 | 69 | 0/4 |
| top8 | file-lazy | 44.88 | 195.8 | 0.00 | 67 | 0/4 |
| top8 | v41 | 156.89 | 274.8 | 0.00 | 7990 | 0/4 |
| google8 | DuckDB | 221.12 | 1182.2 | 0.00 | 0 | 0/4 |
| google8 | file-device | 82.85 | 316.3 | 0.00 | 360.5 | 0/4 |
| google8 | file-lazy | 91.86 | 331.0 | 0.00 | 373 | 0/4 |
| google8 | v41 | 737.67 | 920.2 | 0.00 | 46246 | 0/4 |

[lazy41-control](lazy41-control-stats.csv)
