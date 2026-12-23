### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 56.63 | 240.4 | 0.00 | 0 | 0/4 |
| Q2 count | read-next | 23.17 | 42.7 | 0.00 | 476.5 | 0/4 |
| Q2 count | read-ready | 22.14 | 40.0 | 0.00 | 478 | 0/4 |
| Q2 count | v47 | 22.10 | 41.0 | 0.00 | 475.5 | 0/4 |
| Q8 grouped count | DuckDB | 45.78 | 211.7 | 0.00 | 0 | 0/4 |
| Q8 grouped count | read-next | 17.10 | 31.6 | 0.00 | 485.5 | 0/4 |
| Q8 grouped count | read-ready | 16.51 | 30.6 | 0.00 | 479.5 | 0/4 |
| Q8 grouped count | v47 | 16.08 | 30.4 | 0.00 | 481.5 | 0/4 |
| Q37 URL ranking | DuckDB | 85.26 | 254.8 | 0.00 | 0 | 0/4 |
| Q37 URL ranking | read-next | 40.17 | 144.4 | 0.00 | 306 | 0/4 |
| Q37 URL ranking | read-ready | 51.26 | 143.9 | 0.00 | 251 | 0/4 |
| Q37 URL ranking | v47 | 39.32 | 143.7 | 0.00 | 303 | 0/4 |
| Q38 Title ranking | DuckDB | 46.69 | 153.8 | 0.00 | 0 | 0/4 |
| Q38 Title ranking | read-next | 21.87 | 62.7 | 0.00 | 254.5 | 0/4 |
| Q38 Title ranking | read-ready | 26.97 | 64.7 | 0.00 | 245.5 | 0/4 |
| Q38 Title ranking | v47 | 22.16 | 65.9 | 0.00 | 258 | 0/4 |
| Q5 distinct users | DuckDB | 355.00 | 2581.7 | 0.00 | 0 | 0/4 |
| Q5 distinct users | read-next | 208.11 | 908.1 | 0.00 | 541 | 0/4 |
| Q5 distinct users | read-ready | 191.21 | 854.8 | 0.00 | 522.5 | 0/4 |
| Q5 distinct users | v47 | 182.73 | 831.6 | 0.00 | 590.5 | 0/4 |
| Q6 distinct phrases | DuckDB | 703.29 | 4677.4 | 0.00 | 0 | 0/4 |
| Q6 distinct phrases | read-next | 348.50 | 2052.3 | 0.00 | 523 | 0/4 |
| Q6 distinct phrases | read-ready | 374.10 | 2082.4 | 0.00 | 516 | 0/4 |
| Q6 distinct phrases | v47 | 382.19 | 2207.4 | 0.00 | 579 | 0/4 |
| Q13 phrase ranking | DuckDB | 469.08 | 3378.6 | 0.00 | 0 | 0/4 |
| Q13 phrase ranking | read-next | 334.38 | 2036.1 | 0.00 | 507.5 | 0/4 |
| Q13 phrase ranking | read-ready | 332.78 | 1977.8 | 0.00 | 494.5 | 0/4 |
| Q13 phrase ranking | v47 | 355.92 | 2163.7 | 0.00 | 554 | 0/4 |
| Q21 URL contains | DuckDB | 1703.87 | 11030.0 | 0.00 | 0 | 0/4 |
| Q21 URL contains | read-next | 1000.78 | 3720.0 | 0.00 | 5836 | 0/4 |
| Q21 URL contains | read-ready | 1077.50 | 3766.2 | 0.00 | 2315.5 | 0/4 |
| Q21 URL contains | v47 | 1032.39 | 3732.7 | 0.00 | 5836.5 | 0/4 |

[host48-a](host48-a-stats.csv)
