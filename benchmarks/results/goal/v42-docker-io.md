### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 47.10 | 331.5 | 0.00 | 0 | 0/12 |
| NYC taxi | v42 | 13.91 | 96.0 | 0.00 | 0 | 0/12 |
| NYC taxi | v32 | 41.59 | 236.9 | 0.00 | 0 | 0/12 |
| Hits regions | DuckDB | 13.86 | 84.7 | 0.00 | 0 | 0/12 |
| Hits regions | v42 | 7.50 | 48.0 | 0.00 | 0 | 0/12 |
| Hits regions | v32 | 10.96 | 58.2 | 0.00 | 0 | 0/12 |
| SF10 lineitem | DuckDB | 214.75 | 1669.1 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v42 | 53.20 | 401.3 | 0.00 | 0 | 0/12 |
| SF10 lineitem | v32 | 131.06 | 802.6 | 0.00 | 0 | 0/12 |
| Q2 count | DuckDB | 51.87 | 260.3 | 0.00 | 0 | 0/12 |
| Q2 count | v42 | 18.25 | 39.6 | 0.00 | 479.5 | 0/12 |
| Q2 count | v32 | 41.79 | 155.9 | 0.00 | 483 | 0/12 |
| Q8 grouped count | DuckDB | 52.76 | 269.2 | 0.00 | 0 | 0/12 |
| Q8 grouped count | v42 | 18.97 | 36.8 | 0.00 | 480.5 | 0/12 |
| Q8 grouped count | v32 | 41.53 | 141.1 | 0.00 | 483 | 0/12 |
| URL nonempty | DuckDB | 96.33 | 640.0 | 0.00 | 0 | 0/12 |
| URL nonempty | v42 | 10.62 | 40.4 | 0.00 | 0 | 0/12 |
| URL nonempty | v32 | 47.68 | 299.4 | 0.00 | 0 | 0/12 |
| Title nonempty | DuckDB | 200.94 | 1279.3 | 0.00 | 0 | 0/12 |
| Title nonempty | v42 | 45.29 | 241.9 | 0.00 | 0 | 0/12 |
| Title nonempty | v32 | 90.55 | 462.2 | 0.00 | 0 | 0/12 |
| Model nonempty | DuckDB | 5.83 | 27.0 | 0.00 | 0 | 0/12 |
| Model nonempty | v42 | 1.74 | 7.0 | 0.00 | 0 | 0/12 |
| Model nonempty | v32 | 4.09 | 16.6 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 105.85 | 332.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | v42 | 40.75 | 146.2 | 0.00 | 300.5 | 0/12 |
| Q37 URL ranking | v32 | 110.93 | 249.5 | 0.00 | 218 | 0/12 |
| Q38 Title ranking | DuckDB | 59.14 | 196.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v42 | 23.64 | 68.7 | 0.00 | 254.5 | 0/12 |
| Q38 Title ranking | v32 | 60.40 | 142.2 | 0.00 | 218 | 0/12 |
| Q5 distinct users | DuckDB | 510.66 | 3585.5 | 0.00 | 0 | 0/12 |
| Q5 distinct users | v42 | 210.66 | 841.1 | 0.00 | 634.5 | 0/12 |
| Q5 distinct users | v32 | 590.02 | 3522.0 | 0.00 | 541.5 | 0/12 |
| Q6 distinct phrases | DuckDB | 619.32 | 4608.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v42 | 433.42 | 2420.2 | 0.00 | 584 | 0/12 |
| Q6 distinct phrases | v32 | 819.13 | 5237.5 | 0.00 | 551 | 0/12 |
| Q13 phrase ranking | DuckDB | 679.06 | 4966.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v42 | 504.45 | 2664.4 | 0.00 | 584 | 0/12 |
| Q13 phrase ranking | v32 | 809.12 | 5127.7 | 0.00 | 541 | 0/12 |
| Q21 URL contains | DuckDB | 2459.32 | 16624.6 | 0.00 | 0 | 0/12 |
| Q21 URL contains | v42 | 1095.68 | 4066.8 | 0.00 | 5086 | 0/12 |
| Q21 URL contains | v32 | 1853.36 | 9618.8 | 0.00 | 2128 | 0/12 |

[v42-docker-a](v42-docker-a-stats.csv) · [v42-docker-b](v42-docker-b-stats.csv)
