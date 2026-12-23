### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | v47 | 303.72 | 2194.6 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 484.86 | 3700.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | stream-runs | 289.23 | 2086.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | stream-direct | 334.35 | 2444.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 338.42 | 2447.2 | 0.00 | 0 | 2/12 |
| Q13 phrase ranking | DuckDB | 514.09 | 3911.7 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | stream-runs | 334.68 | 2385.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | stream-direct | 319.40 | 2308.6 | 0.00 | 0 | 1/12 |
| short-collisions-exact | v47 | 3.98 | 18.3 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.77 | 13.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | stream-runs | 4.36 | 18.2 | 0.00 | 0 | 0/12 |
| short-collisions-exact | stream-direct | 3.75 | 18.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 148.96 | 912.8 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 249.08 | 1690.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | stream-runs | 163.62 | 963.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | stream-direct | 139.61 | 861.8 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 122.57 | 727.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 157.92 | 1099.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | stream-runs | 121.24 | 720.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | stream-direct | 120.78 | 718.5 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 15.56 | 101.8 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 21.21 | 137.3 | 0.00 | 0 | 0/12 |
| self-spread-group | stream-runs | 14.46 | 100.0 | 0.00 | 0 | 0/12 |
| self-spread-group | stream-direct | 15.11 | 102.1 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 14.53 | 100.3 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 21.33 | 138.4 | 0.00 | 0 | 0/12 |
| self-hot-group | stream-runs | 14.45 | 101.2 | 0.00 | 0 | 0/12 |
| self-hot-group | stream-direct | 14.96 | 100.5 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 57.05 | 398.7 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 48.78 | 334.2 | 0.00 | 0 | 0/12 |
| self-many-group | stream-runs | 54.00 | 374.8 | 0.00 | 0 | 0/12 |
| self-many-group | stream-direct | 55.18 | 358.6 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 34.88 | 231.6 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 46.02 | 320.0 | 0.00 | 0 | 0/12 |
| self-many-exact | stream-runs | 40.90 | 278.8 | 0.00 | 0 | 0/12 |
| self-many-exact | stream-direct | 39.49 | 276.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 6.13 | 35.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.73 | 32.7 | 0.00 | 0 | 0/12 |
| distinct-sparse | stream-runs | 6.67 | 36.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | stream-direct | 6.21 | 35.3 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.63 | 55.6 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 18.96 | 117.3 | 0.00 | 0 | 0/12 |
| distinct-hot | stream-runs | 9.64 | 55.8 | 0.00 | 0 | 0/12 |
| distinct-hot | stream-direct | 9.68 | 56.0 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 10.81 | 64.8 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 21.56 | 127.9 | 0.00 | 0 | 0/12 |
| distinct-wide | stream-runs | 12.94 | 79.8 | 0.00 | 0 | 0/12 |
| distinct-wide | stream-direct | 10.57 | 57.7 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 24.73 | 156.7 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 30.37 | 200.5 | 0.00 | 0 | 0/12 |
| distinct-one | stream-runs | 24.39 | 151.2 | 0.00 | 0 | 0/12 |
| distinct-one | stream-direct | 24.34 | 152.0 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 29.55 | 175.8 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 21.57 | 133.6 | 0.00 | 0 | 0/12 |
| composite-wide | stream-runs | 31.23 | 184.4 | 0.00 | 0 | 0/12 |
| composite-wide | stream-direct | 28.76 | 171.1 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 6.61 | 43.0 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 7.85 | 40.5 | 0.00 | 0 | 0/12 |
| composite-hot | stream-runs | 6.64 | 41.6 | 0.00 | 0 | 0/12 |
| composite-hot | stream-direct | 6.58 | 42.0 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 22.31 | 145.8 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 24.87 | 153.5 | 0.00 | 0 | 0/12 |
| composite-one | stream-runs | 25.88 | 170.1 | 0.00 | 0 | 0/12 |
| composite-one | stream-direct | 24.87 | 166.8 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 6.28 | 36.2 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 7.24 | 35.7 | 0.00 | 0 | 0/12 |
| composite-sparse | stream-runs | 6.38 | 34.2 | 0.00 | 0 | 0/12 |
| composite-sparse | stream-direct | 6.17 | 34.6 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 18.61 | 115.1 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 11.44 | 62.2 | 0.00 | 0 | 0/12 |
| mix-both | stream-runs | 17.55 | 103.2 | 0.00 | 0 | 0/12 |
| mix-both | stream-direct | 17.35 | 101.9 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 21.18 | 128.6 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 13.18 | 77.7 | 0.00 | 0 | 0/12 |
| mix-many | stream-runs | 19.70 | 114.5 | 0.00 | 0 | 0/12 |
| mix-many | stream-direct | 21.74 | 119.7 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 18.91 | 116.7 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 20.58 | 124.7 | 0.00 | 0 | 0/12 |
| mix-long | stream-runs | 22.70 | 143.4 | 0.00 | 0 | 0/12 |
| mix-long | stream-direct | 18.65 | 115.7 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 20.41 | 125.3 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 13.51 | 75.9 | 0.00 | 0 | 0/12 |
| mix-low | stream-runs | 19.04 | 109.8 | 0.00 | 0 | 0/12 |
| mix-low | stream-direct | 20.34 | 118.3 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 12.59 | 82.0 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 6.65 | 30.9 | 0.00 | 0 | 0/12 |
| mix-dense | stream-runs | 12.53 | 78.2 | 0.00 | 0 | 0/12 |
| mix-dense | stream-direct | 13.68 | 81.8 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 16.97 | 100.9 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 12.23 | 67.4 | 0.00 | 0 | 0/12 |
| mix-high | stream-runs | 17.52 | 102.4 | 0.00 | 0 | 0/12 |
| mix-high | stream-direct | 16.58 | 101.6 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 51.04 | 271.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 63.80 | 413.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | stream-runs | 49.48 | 270.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | stream-direct | 49.99 | 281.3 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 49.60 | 249.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 83.18 | 542.9 | 0.00 | 0 | 0/12 |
| report-Q14-8 | stream-runs | 48.16 | 250.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | stream-direct | 44.59 | 235.5 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 64.12 | 446.0 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 161.88 | 1146.9 | 0.00 | 0 | 2/12 |
| report-Q11-100 | stream-runs | 78.52 | 560.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | stream-direct | 72.93 | 507.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 417.75 | 3058.6 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 707.82 | 5440.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | stream-runs | 451.77 | 3356.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | stream-direct | 437.07 | 3156.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 542.21 | 3853.8 | 0.00 | 0 | 3/12 |
| report-Q14-100 | DuckDB | 1150.69 | 8924.2 | 34.37 | 0 | 11/12 |
| report-Q14-100 | stream-runs | 466.31 | 3257.1 | 0.00 | 0 | 3/12 |
| report-Q14-100 | stream-direct | 491.83 | 3576.8 | 0.00 | 0 | 4/12 |

[stream48-b](stream48-b-stats.csv)
