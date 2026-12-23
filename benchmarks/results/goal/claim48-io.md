### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v47 | 28.05 | 128.1 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 58.62 | 227.9 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | claim-base | 27.34 | 128.4 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | claim-both | 28.09 | 128.7 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v47 | 12.87 | 57.9 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 34.14 | 143.5 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | claim-base | 12.91 | 58.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | claim-both | 13.08 | 59.0 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v47 | 268.29 | 1963.7 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 432.48 | 3311.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | claim-base | 263.27 | 1921.2 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | claim-both | 260.48 | 1885.6 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 288.19 | 2119.7 | 0.00 | 0 | 2/24 |
| Q13 phrase ranking | DuckDB | 491.12 | 3783.6 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | claim-base | 281.06 | 2035.2 | 0.00 | 0 | 2/24 |
| Q13 phrase ranking | claim-both | 272.14 | 1939.1 | 0.00 | 0 | 0/24 |
| report-Q15-100 | v47 | 394.13 | 2879.5 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 639.84 | 4950.2 | 0.00 | 0 | 0/24 |
| report-Q15-100 | claim-base | 382.13 | 2777.6 | 0.00 | 0 | 0/24 |
| report-Q15-100 | claim-both | 397.17 | 2906.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 49.35 | 242.6 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 58.04 | 373.0 | 0.00 | 0 | 0/24 |
| report-Q15-8 | claim-base | 48.62 | 252.5 | 0.00 | 0 | 0/24 |
| report-Q15-8 | claim-both | 48.37 | 251.8 | 0.00 | 0 | 0/24 |
| mix-high | v47 | 17.17 | 104.4 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 11.94 | 67.6 | 0.00 | 0 | 0/24 |
| mix-high | claim-base | 18.36 | 110.1 | 0.00 | 0 | 0/24 |
| mix-high | claim-both | 17.15 | 101.8 | 0.00 | 0 | 0/24 |
| mix-dense | v47 | 10.59 | 68.4 | 0.00 | 0 | 0/24 |
| mix-dense | DuckDB | 5.48 | 25.4 | 0.00 | 0 | 0/24 |
| mix-dense | claim-base | 10.73 | 67.8 | 0.00 | 0 | 0/24 |
| mix-dense | claim-both | 10.79 | 68.9 | 0.00 | 0 | 0/24 |
| mix-low | v47 | 18.78 | 105.3 | 0.00 | 0 | 0/24 |
| mix-low | DuckDB | 12.58 | 73.0 | 0.00 | 0 | 0/24 |
| mix-low | claim-base | 17.44 | 107.7 | 0.00 | 0 | 0/24 |
| mix-low | claim-both | 18.40 | 107.1 | 0.00 | 0 | 0/24 |
| mix-long | v47 | 17.21 | 103.6 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 18.11 | 104.2 | 0.00 | 0 | 0/24 |
| mix-long | claim-base | 16.85 | 100.7 | 0.00 | 0 | 0/24 |
| mix-long | claim-both | 17.40 | 101.0 | 0.00 | 0 | 0/24 |
| mix-many | v47 | 19.28 | 116.6 | 0.00 | 0 | 0/24 |
| mix-many | DuckDB | 12.77 | 74.3 | 0.00 | 0 | 0/24 |
| mix-many | claim-base | 18.99 | 114.7 | 0.00 | 0 | 0/24 |
| mix-many | claim-both | 18.18 | 109.6 | 0.00 | 0 | 0/24 |
| mix-both | v47 | 16.86 | 99.0 | 0.00 | 0 | 0/24 |
| mix-both | DuckDB | 10.96 | 63.4 | 0.00 | 0 | 0/24 |
| mix-both | claim-base | 16.74 | 95.0 | 0.00 | 0 | 0/24 |
| mix-both | claim-both | 15.45 | 87.4 | 0.00 | 0 | 0/24 |
| composite-one | v47 | 21.41 | 136.2 | 0.00 | 0 | 0/24 |
| composite-one | DuckDB | 22.15 | 134.4 | 0.00 | 0 | 0/24 |
| composite-one | claim-base | 21.38 | 137.1 | 0.00 | 0 | 0/24 |
| composite-one | claim-both | 20.09 | 130.4 | 0.00 | 0 | 0/24 |
| composite-sparse | v47 | 5.25 | 30.4 | 0.00 | 0 | 0/24 |
| composite-sparse | DuckDB | 6.08 | 30.4 | 0.00 | 0 | 0/24 |
| composite-sparse | claim-base | 5.26 | 30.6 | 0.00 | 0 | 0/24 |
| composite-sparse | claim-both | 5.54 | 31.2 | 0.00 | 0 | 0/24 |
| composite-wide | v47 | 26.85 | 151.4 | 0.00 | 0 | 0/24 |
| composite-wide | DuckDB | 19.03 | 119.5 | 0.00 | 0 | 0/24 |
| composite-wide | claim-base | 26.03 | 156.3 | 0.00 | 0 | 0/24 |
| composite-wide | claim-both | 25.64 | 146.5 | 0.00 | 0 | 0/24 |
| composite-hot | v47 | 6.66 | 42.1 | 0.00 | 0 | 0/24 |
| composite-hot | DuckDB | 7.62 | 40.0 | 0.00 | 0 | 0/24 |
| composite-hot | claim-base | 6.43 | 41.4 | 0.00 | 0 | 0/24 |
| composite-hot | claim-both | 6.63 | 41.6 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 433.65 | 3107.6 | 0.00 | 0 | 0/24 |
| report-Q14-100 | DuckDB | 1087.30 | 8416.9 | 1.01 | 0 | 13/24 |
| report-Q14-100 | claim-base | 467.48 | 3397.8 | 0.00 | 0 | 0/24 |
| report-Q14-100 | claim-both | 454.90 | 3348.7 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 50.54 | 360.5 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 135.47 | 1006.4 | 0.00 | 0 | 1/24 |
| report-Q11-100 | claim-base | 52.62 | 357.6 | 0.00 | 0 | 0/24 |
| report-Q11-100 | claim-both | 53.07 | 369.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | v47 | 250.80 | 1681.7 | 0.00 | 0 | 0/24 |
| report-Q9-100 | DuckDB | 478.92 | 3704.8 | 0.00 | 0 | 0/24 |
| report-Q9-100 | claim-base | 242.38 | 1654.0 | 0.00 | 0 | 0/24 |
| report-Q9-100 | claim-both | 242.27 | 1647.9 | 0.00 | 0 | 0/24 |
| self-many-group | v47 | 50.85 | 346.4 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 46.67 | 323.5 | 0.00 | 0 | 0/24 |
| self-many-group | claim-base | 49.79 | 341.7 | 0.00 | 0 | 0/24 |
| self-many-group | claim-both | 49.87 | 339.7 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 116.28 | 693.4 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 157.47 | 1047.2 | 0.00 | 0 | 0/24 |
| exact-URL-8 | claim-base | 119.00 | 694.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | claim-both | 123.08 | 714.4 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 10.13 | 59.9 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 19.80 | 118.7 | 0.00 | 0 | 0/24 |
| distinct-hot | claim-base | 10.14 | 56.9 | 0.00 | 0 | 0/24 |
| distinct-hot | claim-both | 9.94 | 58.2 | 0.00 | 0 | 0/24 |
| pairs-runs | v47 | 7.65 | 42.5 | 0.00 | 0 | 0/24 |
| pairs-runs | DuckDB | 17.26 | 110.8 | 0.00 | 0 | 0/24 |
| pairs-runs | claim-base | 7.76 | 43.7 | 0.00 | 0 | 0/24 |
| pairs-runs | claim-both | 7.64 | 41.4 | 0.00 | 0 | 0/24 |
| pairs-taxi | v47 | 188.44 | 1208.7 | 0.00 | 0 | 0/24 |
| pairs-taxi | DuckDB | 112.95 | 828.8 | 0.00 | 0 | 0/24 |
| pairs-taxi | claim-base | 195.20 | 1262.2 | 0.00 | 0 | 0/24 |
| pairs-taxi | claim-both | 191.30 | 1227.6 | 0.00 | 0 | 0/24 |

[claim48-a](claim48-a-stats.csv) · [claim48-b](claim48-b-stats.csv)
