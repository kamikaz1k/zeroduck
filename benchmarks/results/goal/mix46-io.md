### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| composite-wide | DuckDB | 18.08 | 114.5 | 0.00 | 0 | 0/16 |
| composite-wide | keys-mix | 27.15 | 157.1 | 0.00 | 0 | 0/16 |
| composite-wide | keys-cache | 36.11 | 211.6 | 0.00 | 0 | 0/16 |
| composite-wide | v45 | 30.97 | 180.7 | 0.00 | 0 | 0/16 |
| composite-hot | DuckDB | 6.87 | 37.3 | 0.00 | 0 | 0/16 |
| composite-hot | keys-mix | 5.84 | 38.4 | 0.00 | 0 | 0/16 |
| composite-hot | keys-cache | 5.74 | 37.8 | 0.00 | 0 | 0/16 |
| composite-hot | v45 | 5.47 | 36.0 | 0.00 | 0 | 0/16 |
| composite-one | DuckDB | 17.36 | 106.6 | 0.00 | 0 | 0/16 |
| composite-one | keys-mix | 19.18 | 129.6 | 0.00 | 0 | 0/16 |
| composite-one | keys-cache | 19.47 | 129.7 | 0.00 | 0 | 0/16 |
| composite-one | v45 | 19.87 | 129.5 | 0.00 | 0 | 0/16 |
| composite-sparse | DuckDB | 6.11 | 29.3 | 0.00 | 0 | 0/16 |
| composite-sparse | keys-mix | 6.15 | 34.9 | 0.00 | 0 | 0/16 |
| composite-sparse | keys-cache | 6.18 | 36.0 | 0.00 | 0 | 0/16 |
| composite-sparse | v45 | 6.31 | 35.2 | 0.00 | 0 | 0/16 |
| report-Q15-8 | DuckDB | 57.48 | 365.8 | 0.00 | 0 | 0/16 |
| report-Q15-8 | keys-mix | 55.06 | 272.8 | 0.00 | 0 | 0/16 |
| report-Q15-8 | keys-cache | 54.42 | 275.0 | 0.00 | 0 | 0/16 |
| report-Q15-8 | v45 | 55.12 | 271.5 | 0.00 | 0 | 0/16 |
| distinct-wide | DuckDB | 21.58 | 133.5 | 0.00 | 0 | 0/16 |
| distinct-wide | keys-mix | 16.86 | 110.7 | 0.00 | 0 | 0/16 |
| distinct-wide | keys-cache | 16.04 | 107.1 | 0.00 | 0 | 0/16 |
| distinct-wide | v45 | 16.41 | 106.9 | 0.00 | 0 | 0/16 |
| pairs-shuffled | DuckDB | 29.60 | 205.9 | 0.00 | 0 | 0/16 |
| pairs-shuffled | keys-mix | 21.42 | 125.4 | 0.00 | 0 | 0/16 |
| pairs-shuffled | keys-cache | 21.62 | 126.9 | 0.00 | 0 | 0/16 |
| pairs-shuffled | v45 | 21.30 | 125.2 | 0.00 | 0 | 0/16 |

[mix46](mix46-stats.csv)
