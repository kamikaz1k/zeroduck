### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| composite-one | DuckDB | 21.44 | 125.7 | 0.00 | 0 | 0/9 |
| composite-one | gate-both | 23.76 | 149.8 | 0.00 | 0 | 0/9 |
| composite-one | v45 | 23.19 | 147.8 | 0.00 | 0 | 0/9 |
| composite-wide | DuckDB | 16.68 | 109.9 | 0.00 | 0 | 0/9 |
| composite-wide | gate-both | 29.05 | 165.1 | 0.00 | 0 | 0/9 |
| composite-wide | v45 | 30.74 | 174.6 | 0.00 | 0 | 0/9 |
| composite-sparse | DuckDB | 5.81 | 27.8 | 0.00 | 0 | 0/9 |
| composite-sparse | gate-both | 5.23 | 30.1 | 0.00 | 0 | 0/9 |
| composite-sparse | v45 | 5.96 | 33.4 | 0.00 | 0 | 0/9 |
| composite-hot | DuckDB | 7.18 | 37.0 | 0.00 | 0 | 0/9 |
| composite-hot | gate-both | 5.48 | 36.6 | 0.00 | 0 | 0/9 |
| composite-hot | v45 | 5.70 | 38.3 | 0.00 | 0 | 0/9 |
| distinct-one | DuckDB | 25.86 | 175.1 | 0.00 | 0 | 0/9 |
| distinct-one | gate-both | 22.62 | 139.5 | 0.00 | 0 | 0/9 |
| distinct-one | v45 | 22.41 | 141.8 | 0.00 | 0 | 0/9 |
| distinct-wide | DuckDB | 18.02 | 112.1 | 0.00 | 0 | 0/9 |
| distinct-wide | gate-both | 16.24 | 108.0 | 0.00 | 0 | 0/9 |
| distinct-wide | v45 | 13.39 | 86.3 | 0.00 | 0 | 0/9 |
| distinct-sparse | DuckDB | 6.20 | 32.2 | 0.00 | 0 | 0/9 |
| distinct-sparse | gate-both | 6.23 | 33.9 | 0.00 | 0 | 0/9 |
| distinct-sparse | v45 | 6.87 | 37.0 | 0.00 | 0 | 0/9 |
| distinct-hot | DuckDB | 18.08 | 117.2 | 0.00 | 0 | 0/9 |
| distinct-hot | gate-both | 9.62 | 57.3 | 0.00 | 0 | 0/9 |
| distinct-hot | v45 | 9.74 | 58.6 | 0.00 | 0 | 0/9 |
| report-Q11-8 | DuckDB | 12.43 | 66.1 | 0.00 | 0 | 0/9 |
| report-Q11-8 | gate-both | 9.87 | 48.7 | 0.00 | 0 | 0/9 |
| report-Q11-8 | v45 | 9.76 | 49.1 | 0.00 | 0 | 0/9 |
| report-Q14-8 | DuckDB | 77.81 | 498.6 | 0.00 | 0 | 0/9 |
| report-Q14-8 | gate-both | 52.98 | 279.6 | 0.00 | 0 | 0/9 |
| report-Q14-8 | v45 | 53.62 | 281.5 | 0.00 | 0 | 0/9 |
| report-Q15-8 | DuckDB | 56.10 | 367.0 | 0.00 | 0 | 0/9 |
| report-Q15-8 | gate-both | 51.77 | 264.0 | 0.00 | 0 | 0/9 |
| report-Q15-8 | v45 | 54.49 | 280.3 | 0.00 | 0 | 0/9 |
| report-Q11-100 | DuckDB | 116.81 | 882.8 | 0.00 | 0 | 0/9 |
| report-Q11-100 | gate-both | 63.23 | 462.3 | 0.00 | 0 | 0/9 |
| report-Q11-100 | v45 | 61.36 | 453.8 | 0.00 | 0 | 0/9 |
| report-Q14-100 | DuckDB | 785.75 | 6121.6 | 0.23 | 0 | 6/9 |
| report-Q14-100 | gate-both | 438.63 | 3040.4 | 0.00 | 0 | 0/9 |
| report-Q14-100 | v45 | 432.44 | 2934.2 | 0.00 | 0 | 0/9 |
| report-Q15-100 | DuckDB | 609.24 | 4717.7 | 0.00 | 0 | 0/9 |
| report-Q15-100 | gate-both | 440.57 | 3063.0 | 0.00 | 0 | 0/9 |
| report-Q15-100 | v45 | 524.61 | 3680.6 | 0.00 | 0 | 3/9 |

[both46a](both46a-stats.csv)
