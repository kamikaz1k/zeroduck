### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 36.07 | 258.8 | 0.00 | 0 | 0/16 |
| NYC taxi | v45 | 13.35 | 90.8 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 15.20 | 85.2 | 0.00 | 0 | 0/16 |
| Hits regions | v45 | 6.73 | 44.3 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 130.84 | 1016.0 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v45 | 46.79 | 365.5 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 35.24 | 227.4 | 0.00 | 0 | 0/16 |
| Q2 count | v45 | 4.68 | 28.2 | 0.00 | 0 | 0/16 |
| Q8 grouped count | DuckDB | 32.25 | 198.4 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v45 | 3.67 | 22.8 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 56.98 | 374.3 | 0.00 | 0 | 0/16 |
| URL nonempty | v45 | 11.29 | 47.1 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 101.79 | 640.5 | 0.00 | 0 | 0/16 |
| Title nonempty | v45 | 46.07 | 271.2 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 4.30 | 20.1 | 0.00 | 0 | 0/16 |
| Model nonempty | v45 | 0.97 | 4.5 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 55.95 | 226.7 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v45 | 26.12 | 124.0 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | DuckDB | 37.15 | 155.4 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v45 | 14.09 | 66.3 | 0.00 | 0 | 0/16 |
| Q5 distinct users | DuckDB | 375.30 | 2872.0 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v45 | 132.39 | 914.4 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | DuckDB | 731.10 | 5447.5 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v45 | 843.06 | 5852.6 | 0.00 | 0 | 4/16 |
| Q13 phrase ranking | DuckDB | 456.04 | 3500.1 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | v45 | 375.24 | 2476.7 | 0.00 | 0 | 3/16 |
| Q21 URL contains | DuckDB | 1341.55 | 10435.4 | 0.00 | 0 | 2/16 |
| Q21 URL contains | v45 | 464.97 | 3640.1 | 0.00 | 0 | 0/16 |
| report-Q9-100 | DuckDB | 562.67 | 4271.1 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v45 | 375.83 | 2682.4 | 0.00 | 0 | 0/16 |
| report-Q11-100 | DuckDB | 141.11 | 1037.7 | 0.00 | 0 | 1/16 |
| report-Q11-100 | v45 | 78.86 | 580.9 | 0.00 | 0 | 0/16 |
| report-Q14-100 | DuckDB | 1038.95 | 8008.6 | 2.01 | 0 | 11/16 |
| report-Q14-100 | v45 | 562.23 | 3834.5 | 0.00 | 0 | 2/16 |
| report-Q15-100 | DuckDB | 803.81 | 6220.1 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v45 | 680.14 | 4611.7 | 0.00 | 0 | 0/16 |

[v45-expanded-a](v45-expanded-a-stats.csv) · [v45-expanded-b](v45-expanded-b-stats.csv)
