### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 50.17 | 321.3 | 0.00 | 0 | 0/16 |
| NYC taxi | v45 | 19.30 | 132.6 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 15.95 | 95.3 | 0.00 | 0 | 0/16 |
| Hits regions | v45 | 7.47 | 41.9 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 221.43 | 1612.3 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v45 | 79.57 | 620.1 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 45.74 | 259.1 | 0.00 | 0 | 0/16 |
| Q2 count | v45 | 5.96 | 36.8 | 0.00 | 0 | 0/16 |
| Q8 grouped count | DuckDB | 57.16 | 318.8 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v45 | 5.96 | 31.4 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 87.14 | 554.2 | 0.00 | 0 | 0/16 |
| URL nonempty | v45 | 15.21 | 64.2 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 93.30 | 617.1 | 0.00 | 0 | 0/16 |
| Title nonempty | v45 | 41.66 | 243.0 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 9.95 | 33.4 | 0.00 | 0 | 0/16 |
| Model nonempty | v45 | 2.79 | 8.0 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 87.96 | 369.6 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v45 | 39.95 | 211.3 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | DuckDB | 47.24 | 204.0 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v45 | 26.07 | 109.6 | 0.00 | 0 | 0/16 |
| Q5 distinct users | DuckDB | 434.54 | 3321.2 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v45 | 191.95 | 1312.8 | 0.00 | 0 | 1/16 |
| Q6 distinct phrases | DuckDB | 1482.14 | 11410.5 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v45 | 1534.44 | 11068.8 | 0.00 | 0 | 1/16 |
| Q13 phrase ranking | DuckDB | 773.57 | 5790.1 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | v45 | 568.57 | 4059.7 | 0.00 | 0 | 0/16 |
| Q21 URL contains | DuckDB | 1989.29 | 15591.5 | 0.00 | 0 | 1/16 |
| Q21 URL contains | v45 | 574.18 | 4426.0 | 0.00 | 0 | 1/16 |
| report-Q9-100 | DuckDB | 1384.18 | 10811.4 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v45 | 871.84 | 6268.6 | 0.00 | 0 | 3/16 |
| report-Q11-100 | DuckDB | 319.36 | 2364.9 | 0.00 | 0 | 2/16 |
| report-Q11-100 | v45 | 156.68 | 1140.6 | 0.00 | 0 | 2/16 |
| report-Q14-100 | DuckDB | 2262.51 | 17257.3 | 9.23 | 0 | 15/16 |
| report-Q14-100 | v45 | 1143.45 | 8272.4 | 0.00 | 0 | 1/16 |
| report-Q15-100 | DuckDB | 1331.80 | 10020.1 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v45 | 1022.13 | 7012.7 | 0.00 | 0 | 0/16 |

[v45-busy-expanded-a](v45-busy-expanded-a-stats.csv) · [v45-busy-expanded-b](v45-busy-expanded-b-stats.csv)
