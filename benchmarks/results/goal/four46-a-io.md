### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 507.73 | 3860.7 | 0.00 | 0 | 0/10 |
| report-Q9-100 | group-lean | 394.43 | 2739.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | group-four | 292.84 | 2008.9 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-pilot | 290.86 | 2034.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 385.77 | 2750.7 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 47.13 | 287.1 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-lean | 35.60 | 174.0 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-four | 34.10 | 167.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-pilot | 38.46 | 187.2 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 33.31 | 174.3 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 42.41 | 255.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | group-lean | 32.34 | 171.8 | 0.00 | 0 | 0/10 |
| pairs-refresh | group-four | 32.58 | 173.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-pilot | 29.60 | 161.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | v45 | 36.90 | 217.6 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 20.32 | 126.9 | 0.00 | 0 | 0/10 |
| pairs-regions | group-lean | 23.88 | 119.0 | 0.00 | 0 | 0/10 |
| pairs-regions | group-four | 23.00 | 114.6 | 0.00 | 0 | 0/10 |
| pairs-regions | log-pilot | 22.15 | 118.2 | 0.00 | 0 | 0/10 |
| pairs-regions | v45 | 24.51 | 128.9 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 40.06 | 231.9 | 0.00 | 0 | 0/10 |
| pairs-counter | group-lean | 20.26 | 105.6 | 0.00 | 0 | 0/10 |
| pairs-counter | group-four | 20.80 | 107.2 | 0.00 | 0 | 0/10 |
| pairs-counter | log-pilot | 24.41 | 130.5 | 0.00 | 0 | 0/10 |
| pairs-counter | v45 | 21.66 | 116.8 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 47.72 | 299.2 | 0.00 | 0 | 0/10 |
| pairs-engine | group-lean | 29.19 | 156.3 | 0.00 | 0 | 0/10 |
| pairs-engine | group-four | 26.39 | 148.2 | 0.00 | 0 | 0/10 |
| pairs-engine | log-pilot | 26.36 | 155.1 | 0.00 | 0 | 0/10 |
| pairs-engine | v45 | 27.32 | 155.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 155.94 | 1163.0 | 0.00 | 0 | 0/10 |
| pairs-taxi | group-lean | 250.80 | 1597.6 | 0.00 | 0 | 0/10 |
| pairs-taxi | group-four | 241.63 | 1540.8 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-pilot | 186.72 | 1271.9 | 0.00 | 0 | 0/10 |
| pairs-taxi | v45 | 232.65 | 1537.6 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 18.02 | 119.3 | 0.00 | 0 | 0/10 |
| pairs-runs | group-lean | 8.03 | 47.1 | 0.00 | 0 | 0/10 |
| pairs-runs | group-four | 7.92 | 45.3 | 0.00 | 0 | 0/10 |
| pairs-runs | log-pilot | 7.95 | 46.7 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 8.12 | 45.5 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 32.38 | 226.6 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-lean | 25.76 | 152.5 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-four | 25.32 | 145.3 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-pilot | 25.94 | 160.7 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 24.99 | 146.7 | 0.00 | 0 | 0/10 |

[four46-a](four46-a-stats.csv)
