### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 28.05 | 125.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 58.03 | 220.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | claim-base | 27.46 | 128.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | claim-both | 27.50 | 125.0 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 12.61 | 57.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 33.26 | 143.4 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | claim-base | 12.87 | 57.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | claim-both | 12.90 | 58.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 317.23 | 2354.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 481.81 | 3663.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | claim-base | 261.31 | 1918.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | claim-both | 260.48 | 1890.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 294.29 | 2187.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 541.82 | 4135.8 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | claim-base | 277.03 | 2023.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | claim-both | 260.25 | 1918.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 405.74 | 2998.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 637.24 | 4875.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | claim-base | 391.49 | 2832.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | claim-both | 499.98 | 3765.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 47.47 | 239.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 56.76 | 369.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | claim-base | 48.06 | 241.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | claim-both | 47.40 | 240.4 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 19.39 | 117.9 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 13.37 | 76.8 | 0.00 | 0 | 0/12 |
| mix-high | claim-base | 21.09 | 126.0 | 0.00 | 0 | 0/12 |
| mix-high | claim-both | 18.43 | 106.0 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 10.59 | 68.4 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 5.66 | 25.9 | 0.00 | 0 | 0/12 |
| mix-dense | claim-base | 11.49 | 69.9 | 0.00 | 0 | 0/12 |
| mix-dense | claim-both | 11.10 | 71.9 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 22.54 | 138.5 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 16.62 | 94.1 | 0.00 | 0 | 0/12 |
| mix-low | claim-base | 30.55 | 197.6 | 0.00 | 0 | 0/12 |
| mix-low | claim-both | 19.38 | 119.1 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 16.43 | 99.7 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 18.15 | 110.2 | 0.00 | 0 | 0/12 |
| mix-long | claim-base | 16.66 | 99.0 | 0.00 | 0 | 0/12 |
| mix-long | claim-both | 16.87 | 99.9 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 19.36 | 114.7 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 12.77 | 74.8 | 0.00 | 0 | 0/12 |
| mix-many | claim-base | 18.86 | 113.3 | 0.00 | 0 | 0/12 |
| mix-many | claim-both | 18.18 | 112.3 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 15.30 | 88.6 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 9.41 | 54.4 | 0.00 | 0 | 0/12 |
| mix-both | claim-base | 15.24 | 89.4 | 0.00 | 0 | 0/12 |
| mix-both | claim-both | 14.73 | 84.7 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 19.26 | 126.6 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 19.61 | 120.3 | 0.00 | 0 | 0/12 |
| composite-one | claim-base | 20.36 | 129.6 | 0.00 | 0 | 0/12 |
| composite-one | claim-both | 18.70 | 126.0 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 5.03 | 28.8 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 5.69 | 28.0 | 0.00 | 0 | 0/12 |
| composite-sparse | claim-base | 5.09 | 28.8 | 0.00 | 0 | 0/12 |
| composite-sparse | claim-both | 5.25 | 30.2 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 26.96 | 152.9 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 19.45 | 119.5 | 0.00 | 0 | 0/12 |
| composite-wide | claim-base | 26.13 | 158.5 | 0.00 | 0 | 0/12 |
| composite-wide | claim-both | 25.74 | 148.0 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 6.20 | 40.1 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.28 | 39.3 | 0.00 | 0 | 0/12 |
| composite-hot | claim-base | 6.21 | 39.9 | 0.00 | 0 | 0/12 |
| composite-hot | claim-both | 6.25 | 39.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 403.09 | 2911.4 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1063.30 | 8193.4 | 2.93 | 0 | 7/12 |
| report-Q14-100 | claim-base | 453.88 | 3305.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | claim-both | 476.47 | 3440.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 52.47 | 372.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 143.01 | 1080.0 | 0.00 | 0 | 1/12 |
| report-Q11-100 | claim-base | 52.96 | 379.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | claim-both | 54.21 | 374.3 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 256.57 | 1729.2 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 490.26 | 3813.9 | 0.00 | 0 | 0/12 |
| report-Q9-100 | claim-base | 230.43 | 1546.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | claim-both | 295.22 | 2038.1 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 45.42 | 317.6 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 41.92 | 292.6 | 0.00 | 0 | 0/12 |
| self-many-group | claim-base | 47.32 | 326.3 | 0.00 | 0 | 0/12 |
| self-many-group | claim-both | 44.44 | 314.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 146.91 | 933.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 165.59 | 1108.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | claim-base | 120.97 | 701.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | claim-both | 127.26 | 717.5 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.53 | 54.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.39 | 112.2 | 0.00 | 0 | 0/12 |
| distinct-hot | claim-base | 9.55 | 54.3 | 0.00 | 0 | 0/12 |
| distinct-hot | claim-both | 9.80 | 54.8 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.54 | 42.5 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 16.77 | 108.0 | 0.00 | 0 | 0/12 |
| pairs-runs | claim-base | 7.72 | 42.6 | 0.00 | 0 | 0/12 |
| pairs-runs | claim-both | 7.64 | 41.3 | 0.00 | 0 | 0/12 |
| pairs-taxi | v47 | 182.00 | 1151.2 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 102.52 | 787.0 | 0.00 | 0 | 0/12 |
| pairs-taxi | claim-base | 192.02 | 1228.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | claim-both | 188.50 | 1186.4 | 0.00 | 0 | 0/12 |

[claim48-a](claim48-a-stats.csv)
