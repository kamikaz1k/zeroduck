### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 62.09 | 250.3 | 0.00 | 0 | 0/8 |
| Q2 count | read-next | 25.44 | 41.5 | 0.00 | 477 | 0/8 |
| Q2 count | read-ready | 26.43 | 41.5 | 0.00 | 475.5 | 0/8 |
| Q2 count | v47 | 25.08 | 43.3 | 0.00 | 475.5 | 0/8 |
| Q8 grouped count | DuckDB | 45.80 | 211.7 | 0.00 | 0 | 0/8 |
| Q8 grouped count | read-next | 17.04 | 31.3 | 0.00 | 481 | 0/8 |
| Q8 grouped count | read-ready | 16.58 | 31.4 | 0.00 | 478 | 0/8 |
| Q8 grouped count | v47 | 16.08 | 30.4 | 0.00 | 481 | 0/8 |
| Q37 URL ranking | DuckDB | 87.69 | 258.3 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | read-next | 40.17 | 144.4 | 0.00 | 305 | 0/8 |
| Q37 URL ranking | read-ready | 52.02 | 145.6 | 0.00 | 250.5 | 0/8 |
| Q37 URL ranking | v47 | 39.32 | 143.7 | 0.00 | 299.5 | 0/8 |
| Q38 Title ranking | DuckDB | 48.80 | 156.7 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | read-next | 22.04 | 62.7 | 0.00 | 254 | 0/8 |
| Q38 Title ranking | read-ready | 26.97 | 66.5 | 0.00 | 245.5 | 0/8 |
| Q38 Title ranking | v47 | 22.06 | 63.2 | 0.00 | 258 | 0/8 |
| Q5 distinct users | DuckDB | 366.04 | 2617.4 | 0.00 | 0 | 0/8 |
| Q5 distinct users | read-next | 226.84 | 957.2 | 0.00 | 552.5 | 0/8 |
| Q5 distinct users | read-ready | 191.21 | 854.8 | 0.00 | 528 | 0/8 |
| Q5 distinct users | v47 | 197.35 | 867.5 | 0.00 | 596.5 | 0/8 |
| Q6 distinct phrases | DuckDB | 509.27 | 3692.1 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | read-next | 312.56 | 1931.3 | 0.00 | 511.5 | 0/8 |
| Q6 distinct phrases | read-ready | 348.87 | 1950.7 | 0.00 | 507.5 | 0/8 |
| Q6 distinct phrases | v47 | 351.41 | 2019.2 | 0.00 | 562.5 | 0/8 |
| Q13 phrase ranking | DuckDB | 469.08 | 3378.6 | 0.00 | 0 | 1/8 |
| Q13 phrase ranking | read-next | 347.83 | 2122.1 | 0.00 | 510 | 0/8 |
| Q13 phrase ranking | read-ready | 346.26 | 2027.0 | 0.00 | 498 | 0/8 |
| Q13 phrase ranking | v47 | 360.81 | 2138.7 | 0.00 | 556 | 1/8 |
| Q21 URL contains | DuckDB | 1896.63 | 11503.1 | 0.00 | 0 | 0/8 |
| Q21 URL contains | read-next | 1006.07 | 3688.6 | 0.00 | 5851 | 0/8 |
| Q21 URL contains | read-ready | 951.57 | 3652.1 | 0.00 | 2304.5 | 0/8 |
| Q21 URL contains | v47 | 1024.84 | 3716.6 | 0.00 | 5834 | 0/8 |

[host48-a](host48-a-stats.csv) · [host48-b](host48-b-stats.csv)
