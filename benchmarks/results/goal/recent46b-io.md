### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 455.15 | 3498.3 | 0.00 | 0 | 0/9 |
| report-Q9-100 | log-recent | 271.58 | 1830.8 | 0.00 | 0 | 0/9 |
| report-Q9-100 | v45 | 261.32 | 1781.8 | 0.00 | 0 | 1/9 |
| report-Q14-8 | DuckDB | 76.78 | 511.7 | 0.00 | 0 | 0/9 |
| report-Q14-8 | log-recent | 53.94 | 277.8 | 0.00 | 0 | 0/9 |
| report-Q14-8 | v45 | 53.66 | 272.3 | 0.00 | 0 | 0/9 |
| report-Q11-8 | DuckDB | 14.62 | 70.9 | 0.00 | 0 | 0/9 |
| report-Q11-8 | log-recent | 10.39 | 54.9 | 0.00 | 0 | 0/9 |
| report-Q11-8 | v45 | 12.12 | 54.7 | 0.00 | 0 | 0/9 |
| report-Q9-8 | DuckDB | 34.13 | 209.8 | 0.00 | 0 | 0/9 |
| report-Q9-8 | log-recent | 29.34 | 149.2 | 0.00 | 0 | 0/9 |
| report-Q9-8 | v45 | 29.04 | 150.8 | 0.00 | 0 | 0/9 |
| distinct-hot | DuckDB | 19.42 | 117.7 | 0.00 | 0 | 0/9 |
| distinct-hot | log-recent | 10.32 | 59.8 | 0.00 | 0 | 0/9 |
| distinct-hot | v45 | 10.38 | 58.3 | 0.00 | 0 | 0/9 |
| distinct-sparse | DuckDB | 6.96 | 34.3 | 0.00 | 0 | 0/9 |
| distinct-sparse | log-recent | 7.45 | 40.8 | 0.00 | 0 | 0/9 |
| distinct-sparse | v45 | 7.58 | 39.6 | 0.00 | 0 | 0/9 |
| distinct-one | DuckDB | 31.11 | 211.6 | 0.00 | 0 | 1/9 |
| distinct-one | log-recent | 27.43 | 170.4 | 0.00 | 0 | 0/9 |
| distinct-one | v45 | 28.53 | 178.5 | 0.00 | 0 | 0/9 |
| distinct-wide | DuckDB | 23.28 | 140.6 | 0.00 | 0 | 2/9 |
| distinct-wide | log-recent | 15.95 | 100.5 | 0.00 | 0 | 0/9 |
| distinct-wide | v45 | 16.16 | 96.3 | 0.00 | 0 | 0/9 |
| pairs-runs | DuckDB | 18.00 | 118.1 | 0.00 | 0 | 0/9 |
| pairs-runs | log-recent | 8.48 | 45.3 | 0.00 | 0 | 0/9 |
| pairs-runs | v45 | 8.48 | 48.1 | 0.00 | 0 | 0/9 |
| pairs-regions | DuckDB | 17.47 | 112.2 | 0.00 | 0 | 0/9 |
| pairs-regions | log-recent | 20.78 | 105.5 | 0.00 | 0 | 0/9 |
| pairs-regions | v45 | 23.80 | 117.9 | 0.00 | 0 | 0/9 |
| pairs-taxi | DuckDB | 98.62 | 745.8 | 0.00 | 0 | 0/9 |
| pairs-taxi | log-recent | 90.25 | 607.1 | 0.00 | 0 | 0/9 |
| pairs-taxi | v45 | 180.49 | 1130.0 | 0.00 | 0 | 0/9 |
| pairs-shuffled | DuckDB | 33.50 | 238.8 | 0.00 | 0 | 0/9 |
| pairs-shuffled | log-recent | 23.77 | 131.4 | 0.00 | 0 | 0/9 |
| pairs-shuffled | v45 | 26.75 | 168.7 | 0.00 | 0 | 0/9 |
| pairs-engine | DuckDB | 37.51 | 232.4 | 0.00 | 0 | 0/9 |
| pairs-engine | log-recent | 23.13 | 134.6 | 0.00 | 0 | 0/9 |
| pairs-engine | v45 | 23.64 | 132.4 | 0.00 | 0 | 0/9 |
| pairs-refresh | DuckDB | 35.59 | 214.5 | 0.00 | 0 | 0/9 |
| pairs-refresh | log-recent | 22.59 | 135.6 | 0.00 | 0 | 0/9 |
| pairs-refresh | v45 | 27.19 | 159.7 | 0.00 | 0 | 0/9 |

[recent46b](recent46b-stats.csv)
