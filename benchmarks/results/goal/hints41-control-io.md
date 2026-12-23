### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 52.43 | 261.2 | 0.00 | 0 | 0/5 |
| Q2 count | scan-will | 26.37 | 41.1 | 0.00 | 418 | 0/5 |
| Q2 count | scan-window | 20.47 | 44.1 | 0.00 | 479 | 0/5 |
| Q2 count | scan-normal | 20.61 | 40.2 | 0.00 | 529 | 0/5 |
| Q2 count | v41 | 18.19 | 39.1 | 0.00 | 481 | 0/5 |
| Q37 URL ranking | DuckDB | 107.37 | 330.5 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | scan-will | 48.15 | 154.3 | 0.00 | 306 | 0/5 |
| Q37 URL ranking | scan-window | 69.74 | 179.0 | 0.00 | 213 | 0/5 |
| Q37 URL ranking | scan-normal | 44.70 | 150.8 | 0.00 | 309 | 0/5 |
| Q37 URL ranking | v41 | 125.81 | 215.2 | 0.00 | 5802 | 0/5 |
| Q38 Title ranking | DuckDB | 61.88 | 203.4 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | scan-will | 25.36 | 69.7 | 0.00 | 253 | 0/5 |
| Q38 Title ranking | scan-window | 32.92 | 79.4 | 0.00 | 213 | 0/5 |
| Q38 Title ranking | scan-normal | 23.77 | 68.2 | 0.00 | 259 | 0/5 |
| Q38 Title ranking | v41 | 49.44 | 81.2 | 0.00 | 1466 | 0/5 |
| users8 | DuckDB | 49.80 | 267.1 | 0.00 | 0 | 0/5 |
| users8 | scan-will | 20.92 | 67.6 | 0.00 | 49 | 0/5 |
| users8 | scan-window | 18.60 | 60.6 | 0.00 | 26 | 0/5 |
| users8 | scan-normal | 18.17 | 56.9 | 0.00 | 62 | 0/5 |
| users8 | v41 | 68.19 | 98.8 | 0.00 | 3443 | 0/5 |
| phrases8 | DuckDB | 69.56 | 393.6 | 0.00 | 0 | 0/5 |
| phrases8 | scan-will | 57.47 | 216.6 | 0.00 | 64 | 0/5 |
| phrases8 | scan-window | 65.96 | 231.6 | 0.00 | 28 | 0/5 |
| phrases8 | scan-normal | 52.47 | 229.0 | 0.00 | 67 | 0/5 |
| phrases8 | v41 | 168.01 | 287.9 | 0.00 | 7989 | 0/5 |
| top8 | DuckDB | 72.78 | 414.1 | 0.00 | 0 | 0/5 |
| top8 | scan-will | 48.90 | 211.8 | 0.00 | 62 | 0/5 |
| top8 | scan-window | 52.66 | 213.6 | 0.00 | 28 | 0/5 |
| top8 | scan-normal | 48.98 | 213.6 | 0.00 | 67 | 0/5 |
| top8 | v41 | 163.87 | 284.3 | 0.00 | 7989 | 0/5 |
| google8 | DuckDB | 237.40 | 1302.0 | 0.00 | 0 | 0/5 |
| google8 | scan-will | 87.45 | 318.4 | 0.00 | 395 | 0/5 |
| google8 | scan-window | 115.03 | 411.3 | 0.00 | 24 | 0/5 |
| google8 | scan-normal | 90.08 | 347.9 | 0.00 | 371 | 0/5 |
| google8 | v41 | 763.60 | 924.1 | 0.00 | 46247 | 0/5 |

[hints41-control](hints41-control-stats.csv)
