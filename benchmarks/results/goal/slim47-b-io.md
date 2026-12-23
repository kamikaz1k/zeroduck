### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-8 | v46 | 53.03 | 263.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 57.87 | 368.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | log-tight | 51.92 | 263.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | log-slim | 52.26 | 263.8 | 0.00 | 0 | 0/12 |
| distinct-one | v46 | 22.76 | 147.0 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 26.97 | 179.2 | 0.00 | 0 | 2/12 |
| distinct-one | log-tight | 21.87 | 143.5 | 0.00 | 0 | 0/12 |
| distinct-one | log-slim | 22.30 | 146.9 | 0.00 | 0 | 0/12 |
| users8 | v46 | 9.64 | 50.2 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 23.60 | 141.3 | 0.00 | 0 | 0/12 |
| users8 | log-tight | 9.28 | 50.3 | 0.00 | 0 | 0/12 |
| users8 | log-slim | 9.61 | 51.7 | 0.00 | 0 | 0/12 |
| distinct-hot | v46 | 9.20 | 52.6 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.68 | 113.6 | 0.00 | 0 | 1/12 |
| distinct-hot | log-tight | 8.92 | 52.4 | 0.00 | 0 | 0/12 |
| distinct-hot | log-slim | 9.01 | 53.4 | 0.00 | 0 | 0/12 |
| distinct-sparse | v46 | 5.84 | 33.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.38 | 31.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | log-tight | 5.82 | 33.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | log-slim | 5.73 | 32.0 | 0.00 | 0 | 0/12 |
| distinct-wide | v46 | 9.88 | 57.2 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.54 | 112.6 | 0.00 | 0 | 1/12 |
| distinct-wide | log-tight | 8.54 | 47.4 | 0.00 | 0 | 0/12 |
| distinct-wide | log-slim | 11.28 | 71.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | v46 | 24.92 | 142.0 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 35.35 | 219.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | log-tight | 24.18 | 134.4 | 0.00 | 0 | 0/12 |
| pairs-refresh | log-slim | 25.76 | 143.0 | 0.00 | 0 | 0/12 |
| pairs-counter | v46 | 15.68 | 85.2 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 29.98 | 190.4 | 0.00 | 0 | 0/12 |
| pairs-counter | log-tight | 15.43 | 84.5 | 0.00 | 0 | 0/12 |
| pairs-counter | log-slim | 15.56 | 85.8 | 0.00 | 0 | 0/12 |
| pairs-engine | v46 | 20.19 | 115.0 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 35.11 | 219.8 | 0.00 | 0 | 0/12 |
| pairs-engine | log-tight | 19.76 | 112.3 | 0.00 | 0 | 0/12 |
| pairs-engine | log-slim | 19.79 | 112.2 | 0.00 | 0 | 0/12 |
| pairs-regions | v46 | 21.28 | 98.8 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 16.56 | 110.4 | 0.00 | 0 | 0/12 |
| pairs-regions | log-tight | 20.59 | 96.0 | 0.00 | 0 | 0/12 |
| pairs-regions | log-slim | 20.80 | 98.2 | 0.00 | 0 | 0/12 |
| pairs-quantity | v46 | 668.26 | 4836.2 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 560.78 | 4381.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | log-tight | 643.01 | 4788.2 | 0.00 | 0 | 0/12 |
| pairs-quantity | log-slim | 659.67 | 4928.6 | 0.00 | 0 | 0/12 |
| pairs-taxi | v46 | 172.72 | 1111.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 96.43 | 732.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | log-tight | 151.55 | 961.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | log-slim | 160.32 | 1039.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v46 | 20.88 | 120.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.29 | 195.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | log-tight | 20.64 | 121.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | log-slim | 20.70 | 123.4 | 0.00 | 0 | 0/12 |
| pairs-runs | v46 | 7.55 | 44.7 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.31 | 107.8 | 0.00 | 0 | 0/12 |
| pairs-runs | log-tight | 7.70 | 44.1 | 0.00 | 0 | 0/12 |
| pairs-runs | log-slim | 7.66 | 45.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 48.90 | 249.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.63 | 504.0 | 0.00 | 0 | 1/12 |
| report-Q14-8 | log-tight | 48.54 | 253.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | log-slim | 49.25 | 264.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v46 | 9.34 | 45.7 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.88 | 68.2 | 0.00 | 0 | 0/12 |
| report-Q11-8 | log-tight | 9.48 | 46.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | log-slim | 9.17 | 46.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v46 | 25.73 | 128.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 31.76 | 200.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | log-tight | 25.14 | 127.0 | 0.00 | 0 | 0/12 |
| report-Q9-8 | log-slim | 25.42 | 129.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 452.14 | 3274.7 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 1067.47 | 8254.0 | 4.70 | 0 | 10/12 |
| report-Q14-100 | log-tight | 489.81 | 3584.5 | 0.00 | 0 | 1/12 |
| report-Q14-100 | log-slim | 495.99 | 3700.6 | 0.00 | 0 | 1/12 |
| report-Q11-100 | v46 | 57.49 | 402.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 126.97 | 953.1 | 0.00 | 0 | 0/12 |
| report-Q11-100 | log-tight | 53.28 | 382.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | log-slim | 60.96 | 428.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v46 | 242.20 | 1610.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 501.85 | 3882.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | log-tight | 206.83 | 1398.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | log-slim | 226.28 | 1542.6 | 0.00 | 0 | 0/12 |

[slim47-b](slim47-b-stats.csv)
