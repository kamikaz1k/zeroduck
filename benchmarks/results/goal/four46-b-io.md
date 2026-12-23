### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| pairs-shuffled | DuckDB | 51.18 | 338.0 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-pilot | 61.04 | 414.1 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-four | 40.48 | 252.1 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-lean | 31.69 | 192.4 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 53.18 | 365.3 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 20.24 | 121.5 | 0.00 | 0 | 0/10 |
| pairs-runs | log-pilot | 9.57 | 49.7 | 0.00 | 0 | 0/10 |
| pairs-runs | group-four | 8.89 | 49.8 | 0.00 | 0 | 0/10 |
| pairs-runs | group-lean | 9.77 | 51.7 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 9.45 | 54.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 249.09 | 1711.6 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-pilot | 527.02 | 3866.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | group-four | 863.98 | 6472.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | group-lean | 439.37 | 3175.0 | 0.00 | 0 | 0/10 |
| pairs-taxi | v45 | 491.83 | 3360.6 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 57.03 | 338.2 | 0.00 | 0 | 0/10 |
| pairs-engine | log-pilot | 32.56 | 178.8 | 0.00 | 0 | 0/10 |
| pairs-engine | group-four | 36.15 | 196.3 | 0.00 | 0 | 0/10 |
| pairs-engine | group-lean | 39.55 | 231.4 | 0.00 | 0 | 0/10 |
| pairs-engine | v45 | 37.40 | 204.5 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 63.04 | 348.4 | 0.00 | 0 | 0/10 |
| pairs-counter | log-pilot | 32.72 | 197.6 | 0.00 | 0 | 0/10 |
| pairs-counter | group-four | 26.62 | 130.2 | 0.00 | 0 | 0/10 |
| pairs-counter | group-lean | 24.44 | 135.1 | 0.00 | 0 | 0/10 |
| pairs-counter | v45 | 28.72 | 155.6 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 31.42 | 182.9 | 0.00 | 0 | 0/10 |
| pairs-regions | log-pilot | 36.89 | 217.5 | 0.00 | 0 | 0/10 |
| pairs-regions | group-four | 40.77 | 195.3 | 0.00 | 0 | 0/10 |
| pairs-regions | group-lean | 31.64 | 160.0 | 0.00 | 0 | 0/10 |
| pairs-regions | v45 | 75.58 | 472.9 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 46.69 | 272.8 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-pilot | 35.66 | 187.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | group-four | 34.99 | 182.1 | 0.00 | 0 | 0/10 |
| pairs-refresh | group-lean | 37.54 | 214.9 | 0.00 | 0 | 0/10 |
| pairs-refresh | v45 | 38.92 | 225.0 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 38.96 | 245.9 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-pilot | 33.23 | 167.6 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-four | 31.48 | 155.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-lean | 29.35 | 151.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 32.40 | 172.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 769.18 | 5865.0 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-pilot | 738.42 | 5488.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | group-four | 553.51 | 4055.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | group-lean | 376.13 | 2669.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 400.20 | 2839.4 | 0.00 | 0 | 0/10 |

[four46-b](four46-b-stats.csv)
