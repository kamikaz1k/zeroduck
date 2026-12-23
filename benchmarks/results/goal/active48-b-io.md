### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-8 | v47 | 47.48 | 246.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 58.60 | 386.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | active-span | 47.17 | 240.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | active-cache | 47.29 | 250.2 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 22.89 | 146.1 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 28.04 | 193.0 | 0.00 | 0 | 0/12 |
| distinct-one | active-span | 21.92 | 142.5 | 0.00 | 0 | 0/12 |
| distinct-one | active-cache | 24.56 | 155.8 | 0.00 | 0 | 0/12 |
| users8 | v47 | 9.42 | 51.4 | 0.00 | 0 | 0/12 |
| users8 | DuckDB | 24.27 | 150.3 | 0.00 | 0 | 0/12 |
| users8 | active-span | 9.64 | 52.3 | 0.00 | 0 | 0/12 |
| users8 | active-cache | 9.98 | 54.1 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 8.76 | 51.2 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 16.99 | 110.0 | 0.00 | 0 | 0/12 |
| distinct-hot | active-span | 8.82 | 51.2 | 0.00 | 0 | 0/12 |
| distinct-hot | active-cache | 8.68 | 50.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 7.04 | 36.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 7.12 | 38.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | active-span | 6.28 | 36.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | active-cache | 7.20 | 43.9 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 10.18 | 60.0 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.07 | 106.9 | 0.00 | 0 | 0/12 |
| distinct-wide | active-span | 8.55 | 48.8 | 0.00 | 0 | 0/12 |
| distinct-wide | active-cache | 9.90 | 58.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | v47 | 24.25 | 138.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 34.84 | 210.0 | 0.00 | 0 | 0/12 |
| pairs-refresh | active-span | 18.78 | 111.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | active-cache | 18.48 | 111.2 | 0.00 | 0 | 0/12 |
| pairs-counter | v47 | 15.34 | 82.5 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 31.24 | 191.0 | 0.00 | 0 | 0/12 |
| pairs-counter | active-span | 15.43 | 83.4 | 0.00 | 0 | 0/12 |
| pairs-counter | active-cache | 15.46 | 83.0 | 0.00 | 0 | 0/12 |
| pairs-engine | v47 | 19.47 | 111.2 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 34.62 | 221.2 | 0.00 | 0 | 0/12 |
| pairs-engine | active-span | 18.61 | 106.6 | 0.00 | 0 | 0/12 |
| pairs-engine | active-cache | 18.44 | 107.2 | 0.00 | 0 | 0/12 |
| pairs-regions | v47 | 22.71 | 113.9 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 20.01 | 126.9 | 0.00 | 0 | 0/12 |
| pairs-regions | active-span | 18.68 | 92.1 | 0.00 | 0 | 0/12 |
| pairs-regions | active-cache | 19.88 | 99.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | v47 | 579.67 | 4260.7 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 591.33 | 4600.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | active-span | 654.66 | 4841.4 | 0.00 | 0 | 0/12 |
| pairs-quantity | active-cache | 657.24 | 4900.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 169.05 | 1080.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 102.30 | 751.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | active-span | 86.08 | 557.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | active-cache | 91.28 | 614.9 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v47 | 24.54 | 143.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 34.62 | 239.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | active-span | 22.48 | 131.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | active-cache | 19.80 | 112.0 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 8.06 | 47.4 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.57 | 109.0 | 0.00 | 0 | 0/12 |
| pairs-runs | active-span | 8.07 | 44.7 | 0.00 | 0 | 0/12 |
| pairs-runs | active-cache | 7.39 | 42.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 45.22 | 230.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.55 | 501.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | active-span | 45.02 | 231.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | active-cache | 44.89 | 232.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | v47 | 8.56 | 42.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 12.63 | 65.6 | 0.00 | 0 | 0/12 |
| report-Q11-8 | active-span | 9.12 | 44.5 | 0.00 | 0 | 0/12 |
| report-Q11-8 | active-cache | 8.80 | 43.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v47 | 24.82 | 125.9 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 32.04 | 202.1 | 0.00 | 0 | 0/12 |
| report-Q9-8 | active-span | 24.72 | 126.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | active-cache | 25.26 | 124.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 418.27 | 3060.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 979.50 | 7600.4 | 0.00 | 0 | 4/12 |
| report-Q14-100 | active-span | 400.14 | 2883.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | active-cache | 404.64 | 2867.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 59.33 | 425.4 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 162.59 | 1226.1 | 0.00 | 0 | 1/12 |
| report-Q11-100 | active-span | 57.80 | 384.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | active-cache | 57.49 | 404.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 232.14 | 1530.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 443.06 | 3389.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | active-span | 212.62 | 1424.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | active-cache | 219.85 | 1491.4 | 0.00 | 0 | 0/12 |

[active48-b](active48-b-stats.csv)
