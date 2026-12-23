### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| report-Q15-100 | DuckDB | 762.09 | 5874.9 | 0.00 | 0 | 0/8 |
| report-Q15-100 | keys-mix64 | 466.30 | 3205.8 | 0.00 | 0 | 0/8 |
| report-Q15-100 | keys-mix | 461.77 | 3168.4 | 0.00 | 0 | 0/8 |
| report-Q15-100 | v45 | 523.74 | 3656.3 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 63.96 | 428.0 | 0.00 | 0 | 0/8 |
| report-Q15-8 | keys-mix64 | 59.48 | 307.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | keys-mix | 57.12 | 304.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | v45 | 57.48 | 300.9 | 0.00 | 0 | 0/8 |
| composite-sparse | DuckDB | 6.36 | 29.5 | 0.00 | 0 | 0/8 |
| composite-sparse | keys-mix64 | 6.33 | 37.0 | 0.00 | 0 | 0/8 |
| composite-sparse | keys-mix | 6.01 | 35.2 | 0.00 | 0 | 0/8 |
| composite-sparse | v45 | 6.06 | 35.0 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 16.88 | 107.9 | 0.00 | 0 | 0/8 |
| composite-one | keys-mix64 | 21.04 | 135.2 | 0.00 | 0 | 0/8 |
| composite-one | keys-mix | 19.68 | 130.5 | 0.00 | 0 | 0/8 |
| composite-one | v45 | 19.71 | 131.3 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 18.19 | 116.4 | 0.00 | 0 | 0/8 |
| composite-wide | keys-mix64 | 25.99 | 152.6 | 0.00 | 0 | 0/8 |
| composite-wide | keys-mix | 25.44 | 150.4 | 0.00 | 0 | 0/8 |
| composite-wide | v45 | 31.16 | 182.3 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 7.15 | 38.0 | 0.00 | 0 | 0/8 |
| composite-hot | keys-mix64 | 5.62 | 37.0 | 0.00 | 0 | 0/8 |
| composite-hot | keys-mix | 5.94 | 39.6 | 0.00 | 0 | 0/8 |
| composite-hot | v45 | 5.58 | 37.1 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 18.82 | 106.4 | 0.00 | 0 | 0/8 |
| mix-long | keys-mix64 | 18.34 | 113.6 | 0.00 | 0 | 0/8 |
| mix-long | keys-mix | 17.02 | 96.5 | 0.00 | 0 | 0/8 |
| mix-long | v45 | 17.44 | 101.6 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 10.53 | 57.3 | 0.00 | 0 | 0/8 |
| mix-both | keys-mix64 | 17.98 | 100.0 | 0.00 | 0 | 0/8 |
| mix-both | keys-mix | 15.28 | 87.5 | 0.00 | 0 | 0/8 |
| mix-both | v45 | 15.42 | 89.8 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 11.62 | 64.2 | 0.00 | 0 | 0/8 |
| mix-high | keys-mix64 | 15.83 | 95.9 | 0.00 | 0 | 0/8 |
| mix-high | keys-mix | 15.57 | 92.7 | 0.00 | 0 | 0/8 |
| mix-high | v45 | 16.21 | 94.8 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 10.96 | 62.9 | 0.00 | 0 | 0/8 |
| mix-low | keys-mix64 | 15.27 | 89.3 | 0.00 | 0 | 0/8 |
| mix-low | keys-mix | 15.05 | 87.6 | 0.00 | 0 | 0/8 |
| mix-low | v45 | 14.78 | 87.9 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 5.62 | 26.2 | 0.00 | 0 | 0/8 |
| mix-dense | keys-mix64 | 10.80 | 68.6 | 0.00 | 0 | 0/8 |
| mix-dense | keys-mix | 10.63 | 69.2 | 0.00 | 0 | 0/8 |
| mix-dense | v45 | 11.29 | 73.0 | 0.00 | 0 | 0/8 |

[mixconfirm46](mixconfirm46-stats.csv)
