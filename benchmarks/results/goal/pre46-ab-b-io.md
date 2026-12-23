### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-one | DuckDB | 35.21 | 231.7 | 0.00 | 0 | 0/8 |
| distinct-one | span-prelog | 27.70 | 167.6 | 0.00 | 0 | 0/8 |
| distinct-one | span-recent | 26.92 | 158.4 | 0.00 | 0 | 0/8 |
| distinct-one | span-int | 26.75 | 169.9 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 32.57 | 192.7 | 0.00 | 0 | 0/8 |
| distinct-hot | span-prelog | 12.37 | 71.3 | 0.00 | 0 | 0/8 |
| distinct-hot | span-recent | 12.60 | 73.0 | 0.00 | 0 | 0/8 |
| distinct-hot | span-int | 17.40 | 94.3 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 15.91 | 82.4 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-prelog | 22.31 | 150.1 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-recent | 18.45 | 100.1 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-int | 15.61 | 89.0 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 51.91 | 344.2 | 0.00 | 0 | 0/8 |
| distinct-wide | span-prelog | 28.36 | 144.2 | 0.00 | 0 | 0/8 |
| distinct-wide | span-recent | 30.10 | 194.0 | 0.00 | 0 | 0/8 |
| distinct-wide | span-int | 29.24 | 183.8 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 34.70 | 172.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-prelog | 27.57 | 136.6 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-recent | 28.21 | 132.1 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-int | 25.06 | 136.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 215.57 | 1463.9 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-prelog | 127.24 | 711.0 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-recent | 153.31 | 846.6 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-int | 149.81 | 833.4 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 91.52 | 588.4 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-prelog | 67.64 | 339.9 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-recent | 57.27 | 302.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-int | 65.97 | 306.0 | 0.00 | 0 | 0/8 |
| pairs-taxi | DuckDB | 159.83 | 1190.9 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-prelog | 248.22 | 1686.4 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-recent | 120.78 | 820.6 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-int | 224.09 | 1462.1 | 0.00 | 0 | 0/8 |
| pairs-engine | DuckDB | 43.28 | 274.7 | 0.00 | 0 | 0/8 |
| pairs-engine | span-prelog | 30.63 | 170.3 | 0.00 | 0 | 0/8 |
| pairs-engine | span-recent | 24.19 | 142.1 | 0.00 | 0 | 0/8 |
| pairs-engine | span-int | 28.36 | 154.4 | 0.00 | 0 | 0/8 |
| pairs-regions | DuckDB | 27.76 | 161.1 | 0.00 | 0 | 0/8 |
| pairs-regions | span-prelog | 36.02 | 195.0 | 0.00 | 0 | 0/8 |
| pairs-regions | span-recent | 27.42 | 136.3 | 0.00 | 0 | 0/8 |
| pairs-regions | span-int | 30.24 | 154.8 | 0.00 | 0 | 0/8 |
| pairs-refresh | DuckDB | 56.04 | 340.4 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-prelog | 34.26 | 186.0 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-recent | 23.47 | 132.7 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-int | 30.54 | 166.2 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 35.13 | 245.3 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-prelog | 25.33 | 153.1 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-recent | 23.81 | 147.5 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-int | 25.82 | 136.5 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 17.05 | 112.4 | 0.00 | 0 | 0/8 |
| pairs-runs | span-prelog | 8.00 | 42.7 | 0.00 | 0 | 0/8 |
| pairs-runs | span-recent | 7.78 | 42.7 | 0.00 | 0 | 0/8 |
| pairs-runs | span-int | 7.53 | 41.5 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 140.82 | 1047.0 | 0.00 | 0 | 0/8 |
| report-Q11-100 | span-prelog | 65.40 | 419.2 | 0.00 | 0 | 0/8 |
| report-Q11-100 | span-recent | 61.04 | 431.7 | 0.00 | 0 | 0/8 |
| report-Q11-100 | span-int | 64.67 | 461.7 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 1496.53 | 11574.6 | 11.18 | 0 | 7/8 |
| report-Q14-100 | span-prelog | 794.37 | 5903.3 | 0.00 | 0 | 0/8 |
| report-Q14-100 | span-recent | 834.36 | 6263.9 | 0.00 | 0 | 0/8 |
| report-Q14-100 | span-int | 711.72 | 5281.2 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 646.02 | 4956.3 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-prelog | 295.37 | 2039.7 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-recent | 287.95 | 1948.3 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-int | 274.78 | 1882.9 | 0.00 | 0 | 0/8 |

[pre46-ab-b](pre46-ab-b-stats.csv)
