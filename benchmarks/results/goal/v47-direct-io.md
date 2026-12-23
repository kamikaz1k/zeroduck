### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 52.90 | 329.3 | 0.00 | 0 | 0/20 |
| NYC taxi | v47 | 18.91 | 135.0 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 10.43 | 62.1 | 0.00 | 0 | 0/20 |
| Hits regions | v47 | 5.00 | 34.5 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 154.56 | 1194.8 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v47 | 57.38 | 449.1 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 31.27 | 190.0 | 0.00 | 0 | 0/20 |
| Q2 count | v47 | 4.27 | 28.2 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 46.83 | 263.2 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v47 | 4.68 | 28.5 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 87.01 | 545.2 | 0.00 | 0 | 0/20 |
| URL nonempty | v47 | 18.65 | 74.5 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 124.32 | 832.6 | 0.00 | 0 | 0/20 |
| Title nonempty | v47 | 49.18 | 297.5 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 7.03 | 32.6 | 0.00 | 0 | 0/20 |
| Model nonempty | v47 | 1.51 | 6.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 72.51 | 308.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 35.69 | 185.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 38.84 | 163.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 14.57 | 66.1 | 0.00 | 0 | 1/20 |
| Q5 distinct users | DuckDB | 368.82 | 2797.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 138.87 | 970.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 563.33 | 4304.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 398.56 | 2938.8 | 0.00 | 0 | 2/20 |
| Q13 phrase ranking | DuckDB | 810.78 | 6178.6 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | v47 | 527.23 | 3943.7 | 0.00 | 0 | 1/20 |
| Q21 URL contains | DuckDB | 2155.91 | 16945.4 | 0.00 | 0 | 2/20 |
| Q21 URL contains | v47 | 529.91 | 4146.3 | 0.00 | 0 | 6/20 |

[v47-direct-a](v47-direct-a-stats.csv) · [v47-direct-b](v47-direct-b-stats.csv)
