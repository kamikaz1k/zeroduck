### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | v47 | 243.94 | 1795.6 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 380.44 | 2899.3 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | offset-four | 256.92 | 1847.3 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | offset-eight | 243.43 | 1763.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 267.37 | 1894.5 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | DuckDB | 445.77 | 3428.9 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | offset-four | 261.70 | 1895.9 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | offset-eight | 280.13 | 2059.7 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 430.46 | 3124.5 | 0.00 | 0 | 1/24 |
| report-Q14-100 | DuckDB | 970.52 | 7497.2 | 1.66 | 0 | 17/24 |
| report-Q14-100 | offset-four | 408.33 | 2924.0 | 0.00 | 0 | 0/24 |
| report-Q14-100 | offset-eight | 469.11 | 3464.0 | 0.00 | 0 | 0/24 |
| report-Q15-100 | v47 | 363.12 | 2660.1 | 0.00 | 0 | 2/24 |
| report-Q15-100 | DuckDB | 616.05 | 4719.4 | 0.00 | 0 | 1/24 |
| report-Q15-100 | offset-four | 363.23 | 2701.0 | 0.00 | 0 | 0/24 |
| report-Q15-100 | offset-eight | 365.24 | 2716.7 | 0.00 | 0 | 1/24 |
| report-Q11-100 | v47 | 54.46 | 387.3 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 126.41 | 948.2 | 0.00 | 0 | 2/24 |
| report-Q11-100 | offset-four | 53.43 | 380.9 | 0.00 | 0 | 0/24 |
| report-Q11-100 | offset-eight | 54.42 | 392.9 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 46.12 | 233.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 79.17 | 519.5 | 0.00 | 0 | 0/24 |
| report-Q14-8 | offset-four | 46.81 | 243.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | offset-eight | 45.77 | 236.5 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 51.12 | 280.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 62.62 | 409.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | offset-four | 49.77 | 262.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | offset-eight | 49.89 | 265.3 | 0.00 | 0 | 0/24 |
| mix-high | v47 | 16.64 | 96.2 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 11.42 | 65.7 | 0.00 | 0 | 0/24 |
| mix-high | offset-four | 16.95 | 98.1 | 0.00 | 0 | 0/24 |
| mix-high | offset-eight | 16.87 | 96.6 | 0.00 | 0 | 0/24 |
| mix-dense | v47 | 10.99 | 69.9 | 0.00 | 0 | 0/24 |
| mix-dense | DuckDB | 5.68 | 27.4 | 0.00 | 0 | 0/24 |
| mix-dense | offset-four | 11.02 | 69.9 | 0.00 | 0 | 0/24 |
| mix-dense | offset-eight | 10.86 | 70.2 | 0.00 | 0 | 0/24 |
| mix-low | v47 | 15.08 | 89.5 | 0.00 | 0 | 0/24 |
| mix-low | DuckDB | 10.78 | 61.2 | 0.00 | 0 | 0/24 |
| mix-low | offset-four | 15.46 | 90.5 | 0.00 | 0 | 0/24 |
| mix-low | offset-eight | 15.05 | 88.4 | 0.00 | 0 | 0/24 |
| mix-long | v47 | 19.55 | 113.2 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 19.04 | 114.5 | 0.00 | 0 | 0/24 |
| mix-long | offset-four | 20.05 | 121.2 | 0.00 | 0 | 0/24 |
| mix-long | offset-eight | 17.81 | 111.7 | 0.00 | 0 | 0/24 |
| mix-many | v47 | 16.79 | 101.5 | 0.00 | 0 | 0/24 |
| mix-many | DuckDB | 11.05 | 63.7 | 0.00 | 0 | 0/24 |
| mix-many | offset-four | 17.01 | 103.4 | 0.00 | 0 | 0/24 |
| mix-many | offset-eight | 17.27 | 101.7 | 0.00 | 0 | 0/24 |
| mix-both | v47 | 15.06 | 87.6 | 0.00 | 0 | 0/24 |
| mix-both | DuckDB | 9.75 | 55.2 | 0.00 | 0 | 0/24 |
| mix-both | offset-four | 15.14 | 88.1 | 0.00 | 0 | 0/24 |
| mix-both | offset-eight | 15.24 | 89.4 | 0.00 | 0 | 0/24 |
| composite-sparse | v47 | 5.29 | 30.4 | 0.00 | 0 | 0/24 |
| composite-sparse | DuckDB | 5.89 | 28.5 | 0.00 | 0 | 0/24 |
| composite-sparse | offset-four | 5.29 | 30.1 | 0.00 | 0 | 0/24 |
| composite-sparse | offset-eight | 4.93 | 29.0 | 0.00 | 0 | 0/24 |
| composite-one | v47 | 18.99 | 124.5 | 0.00 | 0 | 0/24 |
| composite-one | DuckDB | 18.29 | 115.8 | 0.00 | 0 | 0/24 |
| composite-one | offset-four | 18.79 | 125.0 | 0.00 | 0 | 0/24 |
| composite-one | offset-eight | 18.85 | 126.0 | 0.00 | 0 | 0/24 |
| composite-hot | v47 | 8.11 | 48.8 | 0.00 | 0 | 0/24 |
| composite-hot | DuckDB | 9.70 | 52.3 | 0.00 | 0 | 0/24 |
| composite-hot | offset-four | 8.21 | 49.8 | 0.00 | 0 | 0/24 |
| composite-hot | offset-eight | 8.07 | 49.1 | 0.00 | 0 | 0/24 |
| composite-wide | v47 | 34.02 | 212.6 | 0.00 | 0 | 0/24 |
| composite-wide | DuckDB | 24.20 | 151.6 | 0.00 | 0 | 0/24 |
| composite-wide | offset-four | 33.55 | 206.7 | 0.00 | 0 | 0/24 |
| composite-wide | offset-eight | 33.95 | 188.7 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 24.42 | 151.5 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 29.65 | 202.8 | 0.00 | 0 | 0/24 |
| distinct-one | offset-four | 24.55 | 157.3 | 0.00 | 0 | 0/24 |
| distinct-one | offset-eight | 24.26 | 151.3 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 10.76 | 62.5 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 18.84 | 125.7 | 0.00 | 0 | 0/24 |
| distinct-wide | offset-four | 11.34 | 67.7 | 0.00 | 0 | 0/24 |
| distinct-wide | offset-eight | 12.45 | 71.2 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 9.12 | 52.8 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 17.44 | 109.8 | 0.00 | 0 | 0/24 |
| distinct-hot | offset-four | 8.93 | 51.1 | 0.00 | 0 | 0/24 |
| distinct-hot | offset-eight | 9.00 | 52.1 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 5.77 | 33.4 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.20 | 30.9 | 0.00 | 0 | 0/24 |
| distinct-sparse | offset-four | 5.83 | 33.1 | 0.00 | 0 | 0/24 |
| distinct-sparse | offset-eight | 5.73 | 33.2 | 0.00 | 0 | 0/24 |
| self-many-exact | v47 | 27.73 | 196.3 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 36.35 | 248.1 | 0.00 | 0 | 0/24 |
| self-many-exact | offset-four | 28.06 | 197.3 | 0.00 | 0 | 0/24 |
| self-many-exact | offset-eight | 28.09 | 197.2 | 0.00 | 0 | 0/24 |
| self-many-group | v47 | 50.15 | 314.5 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 42.30 | 289.7 | 0.00 | 0 | 0/24 |
| self-many-group | offset-four | 48.08 | 324.3 | 0.00 | 0 | 0/24 |
| self-many-group | offset-eight | 50.61 | 336.7 | 0.00 | 0 | 0/24 |
| self-hot-group | v47 | 13.68 | 93.5 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 20.99 | 134.6 | 0.00 | 0 | 0/24 |
| self-hot-group | offset-four | 14.41 | 99.7 | 0.00 | 0 | 0/24 |
| self-hot-group | offset-eight | 13.75 | 95.9 | 0.00 | 0 | 0/24 |
| self-spread-group | v47 | 12.05 | 81.5 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 18.63 | 119.4 | 0.00 | 0 | 0/24 |
| self-spread-group | offset-four | 12.26 | 82.2 | 0.00 | 0 | 0/24 |
| self-spread-group | offset-eight | 12.31 | 83.0 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 111.14 | 667.1 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 145.15 | 969.2 | 0.00 | 0 | 0/24 |
| exact-URL-8 | offset-four | 107.34 | 653.5 | 0.00 | 0 | 0/24 |
| exact-URL-8 | offset-eight | 116.01 | 728.2 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v47 | 128.20 | 773.5 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 177.10 | 1195.0 | 0.00 | 0 | 0/24 |
| exact-Title-8 | offset-four | 126.43 | 771.2 | 0.00 | 0 | 0/24 |
| exact-Title-8 | offset-eight | 123.13 | 763.1 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v47 | 2.58 | 15.5 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.10 | 11.3 | 0.00 | 0 | 0/24 |
| short-collisions-exact | offset-four | 2.55 | 15.5 | 0.00 | 0 | 0/24 |
| short-collisions-exact | offset-eight | 2.57 | 15.5 | 0.00 | 0 | 0/24 |
| degree-single | v47 | 18.68 | 112.9 | 0.00 | 0 | 0/24 |
| degree-single | DuckDB | 19.66 | 122.8 | 0.00 | 0 | 0/24 |
| degree-single | offset-four | 18.24 | 111.0 | 0.00 | 0 | 0/24 |
| degree-single | offset-eight | 18.94 | 114.3 | 0.00 | 0 | 0/24 |
| degree-common | v47 | 12.05 | 77.1 | 0.00 | 0 | 0/24 |
| degree-common | DuckDB | 16.88 | 101.8 | 0.00 | 0 | 0/24 |
| degree-common | offset-four | 12.77 | 78.8 | 0.00 | 0 | 0/24 |
| degree-common | offset-eight | 12.12 | 80.5 | 0.00 | 0 | 0/24 |

[offset48-a](offset48-a-stats.csv) · [offset48-b](offset48-b-stats.csv)
