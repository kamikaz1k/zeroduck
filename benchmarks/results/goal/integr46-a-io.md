### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 564.84 | 4344.6 | 0.00 | 0 | 0/10 |
| report-Q9-100 | span-mix | 396.81 | 2769.0 | 0.00 | 0 | 0/10 |
| report-Q9-100 | span-int | 299.81 | 2082.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | span-recent | 351.12 | 2407.7 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 440.12 | 3078.8 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 36.80 | 231.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | span-mix | 33.69 | 192.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | span-int | 26.50 | 155.6 | 0.00 | 0 | 0/10 |
| pairs-refresh | span-recent | 24.47 | 133.8 | 0.00 | 0 | 0/10 |
| pairs-refresh | v45 | 30.45 | 170.7 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 39.15 | 255.2 | 0.00 | 0 | 0/10 |
| pairs-shuffled | span-mix | 26.32 | 144.2 | 0.00 | 0 | 0/10 |
| pairs-shuffled | span-int | 28.17 | 170.9 | 0.00 | 0 | 0/10 |
| pairs-shuffled | span-recent | 23.59 | 145.9 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 29.60 | 181.0 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 21.23 | 140.5 | 0.00 | 0 | 0/10 |
| pairs-runs | span-mix | 9.28 | 53.1 | 0.00 | 0 | 0/10 |
| pairs-runs | span-int | 9.01 | 53.0 | 0.00 | 0 | 0/10 |
| pairs-runs | span-recent | 8.94 | 49.2 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 9.38 | 53.6 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 161.53 | 1236.8 | 0.00 | 0 | 0/10 |
| pairs-taxi | span-mix | 345.07 | 2241.7 | 0.00 | 0 | 0/10 |
| pairs-taxi | span-int | 262.87 | 1766.8 | 0.00 | 0 | 0/10 |
| pairs-taxi | span-recent | 144.12 | 979.0 | 0.00 | 0 | 0/10 |
| pairs-taxi | v45 | 315.56 | 2178.3 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 34.09 | 205.9 | 0.00 | 0 | 0/10 |
| pairs-counter | span-mix | 18.16 | 103.7 | 0.00 | 0 | 0/10 |
| pairs-counter | span-int | 16.54 | 89.4 | 0.00 | 0 | 0/10 |
| pairs-counter | span-recent | 17.38 | 90.2 | 0.00 | 0 | 0/10 |
| pairs-counter | v45 | 18.87 | 106.7 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 46.61 | 279.7 | 0.00 | 0 | 0/10 |
| pairs-engine | span-mix | 26.11 | 141.9 | 0.00 | 0 | 0/10 |
| pairs-engine | span-int | 25.03 | 143.1 | 0.00 | 0 | 0/10 |
| pairs-engine | span-recent | 21.24 | 117.6 | 0.00 | 0 | 0/10 |
| pairs-engine | v45 | 28.33 | 148.7 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 31.51 | 206.9 | 0.00 | 0 | 0/10 |
| pairs-regions | span-mix | 39.97 | 212.4 | 0.00 | 0 | 0/10 |
| pairs-regions | span-int | 31.45 | 158.0 | 0.00 | 0 | 0/10 |
| pairs-regions | span-recent | 32.97 | 180.1 | 0.00 | 0 | 0/10 |
| pairs-regions | v45 | 33.33 | 183.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 37.12 | 217.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | span-mix | 29.16 | 150.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | span-int | 25.31 | 128.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | span-recent | 26.10 | 134.2 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 26.27 | 141.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 13.94 | 67.6 | 0.00 | 0 | 0/10 |
| report-Q11-8 | span-mix | 7.89 | 41.4 | 0.00 | 0 | 0/10 |
| report-Q11-8 | span-int | 8.54 | 42.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | span-recent | 8.42 | 44.4 | 0.00 | 0 | 0/10 |
| report-Q11-8 | v45 | 9.16 | 48.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 100.67 | 676.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-mix | 59.76 | 316.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-int | 55.53 | 320.8 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-recent | 59.97 | 356.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 76.61 | 465.5 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 23.54 | 145.3 | 0.00 | 0 | 0/10 |
| distinct-wide | span-mix | 11.33 | 62.3 | 0.00 | 0 | 0/10 |
| distinct-wide | span-int | 15.53 | 87.6 | 0.00 | 0 | 0/10 |
| distinct-wide | span-recent | 13.11 | 81.4 | 0.00 | 0 | 0/10 |
| distinct-wide | v45 | 16.81 | 108.7 | 0.00 | 0 | 0/10 |
| distinct-one | DuckDB | 34.34 | 215.7 | 0.00 | 0 | 0/10 |
| distinct-one | span-mix | 26.44 | 165.7 | 0.00 | 0 | 0/10 |
| distinct-one | span-int | 25.74 | 158.9 | 0.00 | 0 | 0/10 |
| distinct-one | span-recent | 26.13 | 158.0 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 28.41 | 180.5 | 0.00 | 0 | 0/10 |

[integr46-a](integr46-a-stats.csv)
