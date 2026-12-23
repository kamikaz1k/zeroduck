### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Hits regions | DuckDB | 8.20 | 51.9 | 0.00 | 0 | 0/10 |
| Hits regions | id-high | 3.94 | 27.3 | 0.00 | 0 | 0/10 |
| Hits regions | id-fill | 3.91 | 26.9 | 0.00 | 0 | 0/10 |
| Hits regions | group-mask | 3.94 | 27.1 | 0.00 | 0 | 0/10 |
| Hits regions | v45 | 3.92 | 27.1 | 0.00 | 0 | 0/10 |
| Q8 grouped count | DuckDB | 29.65 | 198.4 | 0.00 | 0 | 0/10 |
| Q8 grouped count | id-high | 3.15 | 21.0 | 0.00 | 0 | 0/10 |
| Q8 grouped count | id-fill | 3.28 | 21.3 | 0.00 | 0 | 0/10 |
| Q8 grouped count | group-mask | 3.29 | 21.9 | 0.00 | 0 | 0/10 |
| Q8 grouped count | v45 | 3.15 | 21.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | DuckDB | 56.44 | 220.8 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | id-high | 25.98 | 116.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | id-fill | 26.33 | 120.0 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | group-mask | 25.61 | 115.9 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | v45 | 26.16 | 119.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 32.77 | 136.2 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | id-high | 12.67 | 56.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | id-fill | 12.67 | 56.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | group-mask | 12.57 | 56.1 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | v45 | 12.71 | 56.1 | 0.00 | 0 | 0/10 |
| Q5 distinct users | DuckDB | 295.32 | 2269.3 | 0.00 | 0 | 0/10 |
| Q5 distinct users | id-high | 104.22 | 708.3 | 0.00 | 0 | 0/10 |
| Q5 distinct users | id-fill | 99.72 | 691.5 | 0.00 | 0 | 0/10 |
| Q5 distinct users | group-mask | 99.51 | 685.9 | 0.00 | 0 | 0/10 |
| Q5 distinct users | v45 | 104.02 | 718.8 | 0.00 | 0 | 0/10 |
| report-Q11-100 | DuckDB | 162.04 | 1225.6 | 0.00 | 0 | 1/10 |
| report-Q11-100 | id-high | 63.39 | 449.6 | 0.00 | 0 | 0/10 |
| report-Q11-100 | id-fill | 66.71 | 488.6 | 0.00 | 0 | 0/10 |
| report-Q11-100 | group-mask | 69.27 | 506.0 | 0.00 | 0 | 0/10 |
| report-Q11-100 | v45 | 67.02 | 489.0 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 410.91 | 3174.7 | 0.00 | 0 | 0/10 |
| report-Q9-100 | id-high | 232.86 | 1544.9 | 0.00 | 0 | 0/10 |
| report-Q9-100 | id-fill | 250.32 | 1696.3 | 0.00 | 0 | 0/10 |
| report-Q9-100 | group-mask | 238.02 | 1635.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 251.84 | 1718.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 12.50 | 65.8 | 0.00 | 0 | 0/10 |
| report-Q11-8 | id-high | 9.27 | 46.9 | 0.00 | 0 | 0/10 |
| report-Q11-8 | id-fill | 9.46 | 49.1 | 0.00 | 0 | 0/10 |
| report-Q11-8 | group-mask | 9.64 | 49.3 | 0.00 | 0 | 0/10 |
| report-Q11-8 | v45 | 9.80 | 49.9 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 34.36 | 209.4 | 0.00 | 0 | 0/10 |
| report-Q9-8 | id-high | 27.75 | 143.0 | 0.00 | 0 | 0/10 |
| report-Q9-8 | id-fill | 27.73 | 141.3 | 0.00 | 0 | 0/10 |
| report-Q9-8 | group-mask | 27.68 | 142.4 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 27.98 | 142.1 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 73.97 | 499.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | id-high | 52.23 | 262.0 | 0.00 | 0 | 0/10 |
| report-Q14-8 | id-fill | 54.30 | 284.2 | 0.00 | 0 | 0/10 |
| report-Q14-8 | group-mask | 52.49 | 278.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 52.17 | 272.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 63.23 | 425.1 | 0.00 | 0 | 0/10 |
| report-Q15-8 | id-high | 57.71 | 289.8 | 0.00 | 0 | 0/10 |
| report-Q15-8 | id-fill | 59.72 | 296.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | group-mask | 58.36 | 315.9 | 0.00 | 0 | 0/10 |
| report-Q15-8 | v45 | 57.85 | 296.3 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 29.47 | 204.6 | 0.00 | 0 | 0/10 |
| pairs-shuffled | id-high | 22.33 | 126.9 | 0.00 | 0 | 0/10 |
| pairs-shuffled | id-fill | 22.27 | 127.4 | 0.00 | 0 | 0/10 |
| pairs-shuffled | group-mask | 21.26 | 122.6 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 22.79 | 133.3 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 16.58 | 104.6 | 0.00 | 0 | 0/10 |
| pairs-runs | id-high | 7.69 | 42.1 | 0.00 | 0 | 0/10 |
| pairs-runs | id-fill | 7.51 | 41.6 | 0.00 | 0 | 0/10 |
| pairs-runs | group-mask | 7.65 | 42.4 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 7.76 | 43.1 | 0.00 | 0 | 0/10 |
| distinct-one | DuckDB | 26.48 | 182.0 | 0.00 | 0 | 1/10 |
| distinct-one | id-high | 22.70 | 143.1 | 0.00 | 0 | 0/10 |
| distinct-one | id-fill | 22.89 | 143.5 | 0.00 | 0 | 0/10 |
| distinct-one | group-mask | 23.94 | 148.4 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 23.57 | 142.1 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 17.39 | 111.6 | 0.00 | 0 | 1/10 |
| distinct-hot | id-high | 9.82 | 56.2 | 0.00 | 0 | 0/10 |
| distinct-hot | id-fill | 9.32 | 54.3 | 0.00 | 0 | 0/10 |
| distinct-hot | group-mask | 9.62 | 56.9 | 0.00 | 0 | 0/10 |
| distinct-hot | v45 | 9.57 | 54.5 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 17.89 | 110.8 | 0.00 | 0 | 1/10 |
| distinct-wide | id-high | 13.55 | 86.0 | 0.00 | 0 | 0/10 |
| distinct-wide | id-fill | 15.42 | 99.1 | 0.00 | 0 | 0/10 |
| distinct-wide | group-mask | 14.27 | 90.7 | 0.00 | 0 | 0/10 |
| distinct-wide | v45 | 13.46 | 86.9 | 0.00 | 0 | 0/10 |
| distinct-sparse | DuckDB | 6.08 | 30.9 | 0.00 | 0 | 3/10 |
| distinct-sparse | id-high | 6.31 | 35.1 | 0.00 | 0 | 0/10 |
| distinct-sparse | id-fill | 6.33 | 35.7 | 0.00 | 0 | 0/10 |
| distinct-sparse | group-mask | 6.24 | 35.9 | 0.00 | 0 | 0/10 |
| distinct-sparse | v45 | 6.11 | 35.2 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 793.70 | 6126.5 | 8.08 | 0 | 9/10 |
| report-Q14-100 | id-high | 445.98 | 3032.4 | 0.00 | 0 | 1/10 |
| report-Q14-100 | id-fill | 454.80 | 3044.6 | 0.00 | 0 | 2/10 |
| report-Q14-100 | group-mask | 512.46 | 3521.5 | 0.00 | 0 | 2/10 |
| report-Q14-100 | v45 | 516.20 | 3523.0 | 0.00 | 0 | 3/10 |

[ids46](ids46-stats.csv)
