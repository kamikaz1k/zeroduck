### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 48.39 | 335.0 | 0.00 | 0 | 0/16 |
| NYC taxi | v47 | 20.75 | 150.1 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 11.32 | 65.9 | 0.00 | 0 | 0/16 |
| Hits regions | v47 | 6.40 | 41.9 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 135.54 | 1058.3 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v47 | 51.50 | 396.6 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 27.25 | 168.7 | 0.00 | 0 | 0/16 |
| Q2 count | v47 | 3.64 | 23.8 | 0.00 | 0 | 0/16 |
| Q8 grouped count | DuckDB | 30.74 | 179.9 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v47 | 3.42 | 21.7 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 55.26 | 351.0 | 0.00 | 0 | 0/16 |
| URL nonempty | v47 | 10.65 | 41.3 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 90.42 | 602.0 | 0.00 | 0 | 0/16 |
| Title nonempty | v47 | 44.19 | 270.9 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 4.09 | 19.2 | 0.00 | 0 | 0/16 |
| Model nonempty | v47 | 0.96 | 4.1 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 66.79 | 283.5 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v47 | 28.74 | 138.8 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | DuckDB | 33.88 | 147.8 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v47 | 13.20 | 60.1 | 0.00 | 0 | 0/16 |
| Q5 distinct users | DuckDB | 344.35 | 2641.9 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v47 | 131.93 | 911.3 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | DuckDB | 475.13 | 3624.6 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v47 | 321.31 | 2160.0 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | DuckDB | 518.86 | 3883.5 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | v47 | 326.93 | 2352.4 | 0.00 | 0 | 6/16 |
| Q21 URL contains | DuckDB | 1521.31 | 11828.3 | 0.00 | 0 | 3/16 |
| Q21 URL contains | v47 | 482.61 | 3756.5 | 0.00 | 0 | 3/16 |
| report-Q9-100 | DuckDB | 566.12 | 4321.9 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v47 | 276.03 | 1861.1 | 0.00 | 0 | 2/16 |
| report-Q11-100 | DuckDB | 124.44 | 928.2 | 0.00 | 0 | 0/16 |
| report-Q11-100 | v47 | 53.88 | 363.0 | 0.00 | 0 | 0/16 |
| report-Q14-100 | DuckDB | 1099.25 | 8456.6 | 0.70 | 0 | 9/16 |
| report-Q14-100 | v47 | 424.55 | 3095.0 | 0.00 | 0 | 3/16 |
| report-Q15-100 | DuckDB | 617.60 | 4747.9 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v47 | 391.13 | 2838.3 | 0.00 | 0 | 0/16 |

[v47-third-expanded-a](v47-third-expanded-a-stats.csv) · [v47-third-expanded-b](v47-third-expanded-b-stats.csv)
