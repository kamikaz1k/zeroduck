### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| mix-dense | DuckDB | 6.20 | 28.6 | 0.00 | 0 | 0/10 |
| mix-dense | keys-mix | 11.36 | 73.6 | 0.00 | 0 | 0/10 |
| mix-dense | keys-mix64 | 11.07 | 73.6 | 0.00 | 0 | 0/10 |
| mix-dense | keys-cache | 11.07 | 70.4 | 0.00 | 0 | 0/10 |
| mix-dense | v45 | 10.34 | 67.6 | 0.00 | 0 | 0/10 |
| mix-low | DuckDB | 11.24 | 63.8 | 0.00 | 0 | 0/10 |
| mix-low | keys-mix | 16.36 | 97.4 | 0.00 | 0 | 0/10 |
| mix-low | keys-mix64 | 16.03 | 93.3 | 0.00 | 0 | 0/10 |
| mix-low | keys-cache | 16.26 | 97.7 | 0.00 | 0 | 0/10 |
| mix-low | v45 | 15.39 | 88.6 | 0.00 | 0 | 0/10 |
| mix-high | DuckDB | 12.14 | 65.3 | 0.00 | 0 | 0/10 |
| mix-high | keys-mix | 15.19 | 90.6 | 0.00 | 0 | 0/10 |
| mix-high | keys-mix64 | 15.99 | 96.3 | 0.00 | 0 | 0/10 |
| mix-high | keys-cache | 15.72 | 91.2 | 0.00 | 0 | 0/10 |
| mix-high | v45 | 16.06 | 92.3 | 0.00 | 0 | 0/10 |
| mix-both | DuckDB | 10.12 | 58.2 | 0.00 | 0 | 0/10 |
| mix-both | keys-mix | 14.45 | 85.3 | 0.00 | 0 | 0/10 |
| mix-both | keys-mix64 | 14.98 | 87.9 | 0.00 | 0 | 0/10 |
| mix-both | keys-cache | 14.73 | 87.2 | 0.00 | 0 | 0/10 |
| mix-both | v45 | 14.61 | 86.6 | 0.00 | 0 | 0/10 |
| mix-long | DuckDB | 15.41 | 95.8 | 0.00 | 0 | 0/10 |
| mix-long | keys-mix | 15.69 | 92.1 | 0.00 | 0 | 0/10 |
| mix-long | keys-mix64 | 15.51 | 91.1 | 0.00 | 0 | 0/10 |
| mix-long | keys-cache | 15.29 | 90.0 | 0.00 | 0 | 0/10 |
| mix-long | v45 | 15.39 | 90.2 | 0.00 | 0 | 0/10 |
| composite-hot | DuckDB | 7.01 | 37.5 | 0.00 | 0 | 0/10 |
| composite-hot | keys-mix | 5.80 | 38.5 | 0.00 | 0 | 0/10 |
| composite-hot | keys-mix64 | 5.57 | 37.5 | 0.00 | 0 | 0/10 |
| composite-hot | keys-cache | 5.72 | 37.4 | 0.00 | 0 | 0/10 |
| composite-hot | v45 | 5.51 | 36.4 | 0.00 | 0 | 0/10 |
| composite-wide | DuckDB | 17.82 | 110.5 | 0.00 | 0 | 0/10 |
| composite-wide | keys-mix | 23.77 | 140.1 | 0.00 | 0 | 0/10 |
| composite-wide | keys-mix64 | 24.62 | 141.1 | 0.00 | 0 | 0/10 |
| composite-wide | keys-cache | 35.07 | 202.8 | 0.00 | 0 | 0/10 |
| composite-wide | v45 | 28.08 | 164.7 | 0.00 | 0 | 0/10 |
| composite-one | DuckDB | 17.43 | 111.4 | 0.00 | 0 | 0/10 |
| composite-one | keys-mix | 20.97 | 135.6 | 0.00 | 0 | 0/10 |
| composite-one | keys-mix64 | 21.42 | 138.8 | 0.00 | 0 | 0/10 |
| composite-one | keys-cache | 20.35 | 134.2 | 0.00 | 0 | 0/10 |
| composite-one | v45 | 20.26 | 132.6 | 0.00 | 0 | 0/10 |
| composite-sparse | DuckDB | 5.76 | 27.7 | 0.00 | 0 | 0/10 |
| composite-sparse | keys-mix | 5.80 | 33.4 | 0.00 | 0 | 0/10 |
| composite-sparse | keys-mix64 | 5.66 | 32.9 | 0.00 | 0 | 0/10 |
| composite-sparse | keys-cache | 6.01 | 34.0 | 0.00 | 0 | 0/10 |
| composite-sparse | v45 | 5.78 | 33.3 | 0.00 | 0 | 0/10 |
| report-Q15-8 | DuckDB | 68.32 | 424.2 | 0.00 | 0 | 0/10 |
| report-Q15-8 | keys-mix | 57.54 | 288.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | keys-mix64 | 55.74 | 282.0 | 0.00 | 0 | 0/10 |
| report-Q15-8 | keys-cache | 55.61 | 295.7 | 0.00 | 0 | 0/10 |
| report-Q15-8 | v45 | 57.69 | 302.1 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 682.53 | 5297.1 | 0.00 | 0 | 1/10 |
| report-Q15-100 | keys-mix | 453.41 | 3167.3 | 0.00 | 0 | 1/10 |
| report-Q15-100 | keys-mix64 | 424.61 | 2920.0 | 0.00 | 0 | 1/10 |
| report-Q15-100 | keys-cache | 451.15 | 3069.6 | 0.00 | 0 | 2/10 |
| report-Q15-100 | v45 | 446.56 | 3057.2 | 0.00 | 0 | 1/10 |

[mixed46c](mixed46c-stats.csv)
