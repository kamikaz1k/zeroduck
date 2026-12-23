### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| pairs-runs | DuckDB | 17.04 | 104.7 | 0.00 | 0 | 0/12 |
| pairs-runs | counter-cached | 7.96 | 47.5 | 0.00 | 0 | 0/12 |
| pairs-runs | log-private | 8.01 | 44.0 | 0.00 | 0 | 0/12 |
| pairs-runs | v45 | 7.87 | 42.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 27.05 | 194.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | counter-cached | 21.00 | 120.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | log-private | 20.75 | 118.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v45 | 20.73 | 119.3 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 19.33 | 122.8 | 0.00 | 0 | 0/12 |
| distinct-wide | counter-cached | 15.82 | 104.3 | 0.00 | 0 | 0/12 |
| distinct-wide | log-private | 14.88 | 98.8 | 0.00 | 0 | 0/12 |
| distinct-wide | v45 | 14.64 | 89.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.75 | 116.5 | 0.00 | 0 | 0/12 |
| distinct-hot | counter-cached | 9.79 | 58.7 | 0.00 | 0 | 0/12 |
| distinct-hot | log-private | 10.12 | 57.1 | 0.00 | 0 | 0/12 |
| distinct-hot | v45 | 9.55 | 60.1 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 26.48 | 178.0 | 0.00 | 0 | 0/12 |
| distinct-one | counter-cached | 22.63 | 142.9 | 0.00 | 0 | 0/12 |
| distinct-one | log-private | 21.93 | 138.4 | 0.00 | 0 | 0/12 |
| distinct-one | v45 | 22.49 | 141.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.30 | 30.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | counter-cached | 6.48 | 37.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | log-private | 6.64 | 36.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | v45 | 6.91 | 37.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 34.40 | 216.8 | 0.00 | 0 | 0/12 |
| report-Q9-8 | counter-cached | 29.22 | 154.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | log-private | 29.45 | 156.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 27.91 | 145.3 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.71 | 66.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | counter-cached | 9.68 | 48.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | log-private | 9.39 | 47.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v45 | 9.16 | 47.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.41 | 501.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | counter-cached | 57.90 | 284.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | log-private | 51.85 | 266.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v45 | 52.66 | 267.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 398.77 | 3074.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | counter-cached | 224.87 | 1533.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | log-private | 231.74 | 1573.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v45 | 235.12 | 1610.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 114.39 | 862.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | counter-cached | 64.18 | 473.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | log-private | 66.09 | 480.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v45 | 64.79 | 474.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 850.20 | 6530.1 | 0.00 | 0 | 4/12 |
| report-Q14-100 | counter-cached | 433.98 | 2909.3 | 0.00 | 0 | 0/12 |
| report-Q14-100 | log-private | 443.23 | 3031.8 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v45 | 443.92 | 2998.3 | 0.00 | 0 | 0/12 |

[counter46a](counter46a-stats.csv)
