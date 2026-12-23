### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| distinct-one | DuckDB | 28.86 | 195.0 | 0.00 | 0 | 3/12 |
| distinct-one | span-recent | 23.98 | 154.0 | 0.00 | 0 | 0/12 |
| distinct-one | span-stream4 | 25.00 | 156.4 | 0.00 | 0 | 0/12 |
| distinct-one | span-stream | 24.05 | 152.6 | 0.00 | 0 | 0/12 |
| distinct-one | span-adaptive | 24.26 | 154.8 | 0.00 | 0 | 0/12 |
| distinct-one | span-int | 23.55 | 148.6 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 17.56 | 109.4 | 0.00 | 0 | 0/12 |
| distinct-wide | span-recent | 13.08 | 84.5 | 0.00 | 0 | 0/12 |
| distinct-wide | span-stream4 | 10.33 | 61.3 | 0.00 | 0 | 0/12 |
| distinct-wide | span-stream | 10.38 | 62.8 | 0.00 | 0 | 0/12 |
| distinct-wide | span-adaptive | 10.72 | 66.2 | 0.00 | 0 | 0/12 |
| distinct-wide | span-int | 10.29 | 57.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.89 | 33.1 | 0.00 | 0 | 2/12 |
| distinct-sparse | span-recent | 6.52 | 35.9 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-stream4 | 5.93 | 33.6 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-stream | 6.13 | 34.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-adaptive | 6.07 | 34.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | span-int | 6.04 | 33.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.15 | 111.3 | 0.00 | 0 | 0/12 |
| distinct-hot | span-recent | 9.43 | 53.6 | 0.00 | 0 | 0/12 |
| distinct-hot | span-stream4 | 8.82 | 52.0 | 0.00 | 0 | 0/12 |
| distinct-hot | span-stream | 8.99 | 51.3 | 0.00 | 0 | 0/12 |
| distinct-hot | span-adaptive | 9.42 | 53.7 | 0.00 | 0 | 0/12 |
| distinct-hot | span-int | 9.32 | 53.2 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 35.40 | 216.0 | 0.00 | 0 | 0/12 |
| pairs-counter | span-recent | 16.83 | 90.6 | 0.00 | 0 | 0/12 |
| pairs-counter | span-stream4 | 16.75 | 90.4 | 0.00 | 0 | 0/12 |
| pairs-counter | span-stream | 16.45 | 88.1 | 0.00 | 0 | 0/12 |
| pairs-counter | span-adaptive | 16.79 | 89.5 | 0.00 | 0 | 0/12 |
| pairs-counter | span-int | 16.69 | 92.8 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 104.97 | 795.4 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-recent | 86.53 | 560.1 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-stream4 | 168.24 | 1081.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-stream | 177.34 | 1118.8 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-adaptive | 90.62 | 600.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | span-int | 183.71 | 1187.8 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 17.24 | 109.2 | 0.00 | 0 | 0/12 |
| pairs-regions | span-recent | 18.71 | 88.3 | 0.00 | 0 | 0/12 |
| pairs-regions | span-stream4 | 21.77 | 102.2 | 0.00 | 0 | 0/12 |
| pairs-regions | span-stream | 21.43 | 98.7 | 0.00 | 0 | 0/12 |
| pairs-regions | span-adaptive | 18.29 | 88.3 | 0.00 | 0 | 0/12 |
| pairs-regions | span-int | 21.41 | 98.8 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 36.39 | 225.6 | 0.00 | 0 | 0/12 |
| pairs-engine | span-recent | 19.87 | 110.2 | 0.00 | 0 | 0/12 |
| pairs-engine | span-stream4 | 19.73 | 113.4 | 0.00 | 0 | 0/12 |
| pairs-engine | span-stream | 20.51 | 112.8 | 0.00 | 0 | 0/12 |
| pairs-engine | span-adaptive | 19.43 | 109.8 | 0.00 | 0 | 0/12 |
| pairs-engine | span-int | 20.16 | 113.3 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 637.66 | 5005.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-recent | 659.85 | 4872.6 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-stream4 | 612.94 | 4527.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-stream | 605.65 | 4444.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-adaptive | 680.55 | 5035.9 | 0.00 | 0 | 0/12 |
| pairs-quantity | span-int | 604.28 | 4384.4 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 38.57 | 240.8 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-recent | 22.25 | 121.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-stream4 | 27.66 | 152.0 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-stream | 26.39 | 141.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-adaptive | 20.81 | 118.3 | 0.00 | 0 | 0/12 |
| pairs-refresh | span-int | 26.84 | 146.4 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.43 | 110.2 | 0.00 | 0 | 0/12 |
| pairs-runs | span-recent | 7.59 | 41.9 | 0.00 | 0 | 0/12 |
| pairs-runs | span-stream4 | 7.48 | 41.3 | 0.00 | 0 | 0/12 |
| pairs-runs | span-stream | 7.22 | 40.4 | 0.00 | 0 | 0/12 |
| pairs-runs | span-adaptive | 7.48 | 41.1 | 0.00 | 0 | 0/12 |
| pairs-runs | span-int | 7.56 | 41.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.72 | 200.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-recent | 20.31 | 119.4 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-stream4 | 21.17 | 122.3 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-stream | 21.20 | 123.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-adaptive | 21.00 | 125.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | span-int | 21.27 | 124.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 75.46 | 507.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-recent | 49.49 | 249.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-stream4 | 49.26 | 247.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-stream | 51.62 | 268.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-adaptive | 49.40 | 250.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | span-int | 49.29 | 250.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | DuckDB | 13.54 | 70.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-recent | 10.33 | 48.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-stream4 | 10.73 | 48.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-stream | 9.74 | 47.4 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-adaptive | 10.17 | 47.8 | 0.00 | 0 | 0/12 |
| report-Q11-8 | span-int | 9.76 | 48.6 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 31.89 | 201.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-recent | 25.94 | 129.5 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-stream4 | 25.78 | 128.2 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-stream | 25.26 | 125.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-adaptive | 26.02 | 132.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | span-int | 25.95 | 128.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 450.77 | 3471.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-recent | 225.88 | 1511.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-stream4 | 232.61 | 1560.0 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-stream | 228.64 | 1543.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-adaptive | 239.27 | 1641.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | span-int | 228.51 | 1530.5 | 0.00 | 0 | 0/12 |

[stream46-b](stream46-b-stats.csv)
