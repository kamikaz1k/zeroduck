### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 432.65 | 3348.1 | 0.00 | 0 | 0/5 |
| report-Q9-100 | log-hint16 | 239.72 | 1562.7 | 0.00 | 0 | 0/5 |
| report-Q9-100 | log-hint64 | 209.29 | 1367.6 | 0.00 | 0 | 0/5 |
| report-Q9-100 | log-hint256 | 209.18 | 1370.1 | 0.00 | 0 | 0/5 |
| report-Q9-100 | tag-eight | 236.93 | 1620.1 | 0.00 | 0 | 0/5 |
| report-Q11-100 | DuckDB | 114.97 | 869.3 | 0.00 | 0 | 0/5 |
| report-Q11-100 | log-hint16 | 65.75 | 413.4 | 0.00 | 0 | 0/5 |
| report-Q11-100 | log-hint64 | 59.81 | 378.2 | 0.00 | 0 | 0/5 |
| report-Q11-100 | log-hint256 | 53.75 | 374.2 | 0.00 | 0 | 0/5 |
| report-Q11-100 | tag-eight | 52.25 | 380.8 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 949.95 | 7326.9 | 9.31 | 0 | 5/5 |
| report-Q14-100 | log-hint16 | 395.49 | 2802.2 | 0.00 | 0 | 2/5 |
| report-Q14-100 | log-hint64 | 418.75 | 3039.2 | 0.00 | 0 | 1/5 |
| report-Q14-100 | log-hint256 | 389.75 | 2795.7 | 0.00 | 0 | 1/5 |
| report-Q14-100 | tag-eight | 387.04 | 2794.1 | 0.00 | 0 | 1/5 |
| report-Q9-8 | DuckDB | 35.31 | 215.9 | 0.00 | 0 | 0/5 |
| report-Q9-8 | log-hint16 | 30.35 | 146.0 | 0.00 | 0 | 0/5 |
| report-Q9-8 | log-hint64 | 27.74 | 137.9 | 0.00 | 0 | 0/5 |
| report-Q9-8 | log-hint256 | 28.79 | 142.6 | 0.00 | 0 | 0/5 |
| report-Q9-8 | tag-eight | 29.92 | 149.4 | 0.00 | 0 | 0/5 |
| report-Q11-8 | DuckDB | 15.73 | 82.1 | 0.00 | 0 | 0/5 |
| report-Q11-8 | log-hint16 | 11.26 | 55.7 | 0.00 | 0 | 0/5 |
| report-Q11-8 | log-hint64 | 10.70 | 52.3 | 0.00 | 0 | 0/5 |
| report-Q11-8 | log-hint256 | 16.23 | 74.3 | 0.00 | 0 | 0/5 |
| report-Q11-8 | tag-eight | 13.95 | 59.6 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 82.13 | 526.2 | 0.00 | 0 | 0/5 |
| report-Q14-8 | log-hint16 | 54.67 | 262.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | log-hint64 | 52.96 | 285.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | log-hint256 | 52.14 | 276.1 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-eight | 51.97 | 289.8 | 0.00 | 0 | 0/5 |
| pairs-runs | DuckDB | 35.44 | 193.8 | 0.00 | 0 | 0/5 |
| pairs-runs | log-hint16 | 10.70 | 62.6 | 0.00 | 0 | 0/5 |
| pairs-runs | log-hint64 | 16.71 | 88.3 | 0.00 | 0 | 0/5 |
| pairs-runs | log-hint256 | 15.21 | 86.3 | 0.00 | 0 | 0/5 |
| pairs-runs | tag-eight | 16.96 | 88.8 | 0.00 | 0 | 0/5 |
| pairs-shuffled | DuckDB | 50.89 | 360.6 | 0.00 | 0 | 0/5 |
| pairs-shuffled | log-hint16 | 28.08 | 151.1 | 0.00 | 0 | 0/5 |
| pairs-shuffled | log-hint64 | 28.43 | 157.6 | 0.00 | 0 | 0/5 |
| pairs-shuffled | log-hint256 | 28.41 | 170.1 | 0.00 | 0 | 0/5 |
| pairs-shuffled | tag-eight | 31.22 | 178.8 | 0.00 | 0 | 0/5 |
| pairs-taxi | DuckDB | 103.43 | 783.2 | 0.00 | 0 | 0/5 |
| pairs-taxi | log-hint16 | 175.90 | 1066.0 | 0.00 | 0 | 0/5 |
| pairs-taxi | log-hint64 | 172.18 | 1039.0 | 0.00 | 0 | 0/5 |
| pairs-taxi | log-hint256 | 162.73 | 953.8 | 0.00 | 0 | 0/5 |
| pairs-taxi | tag-eight | 192.08 | 1218.5 | 0.00 | 0 | 0/5 |
| pairs-quantity | DuckDB | 546.45 | 4302.4 | 0.00 | 0 | 0/5 |
| pairs-quantity | log-hint16 | 562.97 | 4126.2 | 0.00 | 0 | 0/5 |
| pairs-quantity | log-hint64 | 529.35 | 3829.1 | 0.00 | 0 | 0/5 |
| pairs-quantity | log-hint256 | 515.74 | 3772.6 | 0.00 | 0 | 0/5 |
| pairs-quantity | tag-eight | 599.20 | 4419.4 | 0.00 | 0 | 0/5 |
| pairs-regions | DuckDB | 22.53 | 149.4 | 0.00 | 0 | 0/5 |
| pairs-regions | log-hint16 | 23.93 | 114.7 | 0.00 | 0 | 0/5 |
| pairs-regions | log-hint64 | 26.17 | 121.9 | 0.00 | 0 | 0/5 |
| pairs-regions | log-hint256 | 38.33 | 208.9 | 0.00 | 0 | 0/5 |
| pairs-regions | tag-eight | 29.46 | 146.8 | 0.00 | 0 | 0/5 |
| pairs-engine | DuckDB | 38.32 | 250.7 | 0.00 | 0 | 1/5 |
| pairs-engine | log-hint16 | 22.99 | 129.2 | 0.00 | 0 | 0/5 |
| pairs-engine | log-hint64 | 21.50 | 118.0 | 0.00 | 0 | 0/5 |
| pairs-engine | log-hint256 | 23.81 | 124.3 | 0.00 | 0 | 0/5 |
| pairs-engine | tag-eight | 20.71 | 116.3 | 0.00 | 0 | 0/5 |
| pairs-counter | DuckDB | 40.42 | 240.8 | 0.00 | 0 | 0/5 |
| pairs-counter | log-hint16 | 24.05 | 106.5 | 0.00 | 0 | 0/5 |
| pairs-counter | log-hint64 | 19.84 | 98.6 | 0.00 | 0 | 0/5 |
| pairs-counter | log-hint256 | 19.27 | 102.9 | 0.00 | 0 | 0/5 |
| pairs-counter | tag-eight | 20.57 | 121.2 | 0.00 | 0 | 0/5 |
| pairs-refresh | DuckDB | 36.31 | 212.4 | 0.00 | 0 | 0/5 |
| pairs-refresh | log-hint16 | 30.39 | 145.9 | 0.00 | 0 | 0/5 |
| pairs-refresh | log-hint64 | 27.30 | 149.3 | 0.00 | 0 | 0/5 |
| pairs-refresh | log-hint256 | 27.39 | 146.5 | 0.00 | 0 | 0/5 |
| pairs-refresh | tag-eight | 25.79 | 143.4 | 0.00 | 0 | 0/5 |
| distinct-wide | DuckDB | 18.43 | 112.0 | 0.00 | 0 | 2/5 |
| distinct-wide | log-hint16 | 8.99 | 47.6 | 0.00 | 0 | 0/5 |
| distinct-wide | log-hint64 | 9.69 | 49.0 | 0.00 | 0 | 0/5 |
| distinct-wide | log-hint256 | 12.01 | 59.4 | 0.00 | 0 | 0/5 |
| distinct-wide | tag-eight | 8.36 | 50.2 | 0.00 | 0 | 0/5 |
| distinct-sparse | DuckDB | 6.41 | 32.4 | 0.00 | 0 | 1/5 |
| distinct-sparse | log-hint16 | 5.95 | 33.5 | 0.00 | 0 | 0/5 |
| distinct-sparse | log-hint64 | 5.63 | 32.3 | 0.00 | 0 | 0/5 |
| distinct-sparse | log-hint256 | 5.50 | 33.0 | 0.00 | 0 | 0/5 |
| distinct-sparse | tag-eight | 5.54 | 31.6 | 0.00 | 0 | 0/5 |
| distinct-hot | DuckDB | 18.32 | 112.5 | 0.00 | 0 | 0/5 |
| distinct-hot | log-hint16 | 9.16 | 50.8 | 0.00 | 0 | 0/5 |
| distinct-hot | log-hint64 | 10.59 | 54.0 | 0.00 | 0 | 0/5 |
| distinct-hot | log-hint256 | 11.65 | 56.2 | 0.00 | 0 | 0/5 |
| distinct-hot | tag-eight | 8.92 | 51.0 | 0.00 | 0 | 0/5 |
| users8 | DuckDB | 23.05 | 140.1 | 0.00 | 0 | 0/5 |
| users8 | log-hint16 | 9.31 | 48.8 | 0.00 | 0 | 0/5 |
| users8 | log-hint64 | 9.33 | 49.7 | 0.00 | 0 | 0/5 |
| users8 | log-hint256 | 9.01 | 51.0 | 0.00 | 0 | 0/5 |
| users8 | tag-eight | 9.24 | 50.9 | 0.00 | 0 | 0/5 |

[hint47-a](hint47-a-stats.csv)
