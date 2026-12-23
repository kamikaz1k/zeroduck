### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 33.80 | 243.3 | 0.00 | 0 | 0/16 |
| NYC taxi | v47 | 12.67 | 95.2 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 9.31 | 55.7 | 0.00 | 0 | 0/16 |
| Hits regions | v47 | 4.73 | 32.8 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 126.39 | 990.4 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v47 | 49.34 | 388.5 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 31.82 | 202.9 | 0.00 | 0 | 0/16 |
| Q2 count | v47 | 4.92 | 29.6 | 0.00 | 0 | 1/16 |
| Q8 grouped count | DuckDB | 32.51 | 207.2 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v47 | 3.77 | 23.1 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 57.92 | 384.1 | 0.00 | 0 | 0/16 |
| URL nonempty | v47 | 11.42 | 49.8 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 92.65 | 600.2 | 0.00 | 0 | 0/16 |
| Title nonempty | v47 | 41.88 | 255.7 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 4.90 | 21.6 | 0.00 | 0 | 0/16 |
| Model nonempty | v47 | 1.08 | 4.7 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 58.64 | 240.3 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v47 | 29.15 | 139.3 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | DuckDB | 38.01 | 157.3 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v47 | 14.36 | 62.2 | 0.00 | 0 | 0/16 |
| Q5 distinct users | DuckDB | 515.75 | 3899.4 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v47 | 165.61 | 1108.4 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | DuckDB | 549.09 | 4188.7 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v47 | 397.73 | 2961.4 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | DuckDB | 732.81 | 5605.8 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | v47 | 682.47 | 5143.5 | 0.00 | 0 | 4/16 |
| Q21 URL contains | DuckDB | 3509.16 | 27105.4 | 0.00 | 0 | 2/16 |
| Q21 URL contains | v47 | 812.10 | 6030.2 | 0.00 | 0 | 4/16 |
| report-Q9-100 | DuckDB | 614.23 | 4641.2 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v47 | 548.08 | 4016.8 | 0.00 | 0 | 5/16 |
| report-Q11-100 | DuckDB | 155.75 | 1117.7 | 0.00 | 0 | 0/16 |
| report-Q11-100 | v47 | 64.81 | 436.1 | 0.00 | 0 | 0/16 |
| report-Q14-100 | DuckDB | 1257.83 | 9618.4 | 2.39 | 0 | 11/16 |
| report-Q14-100 | v47 | 706.04 | 5239.1 | 0.00 | 0 | 4/16 |
| report-Q15-100 | DuckDB | 737.92 | 5661.8 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v47 | 655.04 | 4820.4 | 0.00 | 0 | 4/16 |

[v47-repeat-expanded-a](v47-repeat-expanded-a-stats.csv) · [v47-repeat-expanded-b](v47-repeat-expanded-b-stats.csv)
