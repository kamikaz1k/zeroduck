### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 88.20 | 646.7 | 0.00 | 0 | 0/8 |
| NYC taxi | v47 | 40.46 | 313.5 | 0.00 | 0 | 0/8 |
| Hits regions | DuckDB | 19.46 | 116.0 | 0.00 | 0 | 0/8 |
| Hits regions | v47 | 16.47 | 86.9 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 204.19 | 1595.1 | 0.00 | 0 | 0/8 |
| SF10 lineitem | v47 | 68.70 | 529.5 | 0.00 | 0 | 0/8 |
| Q2 count | DuckDB | 107.45 | 338.7 | 0.00 | 0 | 0/8 |
| Q2 count | v47 | 36.85 | 53.5 | 0.00 | 478.5 | 0/8 |
| Q8 grouped count | DuckDB | 132.92 | 494.4 | 0.00 | 0 | 0/8 |
| Q8 grouped count | v47 | 39.94 | 60.1 | 0.00 | 483 | 0/8 |
| URL nonempty | DuckDB | 154.15 | 968.2 | 0.00 | 0 | 0/8 |
| URL nonempty | v47 | 23.94 | 114.9 | 0.00 | 0 | 0/8 |
| Title nonempty | DuckDB | 184.21 | 1125.6 | 0.00 | 0 | 0/8 |
| Title nonempty | v47 | 112.91 | 712.9 | 0.00 | 0 | 0/8 |
| Model nonempty | DuckDB | 7.64 | 30.5 | 0.00 | 0 | 0/8 |
| Model nonempty | v47 | 1.95 | 7.4 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 132.54 | 360.0 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v47 | 63.17 | 191.6 | 0.00 | 300 | 0/8 |
| Q38 Title ranking | DuckDB | 98.23 | 253.0 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v47 | 55.94 | 109.3 | 0.00 | 254 | 0/8 |
| Q5 distinct users | DuckDB | 1108.15 | 7245.4 | 0.00 | 0 | 0/8 |
| Q5 distinct users | v47 | 460.58 | 1830.7 | 0.00 | 665 | 0/8 |
| Q6 distinct phrases | DuckDB | 1071.61 | 6486.5 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | v47 | 925.99 | 4399.8 | 0.00 | 646.5 | 0/8 |
| Q13 phrase ranking | DuckDB | 1302.93 | 8538.6 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | v47 | 931.56 | 4403.8 | 0.00 | 654 | 0/8 |
| Q21 URL contains | DuckDB | 2855.24 | 14858.5 | 0.00 | 0 | 0/8 |
| Q21 URL contains | v47 | 2482.95 | 4931.3 | 0.00 | 6416 | 0/8 |

[v47-mounted-a](v47-mounted-a-stats.csv) · [v47-mounted-b](v47-mounted-b-stats.csv)
