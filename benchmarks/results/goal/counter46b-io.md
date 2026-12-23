### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q14-100 | DuckDB | 970.72 | 7515.8 | 0.00 | 0 | 3/8 |
| report-Q14-100 | counter-cached | 475.25 | 3254.3 | 0.00 | 0 | 0/8 |
| report-Q14-100 | log-private | 468.23 | 3234.2 | 0.00 | 0 | 0/8 |
| report-Q14-100 | v45 | 458.29 | 3124.0 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 110.77 | 837.5 | 0.00 | 0 | 0/8 |
| report-Q11-100 | counter-cached | 63.00 | 446.0 | 0.00 | 0 | 0/8 |
| report-Q11-100 | log-private | 64.24 | 472.8 | 0.00 | 0 | 0/8 |
| report-Q11-100 | v45 | 61.49 | 451.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 392.94 | 3070.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | counter-cached | 258.14 | 1749.2 | 0.00 | 0 | 0/8 |
| report-Q9-100 | log-private | 239.14 | 1619.3 | 0.00 | 0 | 0/8 |
| report-Q9-100 | v45 | 250.59 | 1705.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 81.78 | 519.6 | 0.00 | 0 | 0/8 |
| report-Q14-8 | counter-cached | 55.52 | 301.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | log-private | 60.79 | 332.3 | 0.00 | 0 | 0/8 |
| report-Q14-8 | v45 | 53.72 | 290.2 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 14.23 | 71.1 | 0.00 | 0 | 0/8 |
| report-Q11-8 | counter-cached | 9.76 | 50.2 | 0.00 | 0 | 0/8 |
| report-Q11-8 | log-private | 10.73 | 52.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | v45 | 10.03 | 51.2 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 34.46 | 214.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | counter-cached | 27.97 | 147.0 | 0.00 | 0 | 0/8 |
| report-Q9-8 | log-private | 28.93 | 148.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | v45 | 29.22 | 154.5 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 6.33 | 31.8 | 0.00 | 0 | 0/8 |
| distinct-sparse | counter-cached | 7.15 | 38.8 | 0.00 | 0 | 0/8 |
| distinct-sparse | log-private | 6.65 | 37.3 | 0.00 | 0 | 0/8 |
| distinct-sparse | v45 | 7.03 | 37.0 | 0.00 | 0 | 0/8 |
| distinct-one | DuckDB | 28.30 | 193.0 | 0.00 | 0 | 0/8 |
| distinct-one | counter-cached | 23.01 | 142.6 | 0.00 | 0 | 0/8 |
| distinct-one | log-private | 23.05 | 141.7 | 0.00 | 0 | 0/8 |
| distinct-one | v45 | 23.07 | 147.8 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 17.23 | 109.6 | 0.00 | 0 | 0/8 |
| distinct-hot | counter-cached | 9.37 | 54.4 | 0.00 | 0 | 0/8 |
| distinct-hot | log-private | 8.67 | 51.4 | 0.00 | 0 | 0/8 |
| distinct-hot | v45 | 9.43 | 54.3 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 15.88 | 106.8 | 0.00 | 0 | 0/8 |
| distinct-wide | counter-cached | 13.22 | 84.6 | 0.00 | 0 | 0/8 |
| distinct-wide | log-private | 12.78 | 85.4 | 0.00 | 0 | 0/8 |
| distinct-wide | v45 | 14.06 | 90.9 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 28.06 | 200.0 | 0.00 | 0 | 0/8 |
| pairs-shuffled | counter-cached | 20.57 | 119.1 | 0.00 | 0 | 0/8 |
| pairs-shuffled | log-private | 21.26 | 120.2 | 0.00 | 0 | 0/8 |
| pairs-shuffled | v45 | 20.56 | 120.1 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 17.71 | 117.4 | 0.00 | 0 | 0/8 |
| pairs-runs | counter-cached | 7.70 | 45.6 | 0.00 | 0 | 0/8 |
| pairs-runs | log-private | 8.17 | 47.7 | 0.00 | 0 | 0/8 |
| pairs-runs | v45 | 7.80 | 47.1 | 0.00 | 0 | 0/8 |

[counter46b](counter46b-stats.csv)
