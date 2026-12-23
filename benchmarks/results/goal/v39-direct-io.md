### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 27.92 | 206.0 | 0.00 | 0 | 0/20 |
| NYC taxi | v39 | 10.14 | 76.6 | 0.00 | 0 | 0/20 |
| Hits regions | DuckDB | 9.23 | 56.1 | 0.00 | 0 | 0/20 |
| Hits regions | v39 | 4.26 | 29.8 | 0.00 | 0 | 0/20 |
| SF10 lineitem | DuckDB | 108.36 | 843.1 | 0.00 | 0 | 0/20 |
| SF10 lineitem | v39 | 41.41 | 322.9 | 0.00 | 0 | 0/20 |
| Q2 count | DuckDB | 25.55 | 165.3 | 0.00 | 0 | 0/20 |
| Q2 count | v39 | 3.55 | 22.2 | 0.00 | 0 | 0/20 |
| Q8 grouped count | DuckDB | 26.74 | 171.5 | 0.00 | 0 | 0/20 |
| Q8 grouped count | v39 | 3.12 | 18.9 | 0.00 | 0 | 0/20 |
| URL nonempty | DuckDB | 48.39 | 309.0 | 0.00 | 0 | 0/20 |
| URL nonempty | v39 | 10.43 | 39.2 | 0.00 | 0 | 0/20 |
| Title nonempty | DuckDB | 77.23 | 479.3 | 0.00 | 0 | 0/20 |
| Title nonempty | v39 | 36.60 | 201.6 | 0.00 | 0 | 0/20 |
| Model nonempty | DuckDB | 3.99 | 19.7 | 0.00 | 0 | 0/20 |
| Model nonempty | v39 | 1.06 | 4.4 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | DuckDB | 52.44 | 203.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v39 | 33.81 | 160.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 32.53 | 133.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v39 | 16.15 | 76.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 314.65 | 2445.8 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v39 | 128.30 | 878.3 | 0.00 | 0 | 4/20 |
| Q6 distinct phrases | DuckDB | 357.42 | 2724.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v39 | 270.50 | 1908.6 | 0.00 | 0 | 4/20 |
| Q13 phrase ranking | DuckDB | 387.28 | 2940.3 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | v39 | 350.67 | 2348.7 | 0.00 | 0 | 8/20 |
| Q21 URL contains | DuckDB | 1252.92 | 9791.6 | 0.00 | 0 | 2/20 |
| Q21 URL contains | v39 | 414.37 | 3230.6 | 0.00 | 0 | 3/20 |

[v39-a](v39-a-stats.csv) · [v39-b](v39-b-stats.csv)
