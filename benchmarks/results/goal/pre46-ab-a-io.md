### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 559.31 | 4291.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-recent | 355.80 | 2491.4 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-prelog | 319.37 | 2239.7 | 0.00 | 0 | 0/8 |
| report-Q9-100 | span-int | 325.15 | 2259.6 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 1692.08 | 13040.8 | 23.52 | 0 | 8/8 |
| report-Q14-100 | span-recent | 917.17 | 6766.0 | 0.00 | 0 | 1/8 |
| report-Q14-100 | span-prelog | 646.91 | 4808.3 | 0.00 | 0 | 0/8 |
| report-Q14-100 | span-int | 570.03 | 4222.3 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 157.25 | 1145.1 | 0.00 | 0 | 1/8 |
| report-Q11-100 | span-recent | 77.30 | 547.9 | 0.00 | 0 | 0/8 |
| report-Q11-100 | span-prelog | 72.22 | 511.5 | 0.00 | 0 | 0/8 |
| report-Q11-100 | span-int | 87.08 | 640.8 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 20.74 | 125.7 | 0.00 | 0 | 0/8 |
| pairs-runs | span-recent | 9.03 | 49.8 | 0.00 | 0 | 0/8 |
| pairs-runs | span-prelog | 8.73 | 50.4 | 0.00 | 0 | 0/8 |
| pairs-runs | span-int | 8.18 | 47.8 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 32.31 | 222.9 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-recent | 22.40 | 138.6 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-prelog | 22.88 | 131.7 | 0.00 | 0 | 0/8 |
| pairs-shuffled | span-int | 22.92 | 136.3 | 0.00 | 0 | 0/8 |
| pairs-refresh | DuckDB | 46.76 | 283.6 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-recent | 30.70 | 171.4 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-prelog | 37.83 | 204.2 | 0.00 | 0 | 0/8 |
| pairs-refresh | span-int | 35.83 | 206.4 | 0.00 | 0 | 0/8 |
| pairs-regions | DuckDB | 21.76 | 142.5 | 0.00 | 0 | 0/8 |
| pairs-regions | span-recent | 20.85 | 110.2 | 0.00 | 0 | 0/8 |
| pairs-regions | span-prelog | 23.46 | 113.1 | 0.00 | 0 | 0/8 |
| pairs-regions | span-int | 24.03 | 116.5 | 0.00 | 0 | 0/8 |
| pairs-engine | DuckDB | 39.06 | 238.1 | 0.00 | 0 | 0/8 |
| pairs-engine | span-recent | 21.48 | 115.2 | 0.00 | 0 | 0/8 |
| pairs-engine | span-prelog | 22.46 | 124.4 | 0.00 | 0 | 0/8 |
| pairs-engine | span-int | 22.13 | 124.8 | 0.00 | 0 | 0/8 |
| pairs-taxi | DuckDB | 129.98 | 964.1 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-recent | 97.72 | 662.0 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-prelog | 244.30 | 1639.3 | 0.00 | 0 | 0/8 |
| pairs-taxi | span-int | 216.00 | 1381.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 41.08 | 263.9 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-recent | 34.04 | 172.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-prelog | 32.05 | 167.7 | 0.00 | 0 | 0/8 |
| report-Q9-8 | span-int | 33.39 | 171.6 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 87.80 | 582.9 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-recent | 56.58 | 302.4 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-prelog | 52.37 | 277.5 | 0.00 | 0 | 0/8 |
| report-Q14-8 | span-int | 52.13 | 287.5 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 14.82 | 79.4 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-recent | 11.72 | 55.4 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-prelog | 11.19 | 56.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | span-int | 12.26 | 57.8 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 21.85 | 123.5 | 0.00 | 0 | 0/8 |
| distinct-wide | span-recent | 10.92 | 63.6 | 0.00 | 0 | 0/8 |
| distinct-wide | span-prelog | 10.69 | 61.1 | 0.00 | 0 | 0/8 |
| distinct-wide | span-int | 13.36 | 83.2 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 7.43 | 35.8 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-recent | 8.28 | 47.3 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-prelog | 6.72 | 37.9 | 0.00 | 0 | 0/8 |
| distinct-sparse | span-int | 6.97 | 38.1 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 34.84 | 199.2 | 0.00 | 0 | 0/8 |
| distinct-hot | span-recent | 19.27 | 106.8 | 0.00 | 0 | 0/8 |
| distinct-hot | span-prelog | 15.41 | 90.3 | 0.00 | 0 | 0/8 |
| distinct-hot | span-int | 17.74 | 93.5 | 0.00 | 0 | 0/8 |
| distinct-one | DuckDB | 35.45 | 227.2 | 0.00 | 0 | 0/8 |
| distinct-one | span-recent | 30.19 | 201.3 | 0.00 | 0 | 0/8 |
| distinct-one | span-prelog | 28.19 | 187.3 | 0.00 | 0 | 0/8 |
| distinct-one | span-int | 29.57 | 190.4 | 0.00 | 0 | 0/8 |

[pre46-ab-a](pre46-ab-a-stats.csv)
