### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 35.10 | 258.9 | 0.00 | 0 | 0/16 |
| NYC taxi | v46 | 12.74 | 94.5 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 10.05 | 62.4 | 0.00 | 0 | 0/16 |
| Hits regions | v46 | 5.01 | 34.0 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 119.66 | 935.3 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v46 | 44.53 | 346.8 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 32.12 | 200.2 | 0.00 | 0 | 0/16 |
| Q2 count | v46 | 4.33 | 25.4 | 0.00 | 0 | 0/16 |
| Q8 grouped count | DuckDB | 28.75 | 184.2 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v46 | 3.18 | 20.3 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 50.77 | 319.1 | 0.00 | 0 | 0/16 |
| URL nonempty | v46 | 23.50 | 159.4 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 87.01 | 559.6 | 0.00 | 0 | 0/16 |
| Title nonempty | v46 | 50.25 | 307.5 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 5.25 | 22.3 | 0.00 | 0 | 0/16 |
| Model nonempty | v46 | 1.29 | 5.1 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 60.90 | 244.9 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v46 | 27.13 | 126.3 | 0.00 | 0 | 1/16 |
| Q38 Title ranking | DuckDB | 33.85 | 136.5 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v46 | 12.62 | 58.0 | 0.00 | 0 | 2/16 |
| Q5 distinct users | DuckDB | 319.99 | 2438.2 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v46 | 119.15 | 811.2 | 0.00 | 0 | 4/16 |
| Q6 distinct phrases | DuckDB | 473.60 | 3641.9 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v46 | 309.17 | 2286.3 | 0.00 | 0 | 0/16 |
| Q13 phrase ranking | DuckDB | 445.69 | 3428.2 | 0.00 | 0 | 1/16 |
| Q13 phrase ranking | v46 | 320.82 | 2231.1 | 0.00 | 0 | 6/16 |
| Q21 URL contains | DuckDB | 1381.48 | 10813.9 | 0.00 | 0 | 2/16 |
| Q21 URL contains | v46 | 441.79 | 3406.1 | 0.00 | 0 | 3/16 |
| report-Q9-100 | DuckDB | 482.00 | 3708.0 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v46 | 280.65 | 1880.2 | 0.00 | 0 | 4/16 |
| report-Q11-100 | DuckDB | 121.19 | 896.6 | 0.00 | 0 | 0/16 |
| report-Q11-100 | v46 | 56.28 | 407.4 | 0.00 | 0 | 1/16 |
| report-Q14-100 | DuckDB | 950.29 | 7350.9 | 11.82 | 0 | 12/16 |
| report-Q14-100 | v46 | 483.81 | 3446.1 | 0.00 | 0 | 3/16 |
| report-Q15-100 | DuckDB | 702.09 | 5420.6 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v46 | 490.45 | 3617.6 | 0.00 | 0 | 0/16 |

[v46-expanded-a](v46-expanded-a-stats.csv) · [v46-expanded-b](v46-expanded-b-stats.csv)
