### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 445.89 | 3437.9 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-dense | 258.96 | 1793.6 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-adapt | 260.33 | 1767.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-recent | 270.31 | 1851.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 257.39 | 1746.3 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 38.10 | 245.6 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-dense | 29.12 | 153.2 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-adapt | 30.93 | 160.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-recent | 29.55 | 151.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 31.47 | 157.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 16.92 | 81.2 | 0.00 | 0 | 1/10 |
| report-Q11-8 | log-dense | 14.03 | 71.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | log-adapt | 11.28 | 58.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | log-recent | 11.24 | 55.6 | 0.00 | 0 | 0/10 |
| report-Q11-8 | v45 | 11.88 | 59.5 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 83.19 | 567.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | log-dense | 55.01 | 288.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | log-adapt | 54.45 | 279.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | log-recent | 54.21 | 274.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 55.06 | 276.4 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 16.81 | 111.9 | 0.00 | 0 | 0/10 |
| pairs-runs | log-dense | 8.34 | 45.4 | 0.00 | 0 | 0/10 |
| pairs-runs | log-adapt | 7.86 | 43.7 | 0.00 | 0 | 0/10 |
| pairs-runs | log-recent | 8.38 | 44.3 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 7.88 | 43.1 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 30.52 | 214.0 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-dense | 22.88 | 142.6 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-adapt | 25.17 | 149.8 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-recent | 21.50 | 131.3 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 22.54 | 130.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 103.55 | 783.3 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-dense | 221.74 | 1401.9 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-adapt | 127.17 | 812.1 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-recent | 94.13 | 622.8 | 0.00 | 0 | 0/10 |
| pairs-taxi | v45 | 204.06 | 1314.7 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 19.20 | 118.9 | 0.00 | 0 | 0/10 |
| pairs-regions | log-dense | 24.07 | 118.4 | 0.00 | 0 | 0/10 |
| pairs-regions | log-adapt | 22.31 | 113.4 | 0.00 | 0 | 0/10 |
| pairs-regions | log-recent | 22.15 | 112.5 | 0.00 | 0 | 0/10 |
| pairs-regions | v45 | 24.02 | 121.5 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 40.03 | 241.4 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-dense | 32.07 | 182.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-adapt | 26.53 | 150.8 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-recent | 29.95 | 169.1 | 0.00 | 0 | 0/10 |
| pairs-refresh | v45 | 34.88 | 192.5 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 31.79 | 199.1 | 0.00 | 0 | 0/10 |
| pairs-counter | log-dense | 19.10 | 105.1 | 0.00 | 0 | 0/10 |
| pairs-counter | log-adapt | 19.36 | 104.9 | 0.00 | 0 | 0/10 |
| pairs-counter | log-recent | 19.15 | 106.3 | 0.00 | 0 | 0/10 |
| pairs-counter | v45 | 18.89 | 104.5 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 38.15 | 238.1 | 0.00 | 0 | 0/10 |
| pairs-engine | log-dense | 24.45 | 141.0 | 0.00 | 0 | 0/10 |
| pairs-engine | log-adapt | 22.95 | 132.1 | 0.00 | 0 | 0/10 |
| pairs-engine | log-recent | 23.81 | 135.6 | 0.00 | 0 | 0/10 |
| pairs-engine | v45 | 23.87 | 135.4 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 18.52 | 117.5 | 0.00 | 0 | 0/10 |
| distinct-hot | log-dense | 10.38 | 61.8 | 0.00 | 0 | 0/10 |
| distinct-hot | log-adapt | 10.15 | 58.2 | 0.00 | 0 | 0/10 |
| distinct-hot | log-recent | 9.93 | 58.7 | 0.00 | 0 | 0/10 |
| distinct-hot | v45 | 10.07 | 57.7 | 0.00 | 0 | 0/10 |
| distinct-one | DuckDB | 29.86 | 186.7 | 0.00 | 0 | 0/10 |
| distinct-one | log-dense | 25.62 | 159.9 | 0.00 | 0 | 0/10 |
| distinct-one | log-adapt | 25.23 | 153.8 | 0.00 | 0 | 0/10 |
| distinct-one | log-recent | 25.30 | 151.9 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 25.06 | 152.7 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 18.37 | 112.5 | 0.00 | 0 | 0/10 |
| distinct-wide | log-dense | 14.11 | 92.1 | 0.00 | 0 | 0/10 |
| distinct-wide | log-adapt | 14.48 | 93.3 | 0.00 | 0 | 0/10 |
| distinct-wide | log-recent | 14.08 | 91.2 | 0.00 | 0 | 0/10 |
| distinct-wide | v45 | 15.93 | 106.0 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 7.45 | 36.2 | 0.00 | 0 | 0/10 |
| distinct-sparse | log-dense | 7.25 | 40.8 | 0.00 | 0 | 0/10 |
| distinct-sparse | log-adapt | 7.50 | 42.0 | 0.00 | 0 | 0/10 |
| distinct-sparse | log-recent | 7.36 | 43.0 | 0.00 | 0 | 0/10 |
| distinct-sparse | v45 | 7.36 | 41.0 | 0.00 | 0 | 0/10 |

[dense46a](dense46a-stats.csv)
