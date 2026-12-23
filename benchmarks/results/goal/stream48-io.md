### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | v47 | 309.26 | 2265.6 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 497.76 | 3800.6 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | stream-direct | 334.79 | 2473.0 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | stream-runs | 305.55 | 2234.9 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v47 | 323.73 | 2319.4 | 0.00 | 0 | 2/24 |
| Q13 phrase ranking | DuckDB | 530.69 | 4068.7 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | stream-direct | 371.70 | 2690.7 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | stream-runs | 369.74 | 2725.3 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v47 | 589.36 | 4320.3 | 0.00 | 0 | 4/24 |
| report-Q14-100 | DuckDB | 1408.78 | 10832.7 | 37.62 | 0 | 19/24 |
| report-Q14-100 | stream-direct | 623.61 | 4609.5 | 0.00 | 0 | 5/24 |
| report-Q14-100 | stream-runs | 542.42 | 3934.9 | 0.00 | 0 | 5/24 |
| report-Q15-100 | v47 | 433.84 | 3213.5 | 0.00 | 0 | 1/24 |
| report-Q15-100 | DuckDB | 714.33 | 5543.1 | 0.00 | 0 | 0/24 |
| report-Q15-100 | stream-direct | 447.46 | 3238.7 | 0.00 | 0 | 0/24 |
| report-Q15-100 | stream-runs | 477.60 | 3509.7 | 0.00 | 0 | 0/24 |
| report-Q11-100 | v47 | 58.56 | 417.6 | 0.00 | 0 | 0/24 |
| report-Q11-100 | DuckDB | 148.98 | 1122.8 | 0.00 | 0 | 3/24 |
| report-Q11-100 | stream-direct | 68.16 | 492.4 | 0.00 | 0 | 0/24 |
| report-Q11-100 | stream-runs | 61.13 | 437.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v47 | 49.88 | 266.3 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 89.06 | 589.6 | 0.00 | 0 | 1/24 |
| report-Q14-8 | stream-direct | 46.21 | 243.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | stream-runs | 46.90 | 251.1 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v47 | 52.08 | 288.5 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 66.63 | 435.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | stream-direct | 50.35 | 278.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | stream-runs | 52.49 | 290.5 | 0.00 | 0 | 0/24 |
| mix-high | v47 | 17.97 | 105.1 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 13.22 | 73.8 | 0.00 | 0 | 0/24 |
| mix-high | stream-direct | 17.07 | 102.7 | 0.00 | 0 | 0/24 |
| mix-high | stream-runs | 17.12 | 102.2 | 0.00 | 0 | 0/24 |
| mix-dense | v47 | 12.62 | 82.4 | 0.00 | 0 | 0/24 |
| mix-dense | DuckDB | 6.86 | 31.6 | 0.00 | 0 | 0/24 |
| mix-dense | stream-direct | 13.80 | 89.4 | 0.00 | 0 | 0/24 |
| mix-dense | stream-runs | 13.12 | 80.7 | 0.00 | 0 | 0/24 |
| mix-low | v47 | 19.19 | 116.1 | 0.00 | 0 | 0/24 |
| mix-low | DuckDB | 12.44 | 68.2 | 0.00 | 0 | 0/24 |
| mix-low | stream-direct | 18.63 | 113.9 | 0.00 | 0 | 0/24 |
| mix-low | stream-runs | 17.41 | 102.8 | 0.00 | 0 | 0/24 |
| mix-long | v47 | 19.50 | 117.0 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 20.21 | 120.2 | 0.00 | 0 | 0/24 |
| mix-long | stream-direct | 19.18 | 119.3 | 0.00 | 0 | 0/24 |
| mix-long | stream-runs | 21.04 | 119.2 | 0.00 | 0 | 0/24 |
| mix-many | v47 | 19.13 | 110.3 | 0.00 | 0 | 0/24 |
| mix-many | DuckDB | 13.37 | 75.5 | 0.00 | 0 | 0/24 |
| mix-many | stream-direct | 18.44 | 108.9 | 0.00 | 0 | 0/24 |
| mix-many | stream-runs | 18.69 | 110.9 | 0.00 | 0 | 0/24 |
| mix-both | v47 | 17.52 | 104.7 | 0.00 | 0 | 0/24 |
| mix-both | DuckDB | 11.44 | 62.2 | 0.00 | 0 | 0/24 |
| mix-both | stream-direct | 17.08 | 101.9 | 0.00 | 0 | 0/24 |
| mix-both | stream-runs | 17.44 | 102.6 | 0.00 | 0 | 0/24 |
| composite-sparse | v47 | 6.28 | 34.9 | 0.00 | 0 | 0/24 |
| composite-sparse | DuckDB | 7.02 | 34.4 | 0.00 | 0 | 0/24 |
| composite-sparse | stream-direct | 6.49 | 35.2 | 0.00 | 0 | 0/24 |
| composite-sparse | stream-runs | 6.38 | 36.6 | 0.00 | 0 | 0/24 |
| composite-one | v47 | 21.11 | 140.6 | 0.00 | 0 | 0/24 |
| composite-one | DuckDB | 20.88 | 136.2 | 0.00 | 0 | 0/24 |
| composite-one | stream-direct | 22.45 | 138.9 | 0.00 | 0 | 0/24 |
| composite-one | stream-runs | 22.82 | 148.3 | 0.00 | 0 | 0/24 |
| composite-hot | v47 | 6.86 | 43.5 | 0.00 | 0 | 0/24 |
| composite-hot | DuckDB | 8.11 | 41.9 | 0.00 | 0 | 0/24 |
| composite-hot | stream-direct | 6.65 | 42.4 | 0.00 | 0 | 0/24 |
| composite-hot | stream-runs | 6.77 | 42.4 | 0.00 | 0 | 0/24 |
| composite-wide | v47 | 31.73 | 191.2 | 0.00 | 0 | 0/24 |
| composite-wide | DuckDB | 20.67 | 128.4 | 0.00 | 0 | 0/24 |
| composite-wide | stream-direct | 28.39 | 166.1 | 0.00 | 0 | 0/24 |
| composite-wide | stream-runs | 31.23 | 184.4 | 0.00 | 0 | 0/24 |
| distinct-one | v47 | 24.10 | 153.5 | 0.00 | 0 | 0/24 |
| distinct-one | DuckDB | 30.45 | 202.2 | 0.00 | 0 | 0/24 |
| distinct-one | stream-direct | 24.18 | 152.6 | 0.00 | 0 | 0/24 |
| distinct-one | stream-runs | 24.06 | 151.4 | 0.00 | 0 | 0/24 |
| distinct-wide | v47 | 10.95 | 61.6 | 0.00 | 0 | 0/24 |
| distinct-wide | DuckDB | 21.56 | 127.7 | 0.00 | 0 | 0/24 |
| distinct-wide | stream-direct | 11.37 | 65.4 | 0.00 | 0 | 0/24 |
| distinct-wide | stream-runs | 12.94 | 75.0 | 0.00 | 0 | 0/24 |
| distinct-hot | v47 | 9.96 | 58.2 | 0.00 | 0 | 0/24 |
| distinct-hot | DuckDB | 19.19 | 119.4 | 0.00 | 0 | 0/24 |
| distinct-hot | stream-direct | 9.75 | 57.6 | 0.00 | 0 | 0/24 |
| distinct-hot | stream-runs | 9.86 | 57.0 | 0.00 | 0 | 0/24 |
| distinct-sparse | v47 | 6.39 | 35.9 | 0.00 | 0 | 0/24 |
| distinct-sparse | DuckDB | 6.88 | 33.4 | 0.00 | 0 | 0/24 |
| distinct-sparse | stream-direct | 6.42 | 36.5 | 0.00 | 0 | 0/24 |
| distinct-sparse | stream-runs | 6.67 | 37.3 | 0.00 | 0 | 0/24 |
| self-many-exact | v47 | 36.22 | 245.0 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 48.68 | 324.9 | 0.00 | 0 | 0/24 |
| self-many-exact | stream-direct | 41.00 | 279.4 | 0.00 | 0 | 0/24 |
| self-many-exact | stream-runs | 38.64 | 273.7 | 0.00 | 0 | 0/24 |
| self-many-group | v47 | 55.41 | 379.9 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 48.10 | 332.8 | 0.00 | 0 | 0/24 |
| self-many-group | stream-direct | 53.41 | 358.6 | 0.00 | 0 | 0/24 |
| self-many-group | stream-runs | 53.66 | 372.0 | 0.00 | 0 | 0/24 |
| self-hot-group | v47 | 14.62 | 101.3 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 20.98 | 134.9 | 0.00 | 0 | 0/24 |
| self-hot-group | stream-direct | 15.01 | 101.0 | 0.00 | 0 | 0/24 |
| self-hot-group | stream-runs | 14.84 | 101.6 | 0.00 | 0 | 0/24 |
| self-spread-group | v47 | 15.05 | 101.2 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 20.67 | 131.8 | 0.00 | 0 | 0/24 |
| self-spread-group | stream-direct | 15.03 | 98.8 | 0.00 | 0 | 0/24 |
| self-spread-group | stream-runs | 14.71 | 101.1 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v47 | 120.87 | 718.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 155.55 | 1073.8 | 0.00 | 0 | 0/24 |
| exact-URL-8 | stream-direct | 116.10 | 713.2 | 0.00 | 0 | 0/24 |
| exact-URL-8 | stream-runs | 121.24 | 720.4 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v47 | 146.20 | 882.9 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 227.12 | 1514.2 | 0.00 | 0 | 0/24 |
| exact-Title-8 | stream-direct | 139.61 | 865.1 | 0.00 | 0 | 0/24 |
| exact-Title-8 | stream-runs | 155.45 | 959.4 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v47 | 3.67 | 17.3 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.58 | 12.5 | 0.00 | 0 | 0/24 |
| short-collisions-exact | stream-direct | 3.66 | 16.8 | 0.00 | 0 | 0/24 |
| short-collisions-exact | stream-runs | 3.83 | 17.4 | 0.00 | 0 | 0/24 |

[stream48-a](stream48-a-stats.csv) · [stream48-b](stream48-b-stats.csv)
