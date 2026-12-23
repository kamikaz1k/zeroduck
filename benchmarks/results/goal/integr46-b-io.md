### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-one | DuckDB | 42.44 | 283.8 | 0.00 | 0 | 0/10 |
| distinct-one | span-recent | 28.24 | 178.5 | 0.00 | 0 | 0/10 |
| distinct-one | span-int | 35.19 | 224.2 | 0.00 | 0 | 0/10 |
| distinct-one | span-mix | 32.77 | 209.5 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 45.24 | 286.1 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 23.91 | 142.7 | 0.00 | 0 | 0/10 |
| distinct-wide | span-recent | 12.70 | 69.1 | 0.00 | 0 | 0/10 |
| distinct-wide | span-int | 17.77 | 87.3 | 0.00 | 0 | 0/10 |
| distinct-wide | span-mix | 15.07 | 93.9 | 0.00 | 0 | 0/10 |
| distinct-wide | v45 | 17.52 | 103.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 85.49 | 577.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-recent | 56.40 | 320.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-int | 51.13 | 293.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | span-mix | 55.87 | 324.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 62.59 | 342.1 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 20.68 | 112.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | span-recent | 14.54 | 79.6 | 0.00 | 0 | 0/10 |
| report-Q11-8 | span-int | 12.98 | 56.8 | 0.00 | 0 | 0/10 |
| report-Q11-8 | span-mix | 14.01 | 74.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | v45 | 11.91 | 66.6 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 41.16 | 243.2 | 0.00 | 0 | 0/10 |
| report-Q9-8 | span-recent | 44.51 | 231.6 | 0.00 | 0 | 0/10 |
| report-Q9-8 | span-int | 34.60 | 180.4 | 0.00 | 0 | 0/10 |
| report-Q9-8 | span-mix | 33.22 | 170.2 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 35.20 | 188.1 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 19.41 | 121.1 | 0.00 | 0 | 0/10 |
| pairs-regions | span-recent | 20.36 | 107.7 | 0.00 | 0 | 0/10 |
| pairs-regions | span-int | 23.78 | 118.1 | 0.00 | 0 | 0/10 |
| pairs-regions | span-mix | 24.75 | 127.0 | 0.00 | 0 | 0/10 |
| pairs-regions | v45 | 26.19 | 135.5 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 38.75 | 223.9 | 0.00 | 0 | 0/10 |
| pairs-engine | span-recent | 18.20 | 105.1 | 0.00 | 0 | 0/10 |
| pairs-engine | span-int | 19.92 | 117.5 | 0.00 | 0 | 0/10 |
| pairs-engine | span-mix | 23.58 | 132.6 | 0.00 | 0 | 0/10 |
| pairs-engine | v45 | 22.54 | 132.4 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 31.94 | 203.3 | 0.00 | 0 | 0/10 |
| pairs-counter | span-recent | 16.91 | 93.6 | 0.00 | 0 | 0/10 |
| pairs-counter | span-int | 15.02 | 83.1 | 0.00 | 0 | 0/10 |
| pairs-counter | span-mix | 17.71 | 101.4 | 0.00 | 0 | 0/10 |
| pairs-counter | v45 | 20.34 | 115.1 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 115.52 | 835.9 | 0.00 | 0 | 0/10 |
| pairs-taxi | span-recent | 88.41 | 589.2 | 0.00 | 0 | 0/10 |
| pairs-taxi | span-int | 165.83 | 1067.3 | 0.00 | 0 | 0/10 |
| pairs-taxi | span-mix | 173.33 | 1122.7 | 0.00 | 0 | 0/10 |
| pairs-taxi | v45 | 177.10 | 1146.0 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 24.61 | 151.5 | 0.00 | 0 | 0/10 |
| pairs-runs | span-recent | 10.08 | 61.7 | 0.00 | 0 | 0/10 |
| pairs-runs | span-int | 10.83 | 61.3 | 0.00 | 0 | 0/10 |
| pairs-runs | span-mix | 10.23 | 58.6 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 9.65 | 57.6 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 50.21 | 338.3 | 0.00 | 0 | 0/10 |
| pairs-shuffled | span-recent | 30.10 | 172.5 | 0.00 | 0 | 0/10 |
| pairs-shuffled | span-int | 24.91 | 154.0 | 0.00 | 0 | 0/10 |
| pairs-shuffled | span-mix | 28.98 | 170.9 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 31.04 | 168.6 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 40.01 | 245.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | span-recent | 22.97 | 123.4 | 0.00 | 0 | 0/10 |
| pairs-refresh | span-int | 27.56 | 152.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | span-mix | 28.02 | 161.4 | 0.00 | 0 | 0/10 |
| pairs-refresh | v45 | 28.64 | 163.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 526.85 | 4046.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | span-recent | 275.04 | 1934.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | span-int | 272.76 | 1901.7 | 0.00 | 0 | 0/10 |
| report-Q9-100 | span-mix | 311.28 | 2119.7 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 357.63 | 2571.0 | 0.00 | 0 | 0/10 |

[integr46-b](integr46-b-stats.csv)
