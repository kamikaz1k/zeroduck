### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-100 | DuckDB | 554.85 | 4221.7 | 0.00 | 0 | 0/9 |
| report-Q15-100 | gate-both | 426.33 | 2885.9 | 0.00 | 0 | 0/9 |
| report-Q15-100 | v45 | 506.92 | 3496.6 | 0.00 | 0 | 0/9 |
| report-Q14-100 | DuckDB | 836.10 | 6422.8 | 1.72 | 0 | 6/9 |
| report-Q14-100 | gate-both | 418.40 | 2822.5 | 0.00 | 0 | 0/9 |
| report-Q14-100 | v45 | 461.41 | 3143.5 | 0.00 | 0 | 0/9 |
| report-Q11-100 | DuckDB | 120.65 | 908.7 | 0.00 | 0 | 0/9 |
| report-Q11-100 | gate-both | 67.20 | 459.4 | 0.00 | 0 | 0/9 |
| report-Q11-100 | v45 | 63.31 | 462.1 | 0.00 | 0 | 0/9 |
| report-Q15-8 | DuckDB | 55.57 | 356.9 | 0.00 | 0 | 0/9 |
| report-Q15-8 | gate-both | 51.76 | 261.8 | 0.00 | 0 | 0/9 |
| report-Q15-8 | v45 | 55.02 | 273.9 | 0.00 | 0 | 0/9 |
| report-Q14-8 | DuckDB | 72.75 | 487.9 | 0.00 | 0 | 0/9 |
| report-Q14-8 | gate-both | 54.83 | 250.8 | 0.00 | 0 | 0/9 |
| report-Q14-8 | v45 | 53.23 | 270.8 | 0.00 | 0 | 0/9 |
| report-Q11-8 | DuckDB | 12.37 | 64.9 | 0.00 | 0 | 0/9 |
| report-Q11-8 | gate-both | 9.74 | 48.9 | 0.00 | 0 | 0/9 |
| report-Q11-8 | v45 | 9.67 | 50.2 | 0.00 | 0 | 0/9 |
| distinct-hot | DuckDB | 18.16 | 121.6 | 0.00 | 0 | 2/9 |
| distinct-hot | gate-both | 10.10 | 60.8 | 0.00 | 0 | 0/9 |
| distinct-hot | v45 | 9.98 | 60.7 | 0.00 | 0 | 0/9 |
| distinct-sparse | DuckDB | 6.00 | 31.0 | 0.00 | 0 | 1/9 |
| distinct-sparse | gate-both | 5.63 | 33.0 | 0.00 | 0 | 0/9 |
| distinct-sparse | v45 | 6.58 | 35.7 | 0.00 | 0 | 0/9 |
| distinct-wide | DuckDB | 17.53 | 113.1 | 0.00 | 0 | 2/9 |
| distinct-wide | gate-both | 18.44 | 128.7 | 0.00 | 0 | 0/9 |
| distinct-wide | v45 | 14.72 | 99.0 | 0.00 | 0 | 0/9 |
| distinct-one | DuckDB | 26.39 | 179.0 | 0.00 | 0 | 3/9 |
| distinct-one | gate-both | 21.87 | 138.0 | 0.00 | 0 | 0/9 |
| distinct-one | v45 | 22.35 | 141.6 | 0.00 | 0 | 0/9 |
| composite-hot | DuckDB | 6.96 | 36.9 | 0.00 | 0 | 0/9 |
| composite-hot | gate-both | 5.53 | 36.2 | 0.00 | 0 | 0/9 |
| composite-hot | v45 | 5.54 | 35.6 | 0.00 | 0 | 0/9 |
| composite-sparse | DuckDB | 5.74 | 28.1 | 0.00 | 0 | 0/9 |
| composite-sparse | gate-both | 5.09 | 29.4 | 0.00 | 0 | 0/9 |
| composite-sparse | v45 | 6.04 | 33.8 | 0.00 | 0 | 0/9 |
| composite-wide | DuckDB | 18.46 | 110.2 | 0.00 | 0 | 0/9 |
| composite-wide | gate-both | 28.11 | 159.4 | 0.00 | 0 | 0/9 |
| composite-wide | v45 | 31.23 | 168.1 | 0.00 | 0 | 0/9 |
| composite-one | DuckDB | 18.51 | 109.5 | 0.00 | 0 | 0/9 |
| composite-one | gate-both | 19.38 | 128.1 | 0.00 | 0 | 0/9 |
| composite-one | v45 | 21.20 | 133.5 | 0.00 | 0 | 0/9 |

[both46b](both46b-stats.csv)
