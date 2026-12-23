### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q9-100 | DuckDB | 557.86 | 4300.6 | 0.00 | 0 | 0/8 |
| report-Q9-100 | group-mark | 298.55 | 2075.6 | 0.00 | 0 | 0/8 |
| report-Q9-100 | group-idmap | 310.99 | 2131.8 | 0.00 | 0 | 0/8 |
| report-Q9-100 | v45 | 323.08 | 2282.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 42.63 | 262.4 | 0.00 | 0 | 0/8 |
| report-Q9-8 | group-mark | 38.31 | 197.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | group-idmap | 38.90 | 205.6 | 0.00 | 0 | 0/8 |
| report-Q9-8 | v45 | 48.60 | 284.9 | 0.00 | 0 | 0/8 |
| pairs-refresh | DuckDB | 55.69 | 343.5 | 0.00 | 0 | 0/8 |
| pairs-refresh | group-mark | 37.10 | 210.3 | 0.00 | 0 | 0/8 |
| pairs-refresh | group-idmap | 48.80 | 270.6 | 0.00 | 0 | 0/8 |
| pairs-refresh | v45 | 48.23 | 292.6 | 0.00 | 0 | 0/8 |
| pairs-counter | DuckDB | 61.54 | 377.0 | 0.00 | 0 | 0/8 |
| pairs-counter | group-mark | 26.40 | 138.2 | 0.00 | 0 | 0/8 |
| pairs-counter | group-idmap | 29.48 | 162.3 | 0.00 | 0 | 0/8 |
| pairs-counter | v45 | 44.57 | 267.6 | 0.00 | 0 | 0/8 |
| pairs-engine | DuckDB | 45.46 | 286.1 | 0.00 | 0 | 0/8 |
| pairs-engine | group-mark | 25.00 | 139.4 | 0.00 | 0 | 0/8 |
| pairs-engine | group-idmap | 29.34 | 164.9 | 0.00 | 0 | 0/8 |
| pairs-engine | v45 | 33.75 | 188.2 | 0.00 | 0 | 0/8 |
| pairs-regions | DuckDB | 21.94 | 144.1 | 0.00 | 0 | 0/8 |
| pairs-regions | group-mark | 24.49 | 122.0 | 0.00 | 0 | 0/8 |
| pairs-regions | group-idmap | 25.60 | 126.6 | 0.00 | 0 | 0/8 |
| pairs-regions | v45 | 26.79 | 139.5 | 0.00 | 0 | 0/8 |
| pairs-quantity | DuckDB | 1237.28 | 9609.8 | 0.00 | 0 | 0/8 |
| pairs-quantity | group-mark | 1394.99 | 10622.9 | 0.00 | 0 | 0/8 |
| pairs-quantity | group-idmap | 1132.55 | 8576.6 | 0.00 | 0 | 0/8 |
| pairs-quantity | v45 | 936.03 | 6927.3 | 0.00 | 0 | 0/8 |
| pairs-taxi | DuckDB | 134.37 | 1017.4 | 0.00 | 0 | 0/8 |
| pairs-taxi | group-mark | 290.03 | 1932.6 | 0.00 | 0 | 0/8 |
| pairs-taxi | group-idmap | 243.51 | 1621.6 | 0.00 | 0 | 0/8 |
| pairs-taxi | v45 | 256.56 | 1727.5 | 0.00 | 0 | 0/8 |
| pairs-shuffled | DuckDB | 38.73 | 279.8 | 0.00 | 0 | 0/8 |
| pairs-shuffled | group-mark | 33.82 | 219.0 | 0.00 | 0 | 0/8 |
| pairs-shuffled | group-idmap | 30.69 | 189.2 | 0.00 | 0 | 0/8 |
| pairs-shuffled | v45 | 29.50 | 190.9 | 0.00 | 0 | 0/8 |
| pairs-runs | DuckDB | 18.11 | 121.7 | 0.00 | 0 | 0/8 |
| pairs-runs | group-mark | 8.04 | 46.3 | 0.00 | 0 | 0/8 |
| pairs-runs | group-idmap | 7.99 | 47.0 | 0.00 | 0 | 0/8 |
| pairs-runs | v45 | 7.98 | 47.6 | 0.00 | 0 | 0/8 |

[idmap46b](idmap46b-stats.csv)
