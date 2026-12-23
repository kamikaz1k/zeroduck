### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 64.20 | 259.8 | 0.00 | 0 | 0/4 |
| Q2 count | read-ready | 28.80 | 45.0 | 0.00 | 475.5 | 0/4 |
| Q2 count | read-next | 25.44 | 41.5 | 0.00 | 485.5 | 0/4 |
| Q2 count | v47 | 27.29 | 44.2 | 0.00 | 480 | 0/4 |
| Q8 grouped count | DuckDB | 63.29 | 268.6 | 0.00 | 0 | 0/4 |
| Q8 grouped count | read-ready | 17.30 | 33.6 | 0.00 | 477.5 | 0/4 |
| Q8 grouped count | read-next | 16.85 | 30.2 | 0.00 | 480 | 0/4 |
| Q8 grouped count | v47 | 16.42 | 30.9 | 0.00 | 478.5 | 0/4 |
| Q37 URL ranking | DuckDB | 88.90 | 271.1 | 0.00 | 0 | 0/4 |
| Q37 URL ranking | read-ready | 55.34 | 152.3 | 0.00 | 250.5 | 0/4 |
| Q37 URL ranking | read-next | 45.74 | 153.4 | 0.00 | 305 | 0/4 |
| Q37 URL ranking | v47 | 39.34 | 142.0 | 0.00 | 294.5 | 0/4 |
| Q38 Title ranking | DuckDB | 53.79 | 167.4 | 0.00 | 0 | 0/4 |
| Q38 Title ranking | read-ready | 26.97 | 72.3 | 0.00 | 244.5 | 0/4 |
| Q38 Title ranking | read-next | 22.78 | 64.2 | 0.00 | 253 | 0/4 |
| Q38 Title ranking | v47 | 21.97 | 62.8 | 0.00 | 257.5 | 0/4 |
| Q5 distinct users | DuckDB | 438.16 | 3053.5 | 0.00 | 0 | 0/4 |
| Q5 distinct users | read-ready | 204.45 | 909.9 | 0.00 | 536.5 | 0/4 |
| Q5 distinct users | read-next | 249.96 | 972.3 | 0.00 | 560 | 0/4 |
| Q5 distinct users | v47 | 203.13 | 892.1 | 0.00 | 608 | 0/4 |
| Q6 distinct phrases | DuckDB | 509.27 | 3692.1 | 0.00 | 0 | 0/4 |
| Q6 distinct phrases | read-ready | 322.32 | 1902.7 | 0.00 | 494 | 0/4 |
| Q6 distinct phrases | read-next | 292.63 | 1825.9 | 0.00 | 500.5 | 0/4 |
| Q6 distinct phrases | v47 | 330.18 | 1972.4 | 0.00 | 562 | 0/4 |
| Q13 phrase ranking | DuckDB | 504.99 | 3569.7 | 0.00 | 0 | 1/4 |
| Q13 phrase ranking | read-ready | 379.68 | 2119.2 | 0.00 | 499.5 | 0/4 |
| Q13 phrase ranking | read-next | 452.75 | 2502.3 | 0.00 | 537 | 0/4 |
| Q13 phrase ranking | v47 | 361.88 | 2133.6 | 0.00 | 557.5 | 1/4 |
| Q21 URL contains | DuckDB | 1950.20 | 11785.5 | 0.00 | 0 | 0/4 |
| Q21 URL contains | read-ready | 935.00 | 3517.9 | 0.00 | 2304.5 | 0/4 |
| Q21 URL contains | read-next | 1027.18 | 3687.7 | 0.00 | 5871.5 | 0/4 |
| Q21 URL contains | v47 | 1016.09 | 3713.0 | 0.00 | 5789 | 0/4 |

[host48-b](host48-b-stats.csv)
