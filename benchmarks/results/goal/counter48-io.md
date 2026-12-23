### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 63.76 | 260.5 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | counter-wide | 30.58 | 143.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | counter-half | 30.76 | 148.7 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | counter-two | 30.56 | 148.6 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 32.52 | 151.6 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 38.32 | 167.2 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | counter-wide | 15.13 | 66.3 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | counter-half | 14.10 | 65.7 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | counter-two | 14.14 | 64.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 15.09 | 69.2 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 453.34 | 3482.1 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | counter-wide | 282.12 | 2031.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | counter-half | 282.88 | 2067.2 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | counter-two | 295.06 | 2123.0 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 289.16 | 2118.4 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 518.14 | 3959.6 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | counter-wide | 311.15 | 2267.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | counter-half | 297.10 | 2152.7 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | counter-two | 318.79 | 2313.7 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 310.40 | 2289.4 | 0.00 | 0 | 0/40 |
| report-Q15-100 | DuckDB | 688.11 | 5313.1 | 0.00 | 0 | 0/40 |
| report-Q15-100 | counter-wide | 513.03 | 3790.6 | 0.00 | 0 | 0/40 |
| report-Q15-100 | counter-half | 460.71 | 3335.6 | 0.00 | 0 | 1/40 |
| report-Q15-100 | counter-two | 456.67 | 3375.7 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 445.25 | 3307.0 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 63.88 | 411.7 | 0.00 | 0 | 0/40 |
| report-Q15-8 | counter-wide | 50.75 | 272.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | counter-half | 51.99 | 273.1 | 0.00 | 0 | 0/40 |
| report-Q15-8 | counter-two | 50.81 | 271.2 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 50.14 | 270.0 | 0.00 | 0 | 0/40 |
| mix-high | DuckDB | 13.84 | 75.5 | 0.00 | 0 | 0/40 |
| mix-high | counter-wide | 18.82 | 115.1 | 0.00 | 0 | 0/40 |
| mix-high | counter-half | 18.43 | 112.5 | 0.00 | 0 | 0/40 |
| mix-high | counter-two | 18.85 | 115.1 | 0.00 | 0 | 0/40 |
| mix-high | v47 | 17.75 | 103.6 | 0.00 | 0 | 0/40 |
| mix-dense | DuckDB | 6.76 | 30.8 | 0.00 | 0 | 0/40 |
| mix-dense | counter-wide | 11.27 | 71.9 | 0.00 | 0 | 0/40 |
| mix-dense | counter-half | 12.08 | 76.3 | 0.00 | 0 | 0/40 |
| mix-dense | counter-two | 11.36 | 72.0 | 0.00 | 0 | 0/40 |
| mix-dense | v47 | 12.00 | 75.5 | 0.00 | 0 | 0/40 |
| mix-low | DuckDB | 14.06 | 77.0 | 0.00 | 0 | 0/40 |
| mix-low | counter-wide | 21.84 | 139.3 | 0.00 | 0 | 0/40 |
| mix-low | counter-half | 19.43 | 114.1 | 0.00 | 0 | 0/40 |
| mix-low | counter-two | 20.35 | 124.5 | 0.00 | 0 | 0/40 |
| mix-low | v47 | 20.11 | 124.3 | 0.00 | 0 | 0/40 |
| mix-long | DuckDB | 18.53 | 109.2 | 0.00 | 0 | 0/40 |
| mix-long | counter-wide | 18.06 | 109.0 | 0.00 | 0 | 0/40 |
| mix-long | counter-half | 18.06 | 106.4 | 0.00 | 0 | 0/40 |
| mix-long | counter-two | 17.56 | 105.9 | 0.00 | 0 | 0/40 |
| mix-long | v47 | 18.01 | 109.3 | 0.00 | 0 | 0/40 |
| mix-many | DuckDB | 14.23 | 77.5 | 0.00 | 0 | 0/40 |
| mix-many | counter-wide | 20.07 | 119.4 | 0.00 | 0 | 0/40 |
| mix-many | counter-half | 20.02 | 119.6 | 0.00 | 0 | 0/40 |
| mix-many | counter-two | 19.63 | 116.6 | 0.00 | 0 | 0/40 |
| mix-many | v47 | 20.05 | 123.3 | 0.00 | 0 | 0/40 |
| mix-both | DuckDB | 13.60 | 72.4 | 0.00 | 0 | 0/40 |
| mix-both | counter-wide | 19.57 | 116.8 | 0.00 | 0 | 0/40 |
| mix-both | counter-half | 19.47 | 120.3 | 0.00 | 0 | 0/40 |
| mix-both | counter-two | 18.35 | 112.5 | 0.00 | 0 | 0/40 |
| mix-both | v47 | 19.94 | 121.3 | 0.00 | 0 | 0/40 |
| composite-one | DuckDB | 21.82 | 136.1 | 0.00 | 0 | 0/40 |
| composite-one | counter-wide | 22.01 | 144.1 | 0.00 | 0 | 0/40 |
| composite-one | counter-half | 21.98 | 142.1 | 0.00 | 0 | 0/40 |
| composite-one | counter-two | 21.71 | 142.3 | 0.00 | 0 | 0/40 |
| composite-one | v47 | 20.93 | 135.8 | 0.00 | 0 | 0/40 |
| composite-sparse | DuckDB | 6.42 | 30.1 | 0.00 | 0 | 0/40 |
| composite-sparse | counter-wide | 5.75 | 32.5 | 0.00 | 0 | 0/40 |
| composite-sparse | counter-half | 5.68 | 32.3 | 0.00 | 0 | 0/40 |
| composite-sparse | counter-two | 5.64 | 32.5 | 0.00 | 0 | 0/40 |
| composite-sparse | v47 | 5.59 | 32.2 | 0.00 | 0 | 0/40 |
| composite-wide | DuckDB | 20.56 | 128.1 | 0.00 | 0 | 0/40 |
| composite-wide | counter-wide | 31.58 | 188.4 | 0.00 | 0 | 0/40 |
| composite-wide | counter-half | 29.49 | 175.0 | 0.00 | 0 | 0/40 |
| composite-wide | counter-two | 28.58 | 167.5 | 0.00 | 0 | 0/40 |
| composite-wide | v47 | 28.84 | 168.3 | 0.00 | 0 | 0/40 |
| composite-hot | DuckDB | 8.38 | 43.9 | 0.00 | 0 | 0/40 |
| composite-hot | counter-wide | 6.66 | 40.6 | 0.00 | 0 | 0/40 |
| composite-hot | counter-half | 6.58 | 40.7 | 0.00 | 0 | 0/40 |
| composite-hot | counter-two | 6.51 | 39.7 | 0.00 | 0 | 0/40 |
| composite-hot | v47 | 7.04 | 45.0 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 1560.88 | 11986.9 | 6.44 | 0 | 29/40 |
| report-Q14-100 | counter-wide | 576.45 | 4244.1 | 0.00 | 0 | 1/40 |
| report-Q14-100 | counter-half | 645.43 | 4761.4 | 0.00 | 0 | 1/40 |
| report-Q14-100 | counter-two | 569.94 | 4093.7 | 0.00 | 0 | 1/40 |
| report-Q14-100 | v47 | 594.42 | 4324.1 | 0.00 | 0 | 0/40 |
| report-Q11-100 | DuckDB | 141.26 | 1051.5 | 0.00 | 0 | 1/40 |
| report-Q11-100 | counter-wide | 60.16 | 432.1 | 0.00 | 0 | 0/40 |
| report-Q11-100 | counter-half | 63.03 | 450.9 | 0.00 | 0 | 0/40 |
| report-Q11-100 | counter-two | 61.28 | 435.7 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 57.85 | 415.7 | 0.00 | 0 | 0/40 |
| report-Q9-100 | DuckDB | 559.96 | 4305.9 | 0.00 | 0 | 0/40 |
| report-Q9-100 | counter-wide | 299.53 | 2085.6 | 0.00 | 0 | 0/40 |
| report-Q9-100 | counter-half | 268.96 | 1852.8 | 0.00 | 0 | 0/40 |
| report-Q9-100 | counter-two | 257.80 | 1774.2 | 0.00 | 0 | 0/40 |
| report-Q9-100 | v47 | 335.49 | 2335.6 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 52.44 | 354.8 | 0.00 | 0 | 0/40 |
| self-many-group | counter-wide | 54.49 | 366.8 | 0.00 | 0 | 0/40 |
| self-many-group | counter-half | 52.56 | 354.9 | 0.00 | 0 | 0/40 |
| self-many-group | counter-two | 51.49 | 351.1 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 52.94 | 366.2 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 181.01 | 1242.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | counter-wide | 142.70 | 898.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | counter-half | 137.72 | 854.9 | 0.00 | 0 | 0/40 |
| exact-URL-8 | counter-two | 132.42 | 834.9 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 124.43 | 764.1 | 0.00 | 0 | 0/40 |
| distinct-hot | DuckDB | 19.80 | 123.5 | 0.00 | 0 | 0/40 |
| distinct-hot | counter-wide | 9.95 | 58.0 | 0.00 | 0 | 0/40 |
| distinct-hot | counter-half | 9.97 | 58.4 | 0.00 | 0 | 0/40 |
| distinct-hot | counter-two | 9.79 | 57.0 | 0.00 | 0 | 0/40 |
| distinct-hot | v47 | 10.09 | 57.7 | 0.00 | 0 | 0/40 |
| pairs-runs | DuckDB | 18.31 | 119.6 | 0.00 | 0 | 0/40 |
| pairs-runs | counter-wide | 8.67 | 49.0 | 0.00 | 0 | 0/40 |
| pairs-runs | counter-half | 8.43 | 48.6 | 0.00 | 0 | 0/40 |
| pairs-runs | counter-two | 8.77 | 49.1 | 0.00 | 0 | 0/40 |
| pairs-runs | v47 | 8.50 | 47.9 | 0.00 | 0 | 0/40 |
| pairs-taxi | DuckDB | 128.67 | 952.8 | 0.00 | 0 | 0/40 |
| pairs-taxi | counter-wide | 227.70 | 1498.0 | 0.00 | 0 | 0/40 |
| pairs-taxi | counter-half | 225.65 | 1449.7 | 0.00 | 0 | 0/40 |
| pairs-taxi | counter-two | 264.74 | 1809.7 | 0.00 | 0 | 0/40 |
| pairs-taxi | v47 | 242.32 | 1606.4 | 0.00 | 0 | 0/40 |

[counter48-a](counter48-a-stats.csv) · [counter48-b](counter48-b-stats.csv)
