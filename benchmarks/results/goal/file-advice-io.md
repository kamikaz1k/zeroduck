### Guest resource use

Clean pages of the named input files were advised away in the guest before each invocation. The host may still cache those blocks.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q2 count | DuckDB | 32.90 | 205.4 | 22.84 | 0 | 6/6 |
| Q2 count | scan-file | 17.86 | 38.8 | 6.62 | 464 | 6/6 |
| Q2 count | snap-dict | 356.99 | 418.7 | 3,322.12 | 454 | 6/6 |
| Q8 grouped count | DuckDB | 34.83 | 211.5 | 22.84 | 0 | 6/6 |
| Q8 grouped count | scan-file | 13.54 | 29.9 | 6.62 | 464 | 6/6 |
| Q8 grouped count | snap-dict | 143.31 | 322.3 | 3,322.12 | 454 | 6/6 |
| Q37 URL ranking | DuckDB | 60.47 | 244.5 | 114.96 | 0 | 6/6 |
| Q37 URL ranking | scan-file | 41.13 | 194.2 | 51.01 | 205 | 6/6 |
| Q37 URL ranking | snap-dict | 120.96 | 400.0 | 1,387.13 | 211 | 6/6 |
| Q38 Title ranking | DuckDB | 37.58 | 151.4 | 52.73 | 0 | 6/6 |
| Q38 Title ranking | scan-file | 23.34 | 88.0 | 21.83 | 205 | 6/6 |
| Q38 Title ranking | snap-dict | 71.40 | 216.7 | 1,353.95 | 212 | 6/6 |
| Q5 distinct users | DuckDB | 399.13 | 3041.6 | 292.49 | 0 | 6/6 |
| Q5 distinct users | scan-file | 276.36 | 1773.3 | 276.30 | 203 | 6/6 |
| Q5 distinct users | snap-dict | 481.82 | 2014.8 | 3,573.53 | 463 | 6/6 |
| Q6 distinct phrases | DuckDB | 572.42 | 4415.4 | 424.67 | 0 | 6/6 |
| Q6 distinct phrases | scan-file | 450.85 | 3126.4 | 376.53 | 202 | 6/6 |
| Q6 distinct phrases | snap-dict | 950.51 | 5225.9 | 4,098.81 | 479 | 6/6 |
| Q13 phrase ranking | DuckDB | 532.38 | 4062.2 | 424.67 | 0 | 6/6 |
| Q13 phrase ranking | scan-file | 565.09 | 3782.1 | 376.54 | 203 | 6/6 |
| Q13 phrase ranking | snap-dict | 857.56 | 5354.3 | 4,091.76 | 479 | 6/6 |
| Q21 URL contains | DuckDB | 1621.68 | 12375.4 | 4,215.58 | 0 | 6/6 |
| Q21 URL contains | scan-file | 732.29 | 4218.3 | 2,629.90 | 201 | 6/6 |
| Q21 URL contains | snap-dict | 1484.55 | 5940.8 | 7,890.33 | 488 | 6/6 |

[file-advice](file-advice-stats.csv)
