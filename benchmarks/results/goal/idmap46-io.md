### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| pairs-runs | DuckDB | 18.41 | 117.6 | 0.00 | 0 | 0/12 |
| pairs-runs | group-idmap | 8.87 | 51.2 | 0.00 | 0 | 0/12 |
| pairs-runs | group-mark | 9.10 | 49.8 | 0.00 | 0 | 0/12 |
| pairs-runs | v45 | 8.39 | 45.0 | 0.00 | 0 | 0/12 |
| pairs-shuffled | DuckDB | 28.96 | 199.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | group-idmap | 21.54 | 123.2 | 0.00 | 0 | 0/12 |
| pairs-shuffled | group-mark | 21.18 | 121.1 | 0.00 | 0 | 0/12 |
| pairs-shuffled | v45 | 21.66 | 126.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 102.94 | 729.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | group-idmap | 177.02 | 1117.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | group-mark | 177.29 | 1146.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | v45 | 177.80 | 1132.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | DuckDB | 647.69 | 5025.0 | 0.00 | 0 | 0/12 |
| pairs-quantity | group-idmap | 762.27 | 5707.5 | 0.00 | 0 | 0/12 |
| pairs-quantity | group-mark | 857.64 | 6378.1 | 0.00 | 0 | 0/12 |
| pairs-quantity | v45 | 667.38 | 4903.7 | 0.00 | 0 | 0/12 |
| pairs-regions | DuckDB | 38.75 | 238.3 | 0.00 | 0 | 0/12 |
| pairs-regions | group-idmap | 50.81 | 291.8 | 0.00 | 0 | 0/12 |
| pairs-regions | group-mark | 54.73 | 282.6 | 0.00 | 0 | 0/12 |
| pairs-regions | v45 | 51.55 | 296.7 | 0.00 | 0 | 0/12 |
| pairs-engine | DuckDB | 65.84 | 376.6 | 0.00 | 0 | 0/12 |
| pairs-engine | group-idmap | 50.55 | 261.1 | 0.00 | 0 | 0/12 |
| pairs-engine | group-mark | 36.05 | 199.9 | 0.00 | 0 | 0/12 |
| pairs-engine | v45 | 39.99 | 231.9 | 0.00 | 0 | 0/12 |
| pairs-counter | DuckDB | 45.59 | 276.2 | 0.00 | 0 | 0/12 |
| pairs-counter | group-idmap | 26.11 | 150.0 | 0.00 | 0 | 0/12 |
| pairs-counter | group-mark | 24.74 | 131.0 | 0.00 | 0 | 0/12 |
| pairs-counter | v45 | 27.01 | 150.9 | 0.00 | 0 | 0/12 |
| pairs-refresh | DuckDB | 55.35 | 295.2 | 0.00 | 0 | 0/12 |
| pairs-refresh | group-idmap | 38.13 | 212.7 | 0.00 | 0 | 0/12 |
| pairs-refresh | group-mark | 32.18 | 172.5 | 0.00 | 0 | 0/12 |
| pairs-refresh | v45 | 38.75 | 219.3 | 0.00 | 0 | 0/12 |
| report-Q9-8 | DuckDB | 41.58 | 252.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | group-idmap | 34.48 | 184.7 | 0.00 | 0 | 0/12 |
| report-Q9-8 | group-mark | 33.78 | 165.4 | 0.00 | 0 | 0/12 |
| report-Q9-8 | v45 | 34.77 | 181.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 609.13 | 4663.8 | 0.00 | 0 | 0/12 |
| report-Q9-100 | group-idmap | 410.90 | 2862.1 | 0.00 | 0 | 0/12 |
| report-Q9-100 | group-mark | 359.12 | 2552.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v45 | 486.32 | 3462.5 | 0.00 | 0 | 0/12 |

[idmap46](idmap46-stats.csv)
