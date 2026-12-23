### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| pairs-refresh | DuckDB | 37.69 | 230.7 | 0.00 | 0 | 0/9 |
| pairs-refresh | log-recent | 24.48 | 146.4 | 0.00 | 0 | 0/9 |
| pairs-refresh | v45 | 31.03 | 176.8 | 0.00 | 0 | 0/9 |
| pairs-engine | DuckDB | 37.12 | 230.1 | 0.00 | 0 | 0/9 |
| pairs-engine | log-recent | 23.07 | 127.6 | 0.00 | 0 | 0/9 |
| pairs-engine | v45 | 23.71 | 133.2 | 0.00 | 0 | 0/9 |
| pairs-shuffled | DuckDB | 31.77 | 226.7 | 0.00 | 0 | 0/9 |
| pairs-shuffled | log-recent | 22.17 | 132.3 | 0.00 | 0 | 0/9 |
| pairs-shuffled | v45 | 23.27 | 134.1 | 0.00 | 0 | 0/9 |
| pairs-taxi | DuckDB | 107.49 | 797.3 | 0.00 | 0 | 0/9 |
| pairs-taxi | log-recent | 107.41 | 711.9 | 0.00 | 0 | 0/9 |
| pairs-taxi | v45 | 202.27 | 1309.9 | 0.00 | 0 | 0/9 |
| pairs-regions | DuckDB | 21.30 | 133.5 | 0.00 | 0 | 0/9 |
| pairs-regions | log-recent | 27.36 | 147.9 | 0.00 | 0 | 0/9 |
| pairs-regions | v45 | 33.01 | 162.0 | 0.00 | 0 | 0/9 |
| pairs-runs | DuckDB | 16.86 | 109.0 | 0.00 | 0 | 0/9 |
| pairs-runs | log-recent | 7.71 | 43.0 | 0.00 | 0 | 0/9 |
| pairs-runs | v45 | 7.79 | 42.7 | 0.00 | 0 | 0/9 |
| distinct-wide | DuckDB | 19.12 | 115.1 | 0.00 | 0 | 1/9 |
| distinct-wide | log-recent | 15.82 | 105.0 | 0.00 | 0 | 0/9 |
| distinct-wide | v45 | 16.04 | 106.0 | 0.00 | 0 | 0/9 |
| distinct-one | DuckDB | 29.73 | 196.0 | 0.00 | 0 | 1/9 |
| distinct-one | log-recent | 26.04 | 158.6 | 0.00 | 0 | 0/9 |
| distinct-one | v45 | 27.18 | 172.2 | 0.00 | 0 | 0/9 |
| distinct-sparse | DuckDB | 6.76 | 33.2 | 0.00 | 0 | 1/9 |
| distinct-sparse | log-recent | 7.14 | 39.1 | 0.00 | 0 | 0/9 |
| distinct-sparse | v45 | 6.96 | 38.0 | 0.00 | 0 | 0/9 |
| distinct-hot | DuckDB | 20.89 | 127.1 | 0.00 | 0 | 2/9 |
| distinct-hot | log-recent | 11.06 | 62.4 | 0.00 | 0 | 0/9 |
| distinct-hot | v45 | 11.00 | 65.3 | 0.00 | 0 | 0/9 |
| report-Q9-8 | DuckDB | 32.89 | 210.8 | 0.00 | 0 | 0/9 |
| report-Q9-8 | log-recent | 29.43 | 151.8 | 0.00 | 0 | 0/9 |
| report-Q9-8 | v45 | 29.49 | 154.5 | 0.00 | 0 | 0/9 |
| report-Q11-8 | DuckDB | 12.79 | 68.4 | 0.00 | 0 | 0/9 |
| report-Q11-8 | log-recent | 10.40 | 53.4 | 0.00 | 0 | 0/9 |
| report-Q11-8 | v45 | 10.84 | 52.3 | 0.00 | 0 | 0/9 |
| report-Q14-8 | DuckDB | 76.25 | 517.3 | 0.00 | 0 | 0/9 |
| report-Q14-8 | log-recent | 52.78 | 268.9 | 0.00 | 0 | 0/9 |
| report-Q14-8 | v45 | 52.55 | 270.9 | 0.00 | 0 | 0/9 |
| report-Q9-100 | DuckDB | 428.92 | 3257.9 | 0.00 | 0 | 0/9 |
| report-Q9-100 | log-recent | 266.47 | 1830.1 | 0.00 | 0 | 1/9 |
| report-Q9-100 | v45 | 265.44 | 1789.4 | 0.00 | 0 | 1/9 |

[recent46a](recent46a-stats.csv)
