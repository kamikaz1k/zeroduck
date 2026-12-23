### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 524.49 | 4054.8 | 0.00 | 0 | 0/6 |
| report-Q9-100 | log-bulk | 215.67 | 1461.9 | 0.00 | 0 | 0/6 |
| report-Q9-100 | log-tight | 240.75 | 1622.6 | 0.00 | 0 | 0/6 |
| report-Q11-100 | DuckDB | 131.62 | 988.4 | 0.00 | 0 | 1/6 |
| report-Q11-100 | log-bulk | 58.49 | 422.7 | 0.00 | 0 | 0/6 |
| report-Q11-100 | log-tight | 58.28 | 406.3 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 818.81 | 6300.6 | 44.91 | 0 | 3/6 |
| report-Q14-100 | log-bulk | 494.92 | 3681.8 | 0.00 | 0 | 0/6 |
| report-Q14-100 | log-tight | 544.74 | 4030.8 | 0.00 | 0 | 0/6 |
| pairs-shuffled | DuckDB | 31.26 | 221.7 | 0.00 | 0 | 0/6 |
| pairs-shuffled | log-bulk | 22.01 | 129.5 | 0.00 | 0 | 0/6 |
| pairs-shuffled | log-tight | 25.79 | 161.1 | 0.00 | 0 | 0/6 |
| pairs-regions | DuckDB | 16.32 | 108.8 | 0.00 | 0 | 0/6 |
| pairs-regions | log-bulk | 21.69 | 102.1 | 0.00 | 0 | 0/6 |
| pairs-regions | log-tight | 20.73 | 96.5 | 0.00 | 0 | 0/6 |
| pairs-refresh | DuckDB | 37.20 | 219.7 | 0.00 | 0 | 0/6 |
| pairs-refresh | log-bulk | 26.65 | 149.3 | 0.00 | 0 | 0/6 |
| pairs-refresh | log-tight | 24.89 | 138.8 | 0.00 | 0 | 0/6 |
| distinct-wide | DuckDB | 27.37 | 186.9 | 0.00 | 0 | 1/6 |
| distinct-wide | log-bulk | 15.17 | 98.6 | 0.00 | 0 | 0/6 |
| distinct-wide | log-tight | 16.28 | 99.4 | 0.00 | 0 | 0/6 |
| distinct-hot | DuckDB | 17.32 | 114.6 | 0.00 | 0 | 0/6 |
| distinct-hot | log-bulk | 9.38 | 54.4 | 0.00 | 0 | 0/6 |
| distinct-hot | log-tight | 9.04 | 53.7 | 0.00 | 0 | 0/6 |
| report-Q9-8 | DuckDB | 35.77 | 226.7 | 0.00 | 0 | 0/6 |
| report-Q9-8 | log-bulk | 29.30 | 145.3 | 0.00 | 0 | 0/6 |
| report-Q9-8 | log-tight | 26.77 | 134.6 | 0.00 | 0 | 0/6 |
| report-Q11-8 | DuckDB | 17.99 | 100.5 | 0.00 | 0 | 0/6 |
| report-Q11-8 | log-bulk | 13.37 | 66.1 | 0.00 | 0 | 0/6 |
| report-Q11-8 | log-tight | 13.62 | 66.8 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 75.78 | 512.4 | 0.00 | 0 | 0/6 |
| report-Q14-8 | log-bulk | 50.41 | 263.7 | 0.00 | 0 | 0/6 |
| report-Q14-8 | log-tight | 48.01 | 260.5 | 0.00 | 0 | 0/6 |

[bulk47-a](bulk47-a-stats.csv)
