### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 47.70 | 210.3 | 0.00 | 0 | 0/5 |
| Q2 count | scan-will | 28.08 | 40.0 | 0.00 | 418 | 0/5 |
| Q2 count | scan-window | 17.69 | 37.0 | 0.00 | 478 | 0/5 |
| Q2 count | scan-normal | 19.81 | 36.0 | 0.00 | 530 | 0/5 |
| Q2 count | v41 | 17.05 | 35.6 | 0.00 | 477 | 0/5 |
| Q37 URL ranking | DuckDB | 84.21 | 250.8 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | scan-will | 44.70 | 140.4 | 0.00 | 298 | 0/5 |
| Q37 URL ranking | scan-window | 55.07 | 155.0 | 0.00 | 213 | 0/5 |
| Q37 URL ranking | scan-normal | 38.59 | 134.2 | 0.00 | 305 | 0/5 |
| Q37 URL ranking | v41 | 119.32 | 194.6 | 0.00 | 5804 | 0/5 |
| Q38 Title ranking | DuckDB | 52.72 | 168.4 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | scan-will | 23.51 | 64.2 | 0.00 | 254 | 0/5 |
| Q38 Title ranking | scan-window | 27.51 | 71.9 | 0.00 | 211 | 0/5 |
| Q38 Title ranking | scan-normal | 22.45 | 65.6 | 0.00 | 260 | 0/5 |
| Q38 Title ranking | v41 | 40.98 | 75.1 | 0.00 | 1466 | 0/5 |
| users8 | DuckDB | 34.84 | 163.3 | 0.00 | 0 | 0/5 |
| users8 | scan-will | 17.16 | 58.8 | 0.00 | 53 | 0/5 |
| users8 | scan-window | 16.15 | 65.2 | 0.00 | 28 | 0/5 |
| users8 | scan-normal | 15.14 | 56.0 | 0.00 | 55 | 0/5 |
| users8 | v41 | 57.45 | 88.9 | 0.00 | 3445 | 0/5 |
| phrases8 | DuckDB | 49.30 | 254.7 | 0.00 | 0 | 0/5 |
| phrases8 | scan-will | 40.66 | 195.7 | 0.00 | 63 | 0/5 |
| phrases8 | scan-window | 44.53 | 188.6 | 0.00 | 28 | 0/5 |
| phrases8 | scan-normal | 40.83 | 184.6 | 0.00 | 66 | 0/5 |
| phrases8 | v41 | 154.46 | 251.6 | 0.00 | 7990 | 0/5 |
| top8 | DuckDB | 68.26 | 338.2 | 0.00 | 0 | 0/5 |
| top8 | scan-will | 46.44 | 197.0 | 0.00 | 67 | 0/5 |
| top8 | scan-window | 47.22 | 199.8 | 0.00 | 28 | 0/5 |
| top8 | scan-normal | 42.46 | 193.6 | 0.00 | 68 | 0/5 |
| top8 | v41 | 150.98 | 258.3 | 0.00 | 7990 | 0/5 |
| google8 | DuckDB | 184.25 | 949.6 | 0.00 | 0 | 0/5 |
| google8 | scan-will | 88.50 | 346.1 | 0.00 | 383 | 0/5 |
| google8 | scan-window | 108.84 | 397.4 | 0.00 | 24 | 0/5 |
| google8 | scan-normal | 85.24 | 343.5 | 0.00 | 347 | 0/5 |
| google8 | v41 | 764.80 | 851.6 | 0.00 | 46247 | 0/5 |

[hints41-apple](hints41-apple-stats.csv)
