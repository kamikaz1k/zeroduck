### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 59.01 | 388.1 | 0.00 | 0 | 0/20 |
| NYC taxi | v47 | 22.69 | 147.4 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 13.66 | 71.5 | 0.00 | 0 | 0/20 |
| Hits regions | v47 | 7.28 | 40.8 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 159.66 | 1228.0 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v47 | 66.53 | 521.0 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 73.61 | 346.3 | 0.00 | 0 | 0/20 |
| Q2 count | v47 | 9.47 | 60.0 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 46.06 | 269.8 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v47 | 4.69 | 27.0 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 76.24 | 483.3 | 0.00 | 0 | 0/20 |
| URL nonempty | v47 | 13.63 | 55.6 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 127.67 | 841.8 | 0.00 | 0 | 0/20 |
| Title nonempty | v47 | 62.72 | 402.3 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 4.90 | 22.3 | 0.00 | 0 | 0/20 |
| Model nonempty | v47 | 1.32 | 5.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 73.11 | 288.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 35.61 | 170.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 39.28 | 172.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 15.04 | 67.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 591.17 | 4539.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 368.35 | 2681.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 962.13 | 7310.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 1203.11 | 9290.5 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | DuckDB | 755.97 | 5381.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 604.50 | 4470.0 | 0.00 | 0 | 2/20 |
| Q21 URL contains | DuckDB | 2342.52 | 17624.8 | 0.00 | 0 | 2/20 |
| Q21 URL contains | v47 | 750.74 | 5802.4 | 0.00 | 0 | 8/20 |

[v47-repeat-direct-a](v47-repeat-direct-a-stats.csv) · [v47-repeat-direct-b](v47-repeat-direct-b-stats.csv)
