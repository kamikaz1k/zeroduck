### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| users8 | DuckDB | 24.34 | 142.6 | 0.00 | 0 | 0/5 |
| users8 | log-hint256 | 9.48 | 49.5 | 0.00 | 0 | 0/5 |
| users8 | log-hint64 | 9.00 | 49.9 | 0.00 | 0 | 0/5 |
| users8 | log-hint16 | 9.82 | 53.0 | 0.00 | 0 | 0/5 |
| users8 | tag-eight | 9.29 | 51.1 | 0.00 | 0 | 0/5 |
| distinct-hot | DuckDB | 17.67 | 115.0 | 0.00 | 0 | 1/5 |
| distinct-hot | log-hint256 | 11.62 | 56.8 | 0.00 | 0 | 0/5 |
| distinct-hot | log-hint64 | 10.13 | 54.5 | 0.00 | 0 | 0/5 |
| distinct-hot | log-hint16 | 9.21 | 51.1 | 0.00 | 0 | 0/5 |
| distinct-hot | tag-eight | 9.36 | 53.5 | 0.00 | 0 | 0/5 |
| distinct-sparse | DuckDB | 6.28 | 31.5 | 0.00 | 0 | 1/5 |
| distinct-sparse | log-hint256 | 5.98 | 33.8 | 0.00 | 0 | 0/5 |
| distinct-sparse | log-hint64 | 5.69 | 31.2 | 0.00 | 0 | 0/5 |
| distinct-sparse | log-hint16 | 5.60 | 32.3 | 0.00 | 0 | 0/5 |
| distinct-sparse | tag-eight | 5.85 | 32.4 | 0.00 | 0 | 0/5 |
| distinct-wide | DuckDB | 20.20 | 140.0 | 0.00 | 0 | 0/5 |
| distinct-wide | log-hint256 | 17.19 | 94.4 | 0.00 | 0 | 0/5 |
| distinct-wide | log-hint64 | 17.14 | 102.7 | 0.00 | 0 | 0/5 |
| distinct-wide | log-hint16 | 17.35 | 107.6 | 0.00 | 0 | 0/5 |
| distinct-wide | tag-eight | 10.99 | 66.2 | 0.00 | 0 | 0/5 |
| pairs-refresh | DuckDB | 35.92 | 218.5 | 0.00 | 0 | 0/5 |
| pairs-refresh | log-hint256 | 26.72 | 144.6 | 0.00 | 0 | 0/5 |
| pairs-refresh | log-hint64 | 24.95 | 133.4 | 0.00 | 0 | 0/5 |
| pairs-refresh | log-hint16 | 24.70 | 132.0 | 0.00 | 0 | 0/5 |
| pairs-refresh | tag-eight | 24.09 | 135.8 | 0.00 | 0 | 0/5 |
| pairs-counter | DuckDB | 29.40 | 185.6 | 0.00 | 0 | 0/5 |
| pairs-counter | log-hint256 | 17.00 | 91.6 | 0.00 | 0 | 0/5 |
| pairs-counter | log-hint64 | 15.89 | 83.2 | 0.00 | 0 | 0/5 |
| pairs-counter | log-hint16 | 15.89 | 82.8 | 0.00 | 0 | 0/5 |
| pairs-counter | tag-eight | 15.50 | 83.1 | 0.00 | 0 | 0/5 |
| pairs-engine | DuckDB | 37.14 | 219.6 | 0.00 | 0 | 0/5 |
| pairs-engine | log-hint256 | 22.31 | 120.2 | 0.00 | 0 | 0/5 |
| pairs-engine | log-hint64 | 21.22 | 113.2 | 0.00 | 0 | 0/5 |
| pairs-engine | log-hint16 | 20.84 | 109.9 | 0.00 | 0 | 0/5 |
| pairs-engine | tag-eight | 19.39 | 111.0 | 0.00 | 0 | 0/5 |
| pairs-regions | DuckDB | 18.05 | 115.4 | 0.00 | 0 | 0/5 |
| pairs-regions | log-hint256 | 21.72 | 100.5 | 0.00 | 0 | 0/5 |
| pairs-regions | log-hint64 | 22.33 | 100.8 | 0.00 | 0 | 0/5 |
| pairs-regions | log-hint16 | 21.65 | 101.2 | 0.00 | 0 | 0/5 |
| pairs-regions | tag-eight | 21.02 | 98.4 | 0.00 | 0 | 0/5 |
| pairs-quantity | DuckDB | 521.16 | 4059.6 | 0.00 | 0 | 0/5 |
| pairs-quantity | log-hint256 | 545.90 | 3966.4 | 0.00 | 0 | 0/5 |
| pairs-quantity | log-hint64 | 526.23 | 3850.8 | 0.00 | 0 | 0/5 |
| pairs-quantity | log-hint16 | 516.89 | 3769.0 | 0.00 | 0 | 0/5 |
| pairs-quantity | tag-eight | 584.37 | 4320.9 | 0.00 | 0 | 0/5 |
| pairs-taxi | DuckDB | 101.39 | 772.2 | 0.00 | 0 | 0/5 |
| pairs-taxi | log-hint256 | 173.15 | 1024.4 | 0.00 | 0 | 0/5 |
| pairs-taxi | log-hint64 | 159.84 | 960.6 | 0.00 | 0 | 0/5 |
| pairs-taxi | log-hint16 | 169.45 | 1012.5 | 0.00 | 0 | 0/5 |
| pairs-taxi | tag-eight | 193.04 | 1219.7 | 0.00 | 0 | 0/5 |
| pairs-shuffled | DuckDB | 31.53 | 227.6 | 0.00 | 0 | 0/5 |
| pairs-shuffled | log-hint256 | 26.57 | 153.5 | 0.00 | 0 | 0/5 |
| pairs-shuffled | log-hint64 | 28.36 | 165.2 | 0.00 | 0 | 0/5 |
| pairs-shuffled | log-hint16 | 24.51 | 131.9 | 0.00 | 0 | 0/5 |
| pairs-shuffled | tag-eight | 23.28 | 138.6 | 0.00 | 0 | 0/5 |
| pairs-runs | DuckDB | 17.10 | 105.8 | 0.00 | 0 | 0/5 |
| pairs-runs | log-hint256 | 7.49 | 41.2 | 0.00 | 0 | 0/5 |
| pairs-runs | log-hint64 | 8.59 | 45.1 | 0.00 | 0 | 0/5 |
| pairs-runs | log-hint16 | 8.13 | 44.9 | 0.00 | 0 | 0/5 |
| pairs-runs | tag-eight | 7.93 | 44.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 71.76 | 484.1 | 0.00 | 0 | 0/5 |
| report-Q14-8 | log-hint256 | 47.21 | 240.5 | 0.00 | 0 | 0/5 |
| report-Q14-8 | log-hint64 | 49.38 | 246.5 | 0.00 | 0 | 0/5 |
| report-Q14-8 | log-hint16 | 50.61 | 259.9 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-eight | 47.31 | 251.8 | 0.00 | 0 | 0/5 |
| report-Q11-8 | DuckDB | 13.76 | 68.2 | 0.00 | 0 | 0/5 |
| report-Q11-8 | log-hint256 | 8.94 | 46.3 | 0.00 | 0 | 0/5 |
| report-Q11-8 | log-hint64 | 9.05 | 45.4 | 0.00 | 0 | 0/5 |
| report-Q11-8 | log-hint16 | 9.04 | 44.8 | 0.00 | 0 | 0/5 |
| report-Q11-8 | tag-eight | 9.01 | 46.0 | 0.00 | 0 | 0/5 |
| report-Q9-8 | DuckDB | 32.37 | 196.8 | 0.00 | 0 | 0/5 |
| report-Q9-8 | log-hint256 | 27.19 | 134.2 | 0.00 | 0 | 0/5 |
| report-Q9-8 | log-hint64 | 25.74 | 123.6 | 0.00 | 0 | 0/5 |
| report-Q9-8 | log-hint16 | 25.73 | 125.7 | 0.00 | 0 | 0/5 |
| report-Q9-8 | tag-eight | 24.76 | 127.0 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 1150.88 | 8814.1 | 2.57 | 0 | 5/5 |
| report-Q14-100 | log-hint256 | 502.33 | 3673.9 | 0.00 | 0 | 1/5 |
| report-Q14-100 | log-hint64 | 561.34 | 4070.8 | 0.00 | 0 | 2/5 |
| report-Q14-100 | log-hint16 | 436.12 | 3101.0 | 0.00 | 0 | 1/5 |
| report-Q14-100 | tag-eight | 497.70 | 3663.5 | 0.00 | 0 | 0/5 |
| report-Q11-100 | DuckDB | 117.84 | 866.2 | 0.00 | 0 | 0/5 |
| report-Q11-100 | log-hint256 | 59.94 | 388.1 | 0.00 | 0 | 0/5 |
| report-Q11-100 | log-hint64 | 58.09 | 398.0 | 0.00 | 0 | 0/5 |
| report-Q11-100 | log-hint16 | 58.49 | 402.0 | 0.00 | 0 | 0/5 |
| report-Q11-100 | tag-eight | 57.74 | 423.5 | 0.00 | 0 | 0/5 |
| report-Q9-100 | DuckDB | 403.80 | 3113.9 | 0.00 | 0 | 0/5 |
| report-Q9-100 | log-hint256 | 215.23 | 1412.2 | 0.00 | 0 | 0/5 |
| report-Q9-100 | log-hint64 | 212.50 | 1359.7 | 0.00 | 0 | 0/5 |
| report-Q9-100 | log-hint16 | 227.81 | 1454.4 | 0.00 | 0 | 0/5 |
| report-Q9-100 | tag-eight | 203.30 | 1375.6 | 0.00 | 0 | 0/5 |

[hint47-b](hint47-b-stats.csv)
