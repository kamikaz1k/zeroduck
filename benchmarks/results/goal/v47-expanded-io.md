### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 36.50 | 258.2 | 0.00 | 0 | 0/16 |
| NYC taxi | v47 | 13.48 | 97.9 | 0.00 | 0 | 0/16 |
| Hits regions | DuckDB | 10.10 | 57.2 | 0.00 | 0 | 0/16 |
| Hits regions | v47 | 4.82 | 30.0 | 0.00 | 0 | 0/16 |
| SF10 lineitem | DuckDB | 136.12 | 1059.2 | 0.00 | 0 | 0/16 |
| SF10 lineitem | v47 | 58.77 | 459.0 | 0.00 | 0 | 0/16 |
| Q2 count | DuckDB | 28.10 | 174.7 | 0.00 | 0 | 0/16 |
| Q2 count | v47 | 3.76 | 23.9 | 0.00 | 0 | 0/16 |
| Q8 grouped count | DuckDB | 30.84 | 198.2 | 0.00 | 0 | 0/16 |
| Q8 grouped count | v47 | 3.33 | 20.4 | 0.00 | 0 | 0/16 |
| URL nonempty | DuckDB | 63.05 | 418.2 | 0.00 | 0 | 0/16 |
| URL nonempty | v47 | 13.11 | 54.5 | 0.00 | 0 | 0/16 |
| Title nonempty | DuckDB | 99.55 | 654.7 | 0.00 | 0 | 0/16 |
| Title nonempty | v47 | 46.23 | 270.3 | 0.00 | 0 | 0/16 |
| Model nonempty | DuckDB | 4.11 | 19.1 | 0.00 | 0 | 0/16 |
| Model nonempty | v47 | 0.94 | 4.1 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | DuckDB | 56.92 | 230.1 | 0.00 | 0 | 0/16 |
| Q37 URL ranking | v47 | 29.93 | 137.6 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | DuckDB | 38.56 | 167.6 | 0.00 | 0 | 0/16 |
| Q38 Title ranking | v47 | 14.20 | 63.4 | 0.00 | 0 | 0/16 |
| Q5 distinct users | DuckDB | 309.12 | 2391.3 | 0.00 | 0 | 0/16 |
| Q5 distinct users | v47 | 114.22 | 800.8 | 0.00 | 0 | 2/16 |
| Q6 distinct phrases | DuckDB | 504.86 | 3890.6 | 0.00 | 0 | 0/16 |
| Q6 distinct phrases | v47 | 294.26 | 2169.5 | 0.00 | 0 | 1/16 |
| Q13 phrase ranking | DuckDB | 435.99 | 3291.4 | 0.00 | 0 | 1/16 |
| Q13 phrase ranking | v47 | 336.15 | 2489.0 | 0.00 | 0 | 4/16 |
| Q21 URL contains | DuckDB | 1573.56 | 12271.9 | 0.00 | 0 | 2/16 |
| Q21 URL contains | v47 | 445.88 | 3495.6 | 0.00 | 0 | 3/16 |
| report-Q9-100 | DuckDB | 512.40 | 3963.7 | 0.00 | 0 | 0/16 |
| report-Q9-100 | v47 | 270.32 | 1844.8 | 0.00 | 0 | 2/16 |
| report-Q11-100 | DuckDB | 141.19 | 1028.3 | 0.00 | 0 | 0/16 |
| report-Q11-100 | v47 | 58.06 | 419.3 | 0.00 | 0 | 0/16 |
| report-Q14-100 | DuckDB | 1135.57 | 8793.9 | 18.68 | 0 | 13/16 |
| report-Q14-100 | v47 | 515.66 | 3770.6 | 0.00 | 0 | 4/16 |
| report-Q15-100 | DuckDB | 699.61 | 5366.5 | 0.00 | 0 | 0/16 |
| report-Q15-100 | v47 | 445.97 | 3270.2 | 0.00 | 0 | 1/16 |

[v47-expanded-a](v47-expanded-a-stats.csv) · [v47-expanded-b](v47-expanded-b-stats.csv)
