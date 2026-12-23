### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | v46 | 225.70 | 1509.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 495.02 | 3813.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | log-slim | 228.25 | 1572.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | log-tight | 213.26 | 1435.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v46 | 61.38 | 442.1 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 134.29 | 984.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | log-slim | 62.40 | 432.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | log-tight | 72.53 | 534.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 456.19 | 3311.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 920.58 | 6963.7 | 2.34 | 0 | 6/12 |
| report-Q14-100 | log-slim | 436.37 | 3176.4 | 0.00 | 0 | 3/12 |
| report-Q14-100 | log-tight | 448.93 | 3255.1 | 0.00 | 0 | 4/12 |
| report-Q9-8 | v46 | 25.86 | 129.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.57 | 200.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | log-slim | 26.29 | 132.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | log-tight | 26.01 | 128.9 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v46 | 9.66 | 46.1 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.40 | 68.0 | 0.00 | 0 | 0/12 |
| report-Q11-8 | log-slim | 9.64 | 44.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | log-tight | 9.84 | 47.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 49.81 | 251.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 76.22 | 508.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | log-slim | 48.59 | 249.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | log-tight | 49.16 | 247.6 | 0.00 | 0 | 0/12 |
| pairs-runs | v46 | 7.50 | 41.3 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.28 | 104.6 | 0.00 | 0 | 0/12 |
| pairs-runs | log-slim | 7.55 | 42.2 | 0.00 | 0 | 0/12 |
| pairs-runs | log-tight | 7.46 | 41.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v46 | 20.85 | 120.7 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 29.06 | 197.6 | 0.00 | 0 | 0/12 |
| pairs-shuffled | log-slim | 21.44 | 124.5 | 0.00 | 0 | 0/12 |
| pairs-shuffled | log-tight | 20.02 | 119.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | v46 | 174.30 | 1090.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 93.31 | 702.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | log-slim | 154.32 | 990.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | log-tight | 152.57 | 969.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | v46 | 557.12 | 4094.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 535.13 | 4202.8 | 0.00 | 0 | 0/12 |
| pairs-quantity | log-slim | 613.70 | 4563.4 | 0.00 | 0 | 0/12 |
| pairs-quantity | log-tight | 588.93 | 4370.9 | 0.00 | 0 | 0/12 |
| pairs-regions | v46 | 21.29 | 99.8 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 17.12 | 111.0 | 0.00 | 0 | 0/12 |
| pairs-regions | log-slim | 21.05 | 97.4 | 0.00 | 0 | 0/12 |
| pairs-regions | log-tight | 21.02 | 98.3 | 0.00 | 0 | 0/12 |
| pairs-engine | v46 | 20.02 | 112.7 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 36.48 | 223.0 | 0.00 | 0 | 0/12 |
| pairs-engine | log-slim | 19.78 | 113.9 | 0.00 | 0 | 0/12 |
| pairs-engine | log-tight | 19.32 | 111.2 | 0.00 | 0 | 0/12 |
| pairs-counter | v46 | 15.52 | 83.1 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 29.32 | 189.3 | 0.00 | 0 | 0/12 |
| pairs-counter | log-slim | 15.73 | 84.6 | 0.00 | 0 | 0/12 |
| pairs-counter | log-tight | 15.22 | 83.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | v46 | 24.23 | 137.4 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 33.98 | 211.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | log-slim | 24.19 | 137.2 | 0.00 | 0 | 0/12 |
| pairs-refresh | log-tight | 22.86 | 131.6 | 0.00 | 0 | 0/12 |
| distinct-wide | v46 | 8.78 | 49.7 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.26 | 112.4 | 0.00 | 0 | 1/12 |
| distinct-wide | log-slim | 9.63 | 54.0 | 0.00 | 0 | 0/12 |
| distinct-wide | log-tight | 9.67 | 55.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | v46 | 5.85 | 32.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.24 | 31.3 | 0.00 | 0 | 3/12 |
| distinct-sparse | log-slim | 5.56 | 31.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | log-tight | 5.88 | 32.9 | 0.00 | 0 | 0/12 |
| distinct-hot | v46 | 9.07 | 52.1 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.61 | 111.4 | 0.00 | 0 | 2/12 |
| distinct-hot | log-slim | 9.06 | 54.5 | 0.00 | 0 | 0/12 |
| distinct-hot | log-tight | 9.08 | 53.3 | 0.00 | 0 | 0/12 |
| users8 | v46 | 8.95 | 50.1 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 23.08 | 139.6 | 0.00 | 0 | 0/12 |
| users8 | log-slim | 9.20 | 49.6 | 0.00 | 0 | 0/12 |
| users8 | log-tight | 8.76 | 49.6 | 0.00 | 0 | 0/12 |
| distinct-one | v46 | 22.47 | 145.1 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 26.99 | 179.5 | 0.00 | 0 | 3/12 |
| distinct-one | log-slim | 22.79 | 147.0 | 0.00 | 0 | 0/12 |
| distinct-one | log-tight | 22.18 | 145.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 52.01 | 269.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 57.31 | 371.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | log-slim | 51.66 | 262.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | log-tight | 51.59 | 257.4 | 0.00 | 0 | 0/12 |

[slim47-a](slim47-a-stats.csv)
