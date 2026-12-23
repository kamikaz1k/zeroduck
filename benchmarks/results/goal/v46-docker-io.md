### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 43.44 | 317.9 | 0.00 | 0 | 0/12 |
| NYC taxi | v46 | 13.69 | 91.5 | 0.00 | 0 | 0/12 |
| NYC taxi | v32 | 40.23 | 236.2 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 12.99 | 79.5 | 0.00 | 0 | 0/12 |
| Hits regions | v46 | 6.90 | 46.2 | 0.00 | 0 | 0/12 |
| Hits regions | v32 | 9.87 | 55.6 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 222.54 | 1733.6 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v46 | 53.40 | 391.6 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v32 | 130.97 | 794.9 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 52.07 | 256.1 | 0.00 | 0 | 0/12 |
| Q2 count | v46 | 18.29 | 39.4 | 0.00 | 479.5 | 0/12 |
| Q2 count | v32 | 44.13 | 161.0 | 0.00 | 483 | 0/12 |
| Q8 grouped count | DuckDB | 62.23 | 302.4 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v46 | 21.99 | 39.0 | 0.00 | 478 | 0/12 |
| Q8 grouped count | v32 | 45.38 | 146.5 | 0.00 | 483 | 0/12 |
| URL nonempty | DuckDB | 120.25 | 774.3 | 0.00 | 0 | 0/12 |
| URL nonempty | v46 | 34.69 | 225.8 | 0.00 | 0 | 0/12 |
| URL nonempty | v32 | 63.20 | 385.2 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 166.30 | 1113.1 | 0.00 | 0 | 0/12 |
| Title nonempty | v46 | 48.64 | 298.7 | 0.00 | 0 | 0/12 |
| Title nonempty | v32 | 89.76 | 452.6 | 0.00 | 0 | 0/12 |
| Model nonempty | DuckDB | 5.92 | 27.3 | 0.00 | 0 | 0/12 |
| Model nonempty | v46 | 1.73 | 7.1 | 0.00 | 0 | 0/12 |
| Model nonempty | v32 | 3.67 | 17.5 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 107.79 | 333.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v46 | 46.32 | 153.0 | 0.00 | 302 | 0/12 |
| Q37 URL ranking | v32 | 116.91 | 260.7 | 0.00 | 218 | 0/12 |
| Q38 Title ranking | DuckDB | 59.42 | 196.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 23.59 | 68.1 | 0.00 | 254 | 0/12 |
| Q38 Title ranking | v32 | 59.20 | 140.7 | 0.00 | 218 | 0/12 |
| Q5 distinct users | DuckDB | 496.18 | 3501.4 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v46 | 221.80 | 883.0 | 0.00 | 631.5 | 0/12 |
| Q5 distinct users | v32 | 615.89 | 3362.4 | 0.00 | 542.5 | 0/12 |
| Q6 distinct phrases | DuckDB | 736.59 | 5474.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 410.34 | 2226.4 | 0.00 | 607 | 0/12 |
| Q6 distinct phrases | v32 | 739.09 | 4675.6 | 0.00 | 560.5 | 0/12 |
| Q13 phrase ranking | DuckDB | 692.89 | 5173.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 406.62 | 2255.8 | 0.00 | 602 | 0/12 |
| Q13 phrase ranking | v32 | 889.53 | 5381.7 | 0.00 | 549 | 0/12 |
| Q21 URL contains | DuckDB | 2631.38 | 18288.7 | 0.00 | 0 | 0/12 |
| Q21 URL contains | v46 | 1675.86 | 7280.6 | 0.00 | 3247.5 | 0/12 |
| Q21 URL contains | v32 | 1798.44 | 9219.6 | 0.00 | 2548 | 0/12 |

[v46-docker-a](v46-docker-a-stats.csv) · [v46-docker-b](v46-docker-b-stats.csv)
