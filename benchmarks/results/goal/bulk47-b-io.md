### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q14-8 | DuckDB | 89.80 | 613.6 | 0.00 | 0 | 0/6 |
| report-Q14-8 | log-bulk | 62.77 | 333.3 | 0.00 | 0 | 0/6 |
| report-Q14-8 | log-tight | 65.53 | 350.3 | 0.00 | 0 | 0/6 |
| report-Q11-8 | DuckDB | 13.02 | 66.1 | 0.00 | 0 | 0/6 |
| report-Q11-8 | log-bulk | 10.36 | 51.4 | 0.00 | 0 | 0/6 |
| report-Q11-8 | log-tight | 9.96 | 48.2 | 0.00 | 0 | 0/6 |
| report-Q9-8 | DuckDB | 36.05 | 208.4 | 0.00 | 0 | 0/6 |
| report-Q9-8 | log-bulk | 26.87 | 139.9 | 0.00 | 0 | 0/6 |
| report-Q9-8 | log-tight | 25.58 | 126.6 | 0.00 | 0 | 0/6 |
| distinct-hot | DuckDB | 17.41 | 110.9 | 0.00 | 0 | 1/6 |
| distinct-hot | log-bulk | 9.58 | 54.7 | 0.00 | 0 | 0/6 |
| distinct-hot | log-tight | 8.92 | 52.8 | 0.00 | 0 | 0/6 |
| distinct-wide | DuckDB | 17.45 | 108.1 | 0.00 | 0 | 1/6 |
| distinct-wide | log-bulk | 9.38 | 53.1 | 0.00 | 0 | 0/6 |
| distinct-wide | log-tight | 9.44 | 55.6 | 0.00 | 0 | 0/6 |
| pairs-refresh | DuckDB | 37.04 | 226.1 | 0.00 | 0 | 0/6 |
| pairs-refresh | log-bulk | 26.68 | 152.5 | 0.00 | 0 | 0/6 |
| pairs-refresh | log-tight | 26.44 | 148.4 | 0.00 | 0 | 0/6 |
| pairs-regions | DuckDB | 26.42 | 172.1 | 0.00 | 0 | 0/6 |
| pairs-regions | log-bulk | 33.00 | 157.4 | 0.00 | 0 | 0/6 |
| pairs-regions | log-tight | 27.32 | 122.3 | 0.00 | 0 | 0/6 |
| pairs-shuffled | DuckDB | 28.09 | 199.9 | 0.00 | 0 | 0/6 |
| pairs-shuffled | log-bulk | 24.03 | 148.7 | 0.00 | 0 | 0/6 |
| pairs-shuffled | log-tight | 20.74 | 124.8 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 1081.66 | 8405.0 | 18.18 | 0 | 4/6 |
| report-Q14-100 | log-bulk | 507.62 | 3697.6 | 0.00 | 0 | 0/6 |
| report-Q14-100 | log-tight | 426.97 | 3089.2 | 0.00 | 0 | 0/6 |
| report-Q11-100 | DuckDB | 124.73 | 905.7 | 0.00 | 0 | 0/6 |
| report-Q11-100 | log-bulk | 59.46 | 394.3 | 0.00 | 0 | 0/6 |
| report-Q11-100 | log-tight | 54.98 | 399.2 | 0.00 | 0 | 0/6 |
| report-Q9-100 | DuckDB | 562.51 | 4383.8 | 0.00 | 0 | 0/6 |
| report-Q9-100 | log-bulk | 310.79 | 2162.5 | 0.00 | 0 | 0/6 |
| report-Q9-100 | log-tight | 251.49 | 1641.2 | 0.00 | 0 | 0/6 |

[bulk47-b](bulk47-b-stats.csv)
