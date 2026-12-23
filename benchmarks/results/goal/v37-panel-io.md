### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 28.40 | 209.2 | 0.00 | 0 | 0/6 |
| NYC taxi | v37 | 14.71 | 85.3 | 0.00 | 0 | 0/6 |
| NYC taxi | v32 | 25.91 | 155.2 | 0.00 | 0 | 0/6 |
| Hits regions | DuckDB | 7.98 | 51.2 | 0.00 | 0 | 0/6 |
| Hits regions | v37 | 4.08 | 27.4 | 0.00 | 0 | 0/6 |
| Hits regions | v32 | 6.74 | 38.9 | 0.00 | 0 | 0/6 |
| SF10 lineitem | DuckDB | 109.25 | 853.6 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v37 | 58.63 | 360.0 | 0.00 | 0 | 0/6 |
| SF10 lineitem | v32 | 106.48 | 653.0 | 0.00 | 0 | 0/6 |
| Q2 count | DuckDB | 34.92 | 206.5 | 0.00 | 0 | 0/6 |
| Q2 count | v37 | 5.18 | 31.8 | 0.00 | 0 | 0/6 |
| Q2 count | v32 | 38.42 | 274.6 | 0.00 | 0 | 0/6 |
| Q8 grouped count | DuckDB | 27.98 | 179.9 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v37 | 3.36 | 20.9 | 0.00 | 0 | 0/6 |
| Q8 grouped count | v32 | 17.33 | 130.2 | 0.00 | 0 | 0/6 |
| URL nonempty | DuckDB | 50.68 | 310.5 | 0.00 | 0 | 0/6 |
| URL nonempty | v37 | 26.65 | 164.7 | 0.00 | 0 | 0/6 |
| URL nonempty | v32 | 45.96 | 289.9 | 0.00 | 0 | 0/6 |
| Title nonempty | DuckDB | 76.28 | 484.8 | 0.00 | 0 | 0/6 |
| Title nonempty | v37 | 62.41 | 290.7 | 0.00 | 0 | 0/6 |
| Title nonempty | v32 | 86.69 | 431.2 | 0.00 | 0 | 0/6 |
| Model nonempty | DuckDB | 5.08 | 21.9 | 0.00 | 0 | 0/6 |
| Model nonempty | v37 | 1.22 | 4.2 | 0.00 | 0 | 0/6 |
| Model nonempty | v32 | 3.69 | 18.5 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | DuckDB | 58.11 | 232.7 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v37 | 36.69 | 182.6 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | v32 | 89.94 | 202.7 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 32.93 | 134.6 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v37 | 16.17 | 72.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | v32 | 45.75 | 107.1 | 0.00 | 0 | 0/6 |
| Q5 distinct users | DuckDB | 298.31 | 2308.6 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v37 | 112.82 | 750.1 | 0.00 | 0 | 0/6 |
| Q5 distinct users | v32 | 360.16 | 2758.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 448.25 | 3419.9 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v37 | 375.05 | 2684.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | v32 | 520.86 | 3918.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 481.15 | 3687.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v37 | 363.24 | 2314.2 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | v32 | 605.69 | 4266.3 | 0.00 | 0 | 0/6 |
| Q21 URL contains | DuckDB | 1358.87 | 10619.8 | 0.00 | 0 | 2/6 |
| Q21 URL contains | v37 | 466.52 | 3582.9 | 0.00 | 0 | 2/6 |
| Q21 URL contains | v32 | 1281.95 | 9860.9 | 0.00 | 0 | 1/6 |

[v37-panel](v37-panel-stats.csv)
