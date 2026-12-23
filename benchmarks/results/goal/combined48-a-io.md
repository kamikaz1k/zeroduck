### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 54.75 | 213.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | stream-direct | 26.18 | 120.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index | 25.95 | 118.3 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 26.42 | 120.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.32 | 118.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 37.83 | 157.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | stream-direct | 13.79 | 61.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index | 14.40 | 66.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 14.34 | 62.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.81 | 61.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 427.29 | 3275.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | stream-direct | 266.84 | 1937.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index | 254.82 | 1845.4 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 236.09 | 1705.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 263.14 | 1918.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 422.15 | 3247.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | stream-direct | 288.47 | 2037.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index | 265.48 | 1935.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 249.21 | 1808.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 269.32 | 1936.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 416.77 | 3234.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | stream-direct | 227.83 | 1471.3 | 0.00 | 0 | 1/20 |
| report-Q9-100 | direct-index | 196.08 | 1278.0 | 0.00 | 0 | 1/20 |
| report-Q9-100 | direct-index-next | 197.77 | 1333.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 241.93 | 1595.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 128.83 | 967.6 | 0.00 | 0 | 1/20 |
| report-Q11-100 | stream-direct | 51.54 | 364.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index | 52.22 | 378.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 53.06 | 382.1 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 54.26 | 382.8 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 882.96 | 6825.9 | 4.01 | 0 | 15/20 |
| report-Q14-100 | stream-direct | 391.91 | 2790.9 | 0.00 | 0 | 4/20 |
| report-Q14-100 | direct-index | 374.56 | 2705.4 | 0.00 | 0 | 0/20 |
| report-Q14-100 | direct-index-next | 346.62 | 2488.9 | 0.00 | 0 | 2/20 |
| report-Q14-100 | v47 | 412.36 | 2950.6 | 0.00 | 0 | 2/20 |
| report-Q15-100 | DuckDB | 573.16 | 4361.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | stream-direct | 360.20 | 2660.2 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index | 353.96 | 2578.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 405.63 | 2963.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 366.48 | 2705.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | DuckDB | 35.13 | 216.9 | 0.00 | 0 | 0/20 |
| report-Q9-8 | stream-direct | 30.11 | 154.1 | 0.00 | 0 | 0/20 |
| report-Q9-8 | direct-index | 26.76 | 133.8 | 0.00 | 0 | 0/20 |
| report-Q9-8 | direct-index-next | 27.18 | 134.6 | 0.00 | 0 | 0/20 |
| report-Q9-8 | v47 | 27.44 | 137.7 | 0.00 | 0 | 0/20 |
| report-Q11-8 | DuckDB | 15.72 | 82.4 | 0.00 | 0 | 0/20 |
| report-Q11-8 | stream-direct | 10.75 | 49.5 | 0.00 | 0 | 0/20 |
| report-Q11-8 | direct-index | 12.92 | 62.0 | 0.00 | 0 | 0/20 |
| report-Q11-8 | direct-index-next | 10.10 | 51.1 | 0.00 | 0 | 0/20 |
| report-Q11-8 | v47 | 11.02 | 51.6 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 78.37 | 512.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | stream-direct | 44.36 | 230.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | direct-index | 45.35 | 236.8 | 0.00 | 0 | 0/20 |
| report-Q14-8 | direct-index-next | 46.09 | 240.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 46.47 | 245.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 59.96 | 391.1 | 0.00 | 0 | 0/20 |
| report-Q15-8 | stream-direct | 47.00 | 237.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | direct-index | 47.16 | 238.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | direct-index-next | 47.91 | 238.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 49.07 | 250.0 | 0.00 | 0 | 0/20 |
| mix-high | DuckDB | 11.64 | 65.8 | 0.00 | 0 | 0/20 |
| mix-high | stream-direct | 15.26 | 90.8 | 0.00 | 0 | 0/20 |
| mix-high | direct-index | 15.17 | 89.8 | 0.00 | 0 | 0/20 |
| mix-high | direct-index-next | 15.47 | 91.0 | 0.00 | 0 | 0/20 |
| mix-high | v47 | 15.83 | 94.1 | 0.00 | 0 | 0/20 |
| mix-low | DuckDB | 12.32 | 66.9 | 0.00 | 0 | 0/20 |
| mix-low | stream-direct | 15.24 | 89.9 | 0.00 | 0 | 0/20 |
| mix-low | direct-index | 15.23 | 89.7 | 0.00 | 0 | 0/20 |
| mix-low | direct-index-next | 15.65 | 91.9 | 0.00 | 0 | 0/20 |
| mix-low | v47 | 15.70 | 93.0 | 0.00 | 0 | 0/20 |
| mix-dense | DuckDB | 5.97 | 27.6 | 0.00 | 0 | 0/20 |
| mix-dense | stream-direct | 10.86 | 68.2 | 0.00 | 0 | 0/20 |
| mix-dense | direct-index | 10.83 | 69.5 | 0.00 | 0 | 0/20 |
| mix-dense | direct-index-next | 11.27 | 71.8 | 0.00 | 0 | 0/20 |
| mix-dense | v47 | 10.84 | 67.5 | 0.00 | 0 | 0/20 |
| mix-long | DuckDB | 22.04 | 123.9 | 0.00 | 0 | 0/20 |
| mix-long | stream-direct | 19.87 | 116.8 | 0.00 | 0 | 0/20 |
| mix-long | direct-index | 27.89 | 184.6 | 0.00 | 0 | 0/20 |
| mix-long | direct-index-next | 23.22 | 140.8 | 0.00 | 0 | 0/20 |
| mix-long | v47 | 20.84 | 128.3 | 0.00 | 0 | 0/20 |
| mix-many | DuckDB | 14.29 | 80.2 | 0.00 | 0 | 0/20 |
| mix-many | stream-direct | 19.81 | 122.0 | 0.00 | 0 | 0/20 |
| mix-many | direct-index | 19.58 | 117.2 | 0.00 | 0 | 0/20 |
| mix-many | direct-index-next | 20.52 | 127.4 | 0.00 | 0 | 0/20 |
| mix-many | v47 | 19.54 | 122.3 | 0.00 | 0 | 0/20 |
| mix-both | DuckDB | 10.76 | 59.1 | 0.00 | 0 | 0/20 |
| mix-both | stream-direct | 15.35 | 88.9 | 0.00 | 0 | 0/20 |
| mix-both | direct-index | 15.40 | 89.0 | 0.00 | 0 | 0/20 |
| mix-both | direct-index-next | 15.80 | 93.2 | 0.00 | 0 | 0/20 |
| mix-both | v47 | 15.21 | 89.4 | 0.00 | 0 | 0/20 |
| composite-one | DuckDB | 20.36 | 125.3 | 0.00 | 0 | 0/20 |
| composite-one | stream-direct | 19.38 | 127.6 | 0.00 | 0 | 0/20 |
| composite-one | direct-index | 19.72 | 130.4 | 0.00 | 0 | 0/20 |
| composite-one | direct-index-next | 20.45 | 131.4 | 0.00 | 0 | 0/20 |
| composite-one | v47 | 20.72 | 136.9 | 0.00 | 0 | 0/20 |
| composite-sparse | DuckDB | 6.79 | 32.3 | 0.00 | 0 | 0/20 |
| composite-sparse | stream-direct | 5.48 | 31.9 | 0.00 | 0 | 0/20 |
| composite-sparse | direct-index | 5.38 | 31.6 | 0.00 | 0 | 0/20 |
| composite-sparse | direct-index-next | 5.64 | 31.8 | 0.00 | 0 | 0/20 |
| composite-sparse | v47 | 5.53 | 31.0 | 0.00 | 0 | 0/20 |
| composite-hot | DuckDB | 7.27 | 37.7 | 0.00 | 0 | 0/20 |
| composite-hot | stream-direct | 5.79 | 38.4 | 0.00 | 0 | 0/20 |
| composite-hot | direct-index | 5.92 | 39.2 | 0.00 | 0 | 0/20 |
| composite-hot | direct-index-next | 5.81 | 38.0 | 0.00 | 0 | 0/20 |
| composite-hot | v47 | 5.88 | 38.6 | 0.00 | 0 | 0/20 |
| composite-wide | DuckDB | 19.12 | 119.9 | 0.00 | 0 | 0/20 |
| composite-wide | stream-direct | 26.38 | 152.9 | 0.00 | 0 | 0/20 |
| composite-wide | direct-index | 27.06 | 157.8 | 0.00 | 0 | 0/20 |
| composite-wide | direct-index-next | 25.57 | 149.2 | 0.00 | 0 | 0/20 |
| composite-wide | v47 | 25.50 | 148.4 | 0.00 | 0 | 0/20 |
| distinct-one | DuckDB | 30.89 | 207.3 | 0.00 | 0 | 0/20 |
| distinct-one | stream-direct | 23.71 | 151.9 | 0.00 | 0 | 0/20 |
| distinct-one | direct-index | 22.66 | 147.0 | 0.00 | 0 | 0/20 |
| distinct-one | direct-index-next | 24.32 | 153.2 | 0.00 | 0 | 0/20 |
| distinct-one | v47 | 24.30 | 154.8 | 0.00 | 0 | 0/20 |
| distinct-wide | DuckDB | 16.71 | 108.9 | 0.00 | 0 | 0/20 |
| distinct-wide | stream-direct | 9.19 | 49.4 | 0.00 | 0 | 0/20 |
| distinct-wide | direct-index | 11.51 | 73.9 | 0.00 | 0 | 0/20 |
| distinct-wide | direct-index-next | 8.08 | 46.4 | 0.00 | 0 | 0/20 |
| distinct-wide | v47 | 8.91 | 50.3 | 0.00 | 0 | 0/20 |
| distinct-hot | DuckDB | 17.41 | 114.0 | 0.00 | 0 | 0/20 |
| distinct-hot | stream-direct | 9.10 | 51.9 | 0.00 | 0 | 0/20 |
| distinct-hot | direct-index | 8.64 | 50.3 | 0.00 | 0 | 0/20 |
| distinct-hot | direct-index-next | 8.73 | 50.3 | 0.00 | 0 | 0/20 |
| distinct-hot | v47 | 9.20 | 53.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | DuckDB | 6.41 | 32.4 | 0.00 | 0 | 0/20 |
| distinct-sparse | stream-direct | 5.75 | 32.8 | 0.00 | 0 | 0/20 |
| distinct-sparse | direct-index | 5.72 | 32.7 | 0.00 | 0 | 0/20 |
| distinct-sparse | direct-index-next | 5.72 | 32.7 | 0.00 | 0 | 0/20 |
| distinct-sparse | v47 | 5.74 | 32.3 | 0.00 | 0 | 0/20 |
| pairs-runs | DuckDB | 20.37 | 126.2 | 0.00 | 0 | 0/20 |
| pairs-runs | stream-direct | 9.31 | 52.7 | 0.00 | 0 | 0/20 |
| pairs-runs | direct-index | 8.91 | 49.7 | 0.00 | 0 | 0/20 |
| pairs-runs | direct-index-next | 8.86 | 49.6 | 0.00 | 0 | 0/20 |
| pairs-runs | v47 | 9.25 | 51.4 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 30.74 | 210.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | stream-direct | 21.99 | 127.9 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index | 20.72 | 124.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index-next | 20.21 | 120.8 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 21.73 | 125.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 101.68 | 765.1 | 0.00 | 0 | 0/20 |
| pairs-taxi | stream-direct | 171.27 | 1099.1 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-index | 165.46 | 1048.2 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-index-next | 162.83 | 1054.0 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 167.10 | 1054.5 | 0.00 | 0 | 0/20 |
| pairs-quantity | DuckDB | 532.49 | 4169.7 | 0.00 | 0 | 0/20 |
| pairs-quantity | stream-direct | 594.50 | 4399.0 | 0.00 | 0 | 0/20 |
| pairs-quantity | direct-index | 534.31 | 3907.7 | 0.00 | 0 | 0/20 |
| pairs-quantity | direct-index-next | 571.57 | 4186.6 | 0.00 | 0 | 0/20 |
| pairs-quantity | v47 | 536.58 | 3952.6 | 0.00 | 0 | 0/20 |
| pairs-regions | DuckDB | 16.30 | 108.3 | 0.00 | 0 | 0/20 |
| pairs-regions | stream-direct | 21.00 | 99.9 | 0.00 | 0 | 0/20 |
| pairs-regions | direct-index | 19.93 | 95.3 | 0.00 | 0 | 0/20 |
| pairs-regions | direct-index-next | 19.86 | 94.3 | 0.00 | 0 | 0/20 |
| pairs-regions | v47 | 20.88 | 97.4 | 0.00 | 0 | 0/20 |
| pairs-engine | DuckDB | 36.45 | 220.4 | 0.00 | 0 | 0/20 |
| pairs-engine | stream-direct | 20.79 | 114.4 | 0.00 | 0 | 0/20 |
| pairs-engine | direct-index | 18.98 | 106.4 | 0.00 | 0 | 0/20 |
| pairs-engine | direct-index-next | 18.90 | 107.0 | 0.00 | 0 | 0/20 |
| pairs-engine | v47 | 19.59 | 111.9 | 0.00 | 0 | 0/20 |
| pairs-counter | DuckDB | 31.82 | 188.9 | 0.00 | 0 | 0/20 |
| pairs-counter | stream-direct | 15.54 | 84.3 | 0.00 | 0 | 0/20 |
| pairs-counter | direct-index | 15.13 | 81.3 | 0.00 | 0 | 0/20 |
| pairs-counter | direct-index-next | 15.31 | 82.3 | 0.00 | 0 | 0/20 |
| pairs-counter | v47 | 15.61 | 84.1 | 0.00 | 0 | 0/20 |
| pairs-refresh | DuckDB | 35.59 | 211.6 | 0.00 | 0 | 0/20 |
| pairs-refresh | stream-direct | 24.07 | 137.1 | 0.00 | 0 | 0/20 |
| pairs-refresh | direct-index | 23.24 | 132.0 | 0.00 | 0 | 0/20 |
| pairs-refresh | direct-index-next | 23.46 | 133.9 | 0.00 | 0 | 0/20 |
| pairs-refresh | v47 | 24.12 | 137.7 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 49.48 | 337.5 | 0.00 | 0 | 0/20 |
| self-many-group | stream-direct | 50.49 | 352.1 | 0.00 | 0 | 0/20 |
| self-many-group | direct-index | 51.41 | 348.1 | 0.00 | 0 | 0/20 |
| self-many-group | direct-index-next | 54.75 | 378.4 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 54.12 | 374.4 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 23.02 | 148.1 | 0.00 | 0 | 0/20 |
| self-spread-group | stream-direct | 16.93 | 118.4 | 0.00 | 0 | 0/20 |
| self-spread-group | direct-index | 15.16 | 102.6 | 0.00 | 0 | 0/20 |
| self-spread-group | direct-index-next | 16.87 | 111.6 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 15.32 | 102.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.32 | 11.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | stream-direct | 2.61 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index | 2.69 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.64 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.68 | 15.7 | 0.00 | 0 | 0/20 |

[combined48-a](combined48-a-stats.csv)
