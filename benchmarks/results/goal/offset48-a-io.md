### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | v47 | 243.91 | 1761.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 380.44 | 2882.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | offset-four | 251.16 | 1828.4 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | offset-eight | 233.91 | 1706.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 262.49 | 1893.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 451.07 | 3428.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | offset-four | 253.93 | 1863.3 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | offset-eight | 280.13 | 2056.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 472.52 | 3446.7 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 970.52 | 7497.2 | 2.88 | 0 | 8/12 |
| report-Q14-100 | offset-four | 415.31 | 2949.3 | 0.00 | 0 | 0/12 |
| report-Q14-100 | offset-eight | 477.41 | 3501.3 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v47 | 363.12 | 2660.1 | 0.00 | 0 | 1/12 |
| report-Q15-100 | DuckDB | 589.27 | 4525.6 | 0.00 | 0 | 1/12 |
| report-Q15-100 | offset-four | 361.14 | 2665.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | offset-eight | 362.89 | 2665.9 | 0.00 | 0 | 1/12 |
| report-Q11-100 | v47 | 54.46 | 389.3 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 126.41 | 948.2 | 0.00 | 0 | 1/12 |
| report-Q11-100 | offset-four | 52.72 | 378.8 | 0.00 | 0 | 0/12 |
| report-Q11-100 | offset-eight | 55.28 | 399.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 47.93 | 247.4 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 84.50 | 578.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | offset-four | 51.99 | 269.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | offset-eight | 46.39 | 240.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 56.35 | 303.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 65.33 | 414.4 | 0.00 | 0 | 0/12 |
| report-Q15-8 | offset-four | 57.45 | 326.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | offset-eight | 50.88 | 290.2 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 16.87 | 100.9 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 11.68 | 72.1 | 0.00 | 0 | 0/12 |
| mix-high | offset-four | 17.94 | 108.0 | 0.00 | 0 | 0/12 |
| mix-high | offset-eight | 19.37 | 120.5 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 11.60 | 75.0 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 6.61 | 29.1 | 0.00 | 0 | 0/12 |
| mix-dense | offset-four | 11.21 | 73.8 | 0.00 | 0 | 0/12 |
| mix-dense | offset-eight | 12.73 | 79.8 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 15.16 | 90.0 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 10.46 | 59.5 | 0.00 | 0 | 0/12 |
| mix-low | offset-four | 15.11 | 89.7 | 0.00 | 0 | 0/12 |
| mix-low | offset-eight | 15.04 | 86.3 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 20.73 | 131.4 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 20.89 | 126.6 | 0.00 | 0 | 0/12 |
| mix-long | offset-four | 22.66 | 136.8 | 0.00 | 0 | 0/12 |
| mix-long | offset-eight | 19.23 | 119.5 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 16.77 | 101.8 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 11.47 | 67.6 | 0.00 | 0 | 0/12 |
| mix-many | offset-four | 16.87 | 102.2 | 0.00 | 0 | 0/12 |
| mix-many | offset-eight | 16.58 | 100.5 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 15.30 | 90.1 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 9.81 | 55.5 | 0.00 | 0 | 0/12 |
| mix-both | offset-four | 15.07 | 87.1 | 0.00 | 0 | 0/12 |
| mix-both | offset-eight | 15.18 | 88.6 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 5.29 | 30.2 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 5.99 | 28.5 | 0.00 | 0 | 0/12 |
| composite-sparse | offset-four | 5.45 | 31.2 | 0.00 | 0 | 0/12 |
| composite-sparse | offset-eight | 5.27 | 31.3 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 18.85 | 123.9 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 18.72 | 117.3 | 0.00 | 0 | 0/12 |
| composite-one | offset-four | 18.75 | 125.4 | 0.00 | 0 | 0/12 |
| composite-one | offset-eight | 18.69 | 123.5 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 8.98 | 54.3 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 10.97 | 55.8 | 0.00 | 0 | 0/12 |
| composite-hot | offset-four | 8.81 | 51.4 | 0.00 | 0 | 0/12 |
| composite-hot | offset-eight | 9.90 | 52.6 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 34.02 | 212.6 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 24.03 | 144.3 | 0.00 | 0 | 0/12 |
| composite-wide | offset-four | 32.89 | 204.2 | 0.00 | 0 | 0/12 |
| composite-wide | offset-eight | 31.92 | 185.1 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 25.52 | 159.1 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 34.96 | 235.7 | 0.00 | 0 | 0/12 |
| distinct-one | offset-four | 27.00 | 166.6 | 0.00 | 0 | 0/12 |
| distinct-one | offset-eight | 25.57 | 155.5 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 10.25 | 59.1 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 18.36 | 121.7 | 0.00 | 0 | 0/12 |
| distinct-wide | offset-four | 11.86 | 72.3 | 0.00 | 0 | 0/12 |
| distinct-wide | offset-eight | 10.89 | 58.4 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 9.07 | 52.7 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 17.32 | 109.3 | 0.00 | 0 | 0/12 |
| distinct-hot | offset-four | 8.89 | 50.6 | 0.00 | 0 | 0/12 |
| distinct-hot | offset-eight | 8.72 | 51.2 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 6.00 | 33.5 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 6.22 | 31.0 | 0.00 | 0 | 0/12 |
| distinct-sparse | offset-four | 5.81 | 32.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | offset-eight | 5.76 | 33.1 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 27.48 | 195.2 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 36.53 | 249.7 | 0.00 | 0 | 0/12 |
| self-many-exact | offset-four | 29.24 | 205.4 | 0.00 | 0 | 0/12 |
| self-many-exact | offset-eight | 28.95 | 199.4 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 51.25 | 352.1 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 44.99 | 299.8 | 0.00 | 0 | 0/12 |
| self-many-group | offset-four | 51.13 | 346.2 | 0.00 | 0 | 0/12 |
| self-many-group | offset-eight | 53.86 | 367.1 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 14.26 | 97.0 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 21.69 | 136.5 | 0.00 | 0 | 0/12 |
| self-hot-group | offset-four | 14.71 | 101.9 | 0.00 | 0 | 0/12 |
| self-hot-group | offset-eight | 14.28 | 99.7 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 12.28 | 82.4 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 18.87 | 120.0 | 0.00 | 0 | 0/12 |
| self-spread-group | offset-four | 12.35 | 82.3 | 0.00 | 0 | 0/12 |
| self-spread-group | offset-eight | 12.36 | 83.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 109.00 | 658.7 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 150.83 | 1021.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | offset-four | 107.76 | 696.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | offset-eight | 106.09 | 656.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 122.21 | 746.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 176.31 | 1208.4 | 0.00 | 0 | 0/12 |
| exact-Title-8 | offset-four | 128.97 | 808.4 | 0.00 | 0 | 0/12 |
| exact-Title-8 | offset-eight | 126.06 | 811.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 2.58 | 15.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.02 | 11.3 | 0.00 | 0 | 0/12 |
| short-collisions-exact | offset-four | 2.55 | 15.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | offset-eight | 2.52 | 15.4 | 0.00 | 0 | 0/12 |
| degree-single | v47 | 18.99 | 115.8 | 0.00 | 0 | 0/12 |
| degree-single | DuckDB | 23.81 | 148.7 | 0.00 | 0 | 0/12 |
| degree-single | offset-four | 18.50 | 111.6 | 0.00 | 0 | 0/12 |
| degree-single | offset-eight | 19.91 | 119.8 | 0.00 | 0 | 0/12 |
| degree-common | v47 | 12.27 | 79.9 | 0.00 | 0 | 0/12 |
| degree-common | DuckDB | 17.06 | 103.2 | 0.00 | 0 | 0/12 |
| degree-common | offset-four | 12.77 | 82.3 | 0.00 | 0 | 0/12 |
| degree-common | offset-eight | 13.83 | 85.6 | 0.00 | 0 | 0/12 |

[offset48-a](offset48-a-stats.csv)
