### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 32.98 | 246.4 | 0.00 | 0 | 0/8 |
| NYC taxi | v42 | 11.61 | 87.6 | 0.00 | 0 | 0/8 |
| Hits regions | DuckDB | 9.67 | 59.7 | 0.00 | 0 | 0/8 |
| Hits regions | v42 | 4.69 | 31.8 | 0.00 | 0 | 0/8 |
| SF10 lineitem | DuckDB | 116.72 | 912.7 | 0.00 | 0 | 0/8 |
| SF10 lineitem | v42 | 47.16 | 364.1 | 0.00 | 0 | 0/8 |
| Q2 count | DuckDB | 43.80 | 200.9 | 0.00 | 0 | 0/8 |
| Q2 count | v42 | 16.45 | 34.2 | 0.00 | 477.5 | 0/8 |
| Q8 grouped count | DuckDB | 54.99 | 234.3 | 0.00 | 0 | 0/8 |
| Q8 grouped count | v42 | 20.41 | 32.8 | 0.00 | 484 | 0/8 |
| URL nonempty | DuckDB | 63.68 | 400.4 | 0.00 | 0 | 0/8 |
| URL nonempty | v42 | 13.08 | 55.1 | 0.00 | 0 | 0/8 |
| Title nonempty | DuckDB | 86.34 | 595.0 | 0.00 | 0 | 0/8 |
| Title nonempty | v42 | 52.84 | 325.8 | 0.00 | 0 | 0/8 |
| Model nonempty | DuckDB | 4.05 | 19.3 | 0.00 | 0 | 0/8 |
| Model nonempty | v42 | 0.92 | 4.3 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | DuckDB | 90.32 | 285.5 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v42 | 43.11 | 144.1 | 0.00 | 303 | 0/8 |
| Q38 Title ranking | DuckDB | 46.47 | 159.2 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v42 | 22.94 | 64.8 | 0.00 | 257 | 0/8 |
| Q5 distinct users | DuckDB | 387.61 | 2731.4 | 0.00 | 0 | 0/8 |
| Q5 distinct users | v42 | 211.67 | 902.4 | 0.00 | 617 | 0/8 |
| Q6 distinct phrases | DuckDB | 482.04 | 3340.5 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | v42 | 477.39 | 2634.6 | 0.00 | 584.5 | 0/8 |
| Q13 phrase ranking | DuckDB | 561.78 | 3753.7 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | v42 | 477.47 | 2587.2 | 0.00 | 568 | 1/8 |
| Q21 URL contains | DuckDB | 1498.28 | 10168.3 | 0.00 | 0 | 0/8 |
| Q21 URL contains | v42 | 939.58 | 3992.5 | 0.00 | 4931.5 | 0/8 |

[v42-host-a](v42-host-a-stats.csv) · [v42-host-b](v42-host-b-stats.csv)
