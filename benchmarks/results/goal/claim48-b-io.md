### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 28.15 | 129.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 58.95 | 230.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | claim-both | 28.28 | 134.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | claim-base | 27.28 | 126.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v47 | 13.17 | 59.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 34.63 | 143.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | claim-both | 13.29 | 60.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | claim-base | 13.01 | 59.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v47 | 254.17 | 1824.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 426.30 | 3274.7 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | claim-both | 260.22 | 1873.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | claim-base | 276.56 | 2013.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 278.58 | 2029.4 | 0.00 | 0 | 2/12 |
| Q13 phrase ranking | DuckDB | 445.30 | 3413.0 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | claim-both | 276.26 | 1975.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | claim-base | 281.06 | 2035.2 | 0.00 | 0 | 2/12 |
| pairs-taxi | v47 | 202.59 | 1296.7 | 0.00 | 0 | 0/12 |
| pairs-taxi | DuckDB | 118.85 | 855.9 | 0.00 | 0 | 0/12 |
| pairs-taxi | claim-both | 191.30 | 1241.5 | 0.00 | 0 | 0/12 |
| pairs-taxi | claim-base | 200.69 | 1314.8 | 0.00 | 0 | 0/12 |
| pairs-runs | v47 | 7.98 | 44.8 | 0.00 | 0 | 0/12 |
| pairs-runs | DuckDB | 18.45 | 122.2 | 0.00 | 0 | 0/12 |
| pairs-runs | claim-both | 7.64 | 41.5 | 0.00 | 0 | 0/12 |
| pairs-runs | claim-base | 7.96 | 46.0 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 11.22 | 67.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 22.62 | 145.3 | 0.00 | 0 | 0/12 |
| distinct-hot | claim-both | 11.86 | 64.7 | 0.00 | 0 | 0/12 |
| distinct-hot | claim-base | 12.04 | 67.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 109.71 | 667.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 148.50 | 1021.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | claim-both | 118.25 | 711.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | claim-base | 116.60 | 694.6 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 54.29 | 388.0 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 59.74 | 392.3 | 0.00 | 0 | 0/12 |
| self-many-group | claim-both | 56.54 | 389.0 | 0.00 | 0 | 0/12 |
| self-many-group | claim-base | 54.88 | 370.5 | 0.00 | 0 | 0/12 |
| report-Q9-100 | v47 | 240.14 | 1637.6 | 0.00 | 0 | 0/12 |
| report-Q9-100 | DuckDB | 467.39 | 3589.7 | 0.00 | 0 | 0/12 |
| report-Q9-100 | claim-both | 234.09 | 1595.4 | 0.00 | 0 | 0/12 |
| report-Q9-100 | claim-base | 250.38 | 1701.7 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 49.71 | 351.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 128.20 | 944.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | claim-both | 51.48 | 359.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | claim-base | 49.41 | 348.9 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 453.02 | 3292.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 1180.93 | 8926.1 | 0.12 | 0 | 6/12 |
| report-Q14-100 | claim-both | 399.09 | 2858.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | claim-base | 521.83 | 3487.0 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 7.20 | 46.2 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 8.04 | 43.5 | 0.00 | 0 | 0/12 |
| composite-hot | claim-both | 7.52 | 46.0 | 0.00 | 0 | 0/12 |
| composite-hot | claim-base | 6.99 | 44.3 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 26.30 | 150.0 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 18.27 | 117.6 | 0.00 | 0 | 0/12 |
| composite-wide | claim-both | 25.54 | 144.0 | 0.00 | 0 | 0/12 |
| composite-wide | claim-base | 25.47 | 147.0 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 6.03 | 34.4 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 6.94 | 34.2 | 0.00 | 0 | 0/12 |
| composite-sparse | claim-both | 5.96 | 33.7 | 0.00 | 0 | 0/12 |
| composite-sparse | claim-base | 5.73 | 31.7 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 22.45 | 142.1 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 24.91 | 153.3 | 0.00 | 0 | 0/12 |
| composite-one | claim-both | 20.68 | 134.4 | 0.00 | 0 | 0/12 |
| composite-one | claim-base | 23.44 | 146.6 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 20.23 | 124.1 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 13.46 | 74.7 | 0.00 | 0 | 0/12 |
| mix-both | claim-both | 17.62 | 107.1 | 0.00 | 0 | 0/12 |
| mix-both | claim-base | 20.24 | 123.2 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 19.28 | 117.9 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 12.72 | 72.6 | 0.00 | 0 | 0/12 |
| mix-many | claim-both | 17.91 | 105.8 | 0.00 | 0 | 0/12 |
| mix-many | claim-base | 19.71 | 116.9 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 17.34 | 103.8 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 18.11 | 103.5 | 0.00 | 0 | 0/12 |
| mix-long | claim-both | 17.71 | 101.5 | 0.00 | 0 | 0/12 |
| mix-long | claim-base | 17.93 | 107.2 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 17.44 | 97.5 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 11.11 | 64.1 | 0.00 | 0 | 0/12 |
| mix-low | claim-both | 16.80 | 100.2 | 0.00 | 0 | 0/12 |
| mix-low | claim-base | 15.70 | 92.4 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 10.63 | 68.2 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 5.28 | 24.7 | 0.00 | 0 | 0/12 |
| mix-dense | claim-both | 10.47 | 67.2 | 0.00 | 0 | 0/12 |
| mix-dense | claim-base | 10.56 | 67.6 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 16.54 | 98.3 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 10.71 | 61.2 | 0.00 | 0 | 0/12 |
| mix-high | claim-both | 15.97 | 92.5 | 0.00 | 0 | 0/12 |
| mix-high | claim-base | 16.91 | 101.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 50.35 | 259.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 59.36 | 381.7 | 0.00 | 0 | 0/12 |
| report-Q15-8 | claim-both | 50.38 | 258.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | claim-base | 49.98 | 258.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 393.14 | 2849.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 639.84 | 4950.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | claim-both | 361.01 | 2664.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | claim-base | 366.50 | 2669.1 | 0.00 | 0 | 0/12 |

[claim48-b](claim48-b-stats.csv)
