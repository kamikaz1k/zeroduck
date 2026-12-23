### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 187.99 | 1333.5 | 0.00 | 0 | 0/12 |
| NYC taxi | v47 | 44.42 | 313.8 | 0.00 | 0 | 0/12 |
| NYC taxi | v32 | 96.07 | 533.0 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 23.51 | 139.3 | 0.00 | 0 | 0/12 |
| Hits regions | v47 | 15.43 | 103.4 | 0.00 | 0 | 0/12 |
| Hits regions | v32 | 19.54 | 96.2 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 498.77 | 3884.3 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v47 | 82.72 | 602.9 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v32 | 303.77 | 1913.0 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 119.70 | 534.1 | 0.00 | 0 | 0/12 |
| Q2 count | v47 | 49.65 | 87.2 | 0.00 | 480.5 | 0/12 |
| Q2 count | v32 | 87.40 | 315.0 | 0.00 | 483 | 0/12 |
| Q8 grouped count | DuckDB | 66.93 | 320.2 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v47 | 23.87 | 46.4 | 0.00 | 476 | 0/12 |
| Q8 grouped count | v32 | 53.90 | 159.7 | 0.00 | 483 | 0/12 |
| URL nonempty | DuckDB | 179.61 | 1100.1 | 0.00 | 0 | 0/12 |
| URL nonempty | v47 | 19.17 | 69.6 | 0.00 | 0 | 0/12 |
| URL nonempty | v32 | 103.51 | 626.4 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 203.43 | 1355.1 | 0.00 | 0 | 0/12 |
| Title nonempty | v47 | 47.76 | 261.1 | 0.00 | 0 | 0/12 |
| Title nonempty | v32 | 109.45 | 580.2 | 0.00 | 0 | 0/12 |
| Model nonempty | DuckDB | 12.73 | 53.9 | 0.00 | 0 | 0/12 |
| Model nonempty | v47 | 3.42 | 12.4 | 0.00 | 0 | 0/12 |
| Model nonempty | v32 | 6.85 | 30.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 132.41 | 401.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v47 | 62.04 | 178.9 | 0.00 | 302 | 0/12 |
| Q37 URL ranking | v32 | 123.41 | 285.9 | 0.00 | 218 | 0/12 |
| Q38 Title ranking | DuckDB | 89.89 | 274.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 31.31 | 84.5 | 0.00 | 254 | 0/12 |
| Q38 Title ranking | v32 | 84.73 | 196.7 | 0.00 | 218 | 0/12 |
| Q5 distinct users | DuckDB | 1019.01 | 6676.7 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v47 | 281.04 | 1080.6 | 0.00 | 660.5 | 0/12 |
| Q5 distinct users | v32 | 711.27 | 4077.2 | 0.00 | 540.5 | 0/12 |
| Q6 distinct phrases | DuckDB | 1367.69 | 9021.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 788.07 | 3607.9 | 0.00 | 659 | 0/12 |
| Q6 distinct phrases | v32 | 1638.69 | 8142.2 | 0.00 | 597 | 0/12 |
| Q13 phrase ranking | DuckDB | 1409.99 | 9151.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 568.24 | 2870.4 | 0.00 | 635 | 0/12 |
| Q13 phrase ranking | v32 | 1457.39 | 7987.1 | 0.00 | 568.5 | 0/12 |
| Q21 URL contains | DuckDB | 9404.06 | 44190.5 | 0.00 | 0 | 0/12 |
| Q21 URL contains | v47 | 7155.56 | 15035.1 | 0.00 | 6152.5 | 0/12 |
| Q21 URL contains | v32 | 8781.06 | 20655.3 | 0.00 | 5729.5 | 0/12 |

[v47-docker-a](v47-docker-a-stats.csv) · [v47-docker-b](v47-docker-b-stats.csv)
