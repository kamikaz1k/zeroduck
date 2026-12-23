### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 49.68 | 334.2 | 0.00 | 0 | 0/16 |
| NYC taxi | v44 | 18.16 | 131.5 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 9.05 | 53.9 | 0.00 | 0 | 0/16 |
| Hits regions | v44 | 4.32 | 30.3 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 120.70 | 939.7 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v44 | 48.82 | 370.0 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 27.19 | 171.7 | 0.00 | 0 | 0/16 |
| Q2 count | v44 | 3.67 | 23.6 | 0.00 | 0 | 0/16 |
| Q8 grouped count | DuckDB | 28.38 | 178.2 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v44 | 3.36 | 20.5 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 51.66 | 328.0 | 0.00 | 0 | 0/16 |
| URL nonempty | v44 | 11.55 | 42.2 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 83.14 | 548.1 | 0.00 | 0 | 0/16 |
| Title nonempty | v44 | 37.75 | 210.2 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 4.31 | 19.7 | 0.00 | 0 | 0/16 |
| Model nonempty | v44 | 0.96 | 4.2 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 56.31 | 232.9 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v44 | 27.47 | 127.8 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | DuckDB | 35.23 | 140.6 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v44 | 12.98 | 59.3 | 0.00 | 0 | 0/16 |
| Q5 distinct users | DuckDB | 319.66 | 2473.6 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v44 | 118.39 | 820.5 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | DuckDB | 443.05 | 3423.3 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v44 | 311.88 | 2246.7 | 0.00 | 0 | 1/16 |
| Q13 phrase ranking | DuckDB | 465.85 | 3590.2 | 0.00 | 0 | 1/16 |
| Q13 phrase ranking | v44 | 370.81 | 2559.2 | 0.00 | 0 | 5/16 |
| Q21 URL contains | DuckDB | 1309.95 | 10256.9 | 0.00 | 0 | 0/16 |
| Q21 URL contains | v44 | 466.01 | 3665.9 | 0.00 | 0 | 0/16 |
| report-Q9-100 | DuckDB | 417.90 | 3227.7 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v44 | 299.57 | 2115.9 | 0.00 | 0 | 0/16 |
| report-Q11-100 | DuckDB | 137.77 | 1010.5 | 0.00 | 0 | 0/16 |
| report-Q11-100 | v44 | 87.36 | 657.0 | 0.00 | 0 | 0/16 |
| report-Q14-100 | DuckDB | 926.41 | 7124.3 | 2.19 | 0 | 10/16 |
| report-Q14-100 | v44 | 712.10 | 5099.2 | 0.00 | 0 | 2/16 |
| report-Q15-100 | DuckDB | 565.94 | 4349.7 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v44 | 589.58 | 4178.4 | 0.00 | 0 | 0/16 |

[v44-expanded-a](v44-expanded-a-stats.csv) · [v44-expanded-b](v44-expanded-b-stats.csv)
