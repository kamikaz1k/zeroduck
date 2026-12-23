### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v47 | 237.71 | 1599.8 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 474.56 | 3658.1 | 0.00 | 0 | 0/24 |
| report-Q9-100 | pair-raw | 241.94 | 1640.2 | 0.00 | 0 | 0/24 |
| report-Q9-100 | pair-span | 240.19 | 1633.3 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 416.75 | 2951.5 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 976.69 | 7546.0 | 0.00 | 0 | 9/24 |
| report-Q14-100 | pair-raw | 419.77 | 2994.5 | 0.00 | 0 | 0/24 |
| report-Q14-100 | pair-span | 408.06 | 2981.4 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 55.20 | 381.8 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 135.41 | 1028.3 | 0.00 | 0 | 0/24 |
| report-Q11-100 | pair-raw | 55.10 | 364.8 | 0.00 | 0 | 0/24 |
| report-Q11-100 | pair-span | 53.22 | 372.5 | 0.00 | 0 | 0/24 |
| report-Q9-8 | v47 | 26.27 | 133.5 | 0.00 | 0 | 0/24 |
| report-Q9-8 | DuckDB | 34.18 | 211.9 | 0.00 | 0 | 0/24 |
| report-Q9-8 | pair-raw | 26.69 | 132.1 | 0.00 | 0 | 0/24 |
| report-Q9-8 | pair-span | 25.82 | 126.9 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 44.79 | 236.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 76.91 | 515.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | pair-raw | 45.12 | 231.3 | 0.00 | 0 | 0/24 |
| report-Q14-8 | pair-span | 47.41 | 236.8 | 0.00 | 0 | 0/24 |
| report-Q11-8 | v47 | 9.33 | 46.3 | 0.00 | 0 | 0/24 |
| report-Q11-8 | DuckDB | 13.57 | 68.0 | 0.00 | 0 | 0/24 |
| report-Q11-8 | pair-raw | 8.95 | 44.1 | 0.00 | 0 | 0/24 |
| report-Q11-8 | pair-span | 9.20 | 44.9 | 0.00 | 0 | 0/24 |
| pairs-runs | v47 | 7.81 | 44.4 | 0.00 | 0 | 0/24 |
| pairs-runs | DuckDB | 16.90 | 112.2 | 0.00 | 0 | 0/24 |
| pairs-runs | pair-raw | 7.88 | 44.9 | 0.00 | 0 | 0/24 |
| pairs-runs | pair-span | 7.92 | 43.0 | 0.00 | 0 | 0/24 |
| pairs-shuffled | v47 | 22.21 | 124.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | DuckDB | 29.38 | 207.3 | 0.00 | 0 | 0/24 |
| pairs-shuffled | pair-raw | 21.37 | 124.0 | 0.00 | 0 | 0/24 |
| pairs-shuffled | pair-span | 21.21 | 121.8 | 0.00 | 0 | 0/24 |
| pairs-counter | v47 | 16.52 | 91.3 | 0.00 | 0 | 0/24 |
| pairs-counter | DuckDB | 38.08 | 232.6 | 0.00 | 0 | 0/24 |
| pairs-counter | pair-raw | 18.17 | 92.8 | 0.00 | 0 | 0/24 |
| pairs-counter | pair-span | 18.50 | 97.2 | 0.00 | 0 | 0/24 |
| pairs-refresh | v47 | 26.75 | 149.1 | 0.00 | 0 | 0/24 |
| pairs-refresh | DuckDB | 37.55 | 224.2 | 0.00 | 0 | 0/24 |
| pairs-refresh | pair-raw | 28.05 | 153.6 | 0.00 | 0 | 0/24 |
| pairs-refresh | pair-span | 27.86 | 149.5 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 187.08 | 1219.0 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 103.23 | 757.0 | 0.00 | 0 | 0/24 |
| pairs-taxi | pair-raw | 165.71 | 1051.9 | 0.00 | 0 | 0/24 |
| pairs-taxi | pair-span | 179.58 | 1168.6 | 0.00 | 0 | 0/24 |
| pairs-quantity | v47 | 575.49 | 4244.8 | 0.00 | 0 | 0/24 |
| pairs-quantity | DuckDB | 549.26 | 4309.4 | 0.00 | 0 | 0/24 |
| pairs-quantity | pair-raw | 600.76 | 4434.9 | 0.00 | 0 | 0/24 |
| pairs-quantity | pair-span | 549.23 | 4031.2 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 12.68 | 77.2 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 23.89 | 139.8 | 0.00 | 0 | 0/24 |
| distinct-wide | pair-raw | 13.34 | 75.5 | 0.00 | 0 | 0/24 |
| distinct-wide | pair-span | 12.18 | 65.6 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 10.57 | 62.0 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 22.13 | 135.8 | 0.00 | 0 | 0/24 |
| distinct-hot | pair-raw | 10.72 | 66.0 | 0.00 | 0 | 0/24 |
| distinct-hot | pair-span | 10.30 | 59.9 | 0.00 | 0 | 0/24 |

[span48-a](span48-a-stats.csv) · [span48-b](span48-b-stats.csv)
