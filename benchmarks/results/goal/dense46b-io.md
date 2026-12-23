### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-sparse | DuckDB | 7.12 | 33.9 | 0.00 | 0 | 0/10 |
| distinct-sparse | log-recent | 7.64 | 43.1 | 0.00 | 0 | 0/10 |
| distinct-sparse | log-adapt | 7.60 | 41.8 | 0.00 | 0 | 0/10 |
| distinct-sparse | log-dense | 7.10 | 41.4 | 0.00 | 0 | 0/10 |
| distinct-sparse | v45 | 7.24 | 39.7 | 0.00 | 0 | 0/10 |
| distinct-wide | DuckDB | 18.91 | 121.9 | 0.00 | 0 | 0/10 |
| distinct-wide | log-recent | 16.08 | 99.1 | 0.00 | 0 | 0/10 |
| distinct-wide | log-adapt | 17.02 | 112.4 | 0.00 | 0 | 0/10 |
| distinct-wide | log-dense | 14.52 | 93.2 | 0.00 | 0 | 0/10 |
| distinct-wide | v45 | 15.59 | 93.0 | 0.00 | 0 | 0/10 |
| distinct-one | DuckDB | 29.59 | 196.4 | 0.00 | 0 | 0/10 |
| distinct-one | log-recent | 25.28 | 160.1 | 0.00 | 0 | 0/10 |
| distinct-one | log-adapt | 25.36 | 151.3 | 0.00 | 0 | 0/10 |
| distinct-one | log-dense | 25.80 | 163.2 | 0.00 | 0 | 0/10 |
| distinct-one | v45 | 25.64 | 159.3 | 0.00 | 0 | 0/10 |
| distinct-hot | DuckDB | 19.41 | 122.1 | 0.00 | 0 | 0/10 |
| distinct-hot | log-recent | 10.18 | 61.7 | 0.00 | 0 | 0/10 |
| distinct-hot | log-adapt | 10.13 | 61.2 | 0.00 | 0 | 0/10 |
| distinct-hot | log-dense | 10.55 | 62.2 | 0.00 | 0 | 0/10 |
| distinct-hot | v45 | 10.28 | 60.2 | 0.00 | 0 | 0/10 |
| pairs-engine | DuckDB | 36.96 | 229.3 | 0.00 | 0 | 0/10 |
| pairs-engine | log-recent | 22.30 | 128.6 | 0.00 | 0 | 0/10 |
| pairs-engine | log-adapt | 22.96 | 130.5 | 0.00 | 0 | 0/10 |
| pairs-engine | log-dense | 23.36 | 134.1 | 0.00 | 0 | 0/10 |
| pairs-engine | v45 | 23.88 | 132.8 | 0.00 | 0 | 0/10 |
| pairs-counter | DuckDB | 33.06 | 195.6 | 0.00 | 0 | 0/10 |
| pairs-counter | log-recent | 19.47 | 105.7 | 0.00 | 0 | 0/10 |
| pairs-counter | log-adapt | 19.15 | 106.0 | 0.00 | 0 | 0/10 |
| pairs-counter | log-dense | 18.90 | 105.1 | 0.00 | 0 | 0/10 |
| pairs-counter | v45 | 18.88 | 103.5 | 0.00 | 0 | 0/10 |
| pairs-refresh | DuckDB | 36.04 | 215.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-recent | 22.32 | 133.2 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-adapt | 23.57 | 140.0 | 0.00 | 0 | 0/10 |
| pairs-refresh | log-dense | 27.11 | 157.9 | 0.00 | 0 | 0/10 |
| pairs-refresh | v45 | 27.29 | 159.0 | 0.00 | 0 | 0/10 |
| pairs-regions | DuckDB | 17.83 | 114.5 | 0.00 | 0 | 0/10 |
| pairs-regions | log-recent | 20.93 | 105.0 | 0.00 | 0 | 0/10 |
| pairs-regions | log-adapt | 20.41 | 104.6 | 0.00 | 0 | 0/10 |
| pairs-regions | log-dense | 23.45 | 114.7 | 0.00 | 0 | 0/10 |
| pairs-regions | v45 | 23.38 | 115.9 | 0.00 | 0 | 0/10 |
| pairs-taxi | DuckDB | 97.20 | 735.5 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-recent | 91.14 | 602.8 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-adapt | 129.47 | 788.3 | 0.00 | 0 | 0/10 |
| pairs-taxi | log-dense | 178.62 | 1151.6 | 0.00 | 0 | 0/10 |
| pairs-taxi | v45 | 180.40 | 1129.0 | 0.00 | 0 | 0/10 |
| pairs-shuffled | DuckDB | 32.90 | 230.9 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-recent | 21.72 | 130.9 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-adapt | 22.22 | 130.7 | 0.00 | 0 | 0/10 |
| pairs-shuffled | log-dense | 22.32 | 133.2 | 0.00 | 0 | 0/10 |
| pairs-shuffled | v45 | 21.81 | 126.3 | 0.00 | 0 | 0/10 |
| pairs-runs | DuckDB | 16.78 | 113.0 | 0.00 | 0 | 0/10 |
| pairs-runs | log-recent | 8.37 | 46.0 | 0.00 | 0 | 0/10 |
| pairs-runs | log-adapt | 8.38 | 45.8 | 0.00 | 0 | 0/10 |
| pairs-runs | log-dense | 8.40 | 46.2 | 0.00 | 0 | 0/10 |
| pairs-runs | v45 | 8.31 | 46.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | DuckDB | 81.25 | 535.4 | 0.00 | 0 | 0/10 |
| report-Q14-8 | log-recent | 57.62 | 299.6 | 0.00 | 0 | 0/10 |
| report-Q14-8 | log-adapt | 55.24 | 279.3 | 0.00 | 0 | 0/10 |
| report-Q14-8 | log-dense | 55.09 | 280.7 | 0.00 | 0 | 0/10 |
| report-Q14-8 | v45 | 53.15 | 274.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | DuckDB | 13.83 | 69.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | log-recent | 10.31 | 52.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | log-adapt | 10.42 | 51.5 | 0.00 | 0 | 0/10 |
| report-Q11-8 | log-dense | 10.35 | 51.2 | 0.00 | 0 | 0/10 |
| report-Q11-8 | v45 | 10.00 | 50.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | DuckDB | 33.23 | 206.3 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-recent | 28.95 | 151.1 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-adapt | 29.76 | 148.5 | 0.00 | 0 | 0/10 |
| report-Q9-8 | log-dense | 28.67 | 148.9 | 0.00 | 0 | 0/10 |
| report-Q9-8 | v45 | 29.48 | 147.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 552.04 | 4221.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-recent | 292.55 | 2025.2 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-adapt | 258.24 | 1744.1 | 0.00 | 0 | 0/10 |
| report-Q9-100 | log-dense | 265.77 | 1822.4 | 0.00 | 0 | 0/10 |
| report-Q9-100 | v45 | 274.34 | 1892.0 | 0.00 | 0 | 0/10 |

[dense46b](dense46b-stats.csv)
