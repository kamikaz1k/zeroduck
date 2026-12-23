### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q6 distinct phrases | v47 | 309.26 | 2274.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 553.42 | 4208.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | stream-direct | 352.27 | 2594.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | stream-runs | 422.94 | 3077.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v47 | 317.59 | 2293.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 534.13 | 4123.4 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | stream-direct | 411.21 | 3036.5 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | stream-runs | 418.37 | 3042.5 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v47 | 651.96 | 4845.1 | 0.00 | 0 | 1/12 |
| report-Q14-100 | DuckDB | 1512.46 | 11460.4 | 43.38 | 0 | 8/12 |
| report-Q14-100 | stream-direct | 650.05 | 4698.6 | 0.00 | 0 | 1/12 |
| report-Q14-100 | stream-runs | 766.22 | 5495.6 | 0.00 | 0 | 2/12 |
| report-Q15-100 | v47 | 474.38 | 3482.6 | 0.00 | 0 | 1/12 |
| report-Q15-100 | DuckDB | 714.33 | 5543.1 | 0.00 | 0 | 0/12 |
| report-Q15-100 | stream-direct | 493.65 | 3667.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | stream-runs | 530.30 | 3972.9 | 0.00 | 0 | 0/12 |
| report-Q11-100 | v47 | 57.57 | 416.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | DuckDB | 141.23 | 1061.7 | 0.00 | 0 | 1/12 |
| report-Q11-100 | stream-direct | 62.31 | 451.2 | 0.00 | 0 | 0/12 |
| report-Q11-100 | stream-runs | 57.41 | 413.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v47 | 50.25 | 274.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 95.28 | 633.3 | 0.00 | 0 | 1/12 |
| report-Q14-8 | stream-direct | 48.51 | 251.0 | 0.00 | 0 | 0/12 |
| report-Q14-8 | stream-runs | 46.58 | 251.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v47 | 60.93 | 336.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 69.38 | 458.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | stream-direct | 51.11 | 272.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | stream-runs | 56.26 | 316.4 | 0.00 | 0 | 0/12 |
| mix-high | v47 | 21.66 | 128.7 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 13.46 | 76.4 | 0.00 | 0 | 0/12 |
| mix-high | stream-direct | 18.21 | 106.7 | 0.00 | 0 | 0/12 |
| mix-high | stream-runs | 17.07 | 102.1 | 0.00 | 0 | 0/12 |
| mix-dense | v47 | 13.10 | 85.3 | 0.00 | 0 | 0/12 |
| mix-dense | DuckDB | 7.04 | 31.7 | 0.00 | 0 | 0/12 |
| mix-dense | stream-direct | 13.84 | 93.0 | 0.00 | 0 | 0/12 |
| mix-dense | stream-runs | 15.33 | 89.1 | 0.00 | 0 | 0/12 |
| mix-low | v47 | 18.04 | 109.5 | 0.00 | 0 | 0/12 |
| mix-low | DuckDB | 11.74 | 67.3 | 0.00 | 0 | 0/12 |
| mix-low | stream-direct | 17.66 | 106.2 | 0.00 | 0 | 0/12 |
| mix-low | stream-runs | 16.28 | 99.4 | 0.00 | 0 | 0/12 |
| mix-long | v47 | 20.81 | 124.8 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 20.11 | 120.2 | 0.00 | 0 | 0/12 |
| mix-long | stream-direct | 19.82 | 122.6 | 0.00 | 0 | 0/12 |
| mix-long | stream-runs | 18.76 | 114.7 | 0.00 | 0 | 0/12 |
| mix-many | v47 | 18.22 | 109.9 | 0.00 | 0 | 0/12 |
| mix-many | DuckDB | 13.44 | 74.7 | 0.00 | 0 | 0/12 |
| mix-many | stream-direct | 18.08 | 107.1 | 0.00 | 0 | 0/12 |
| mix-many | stream-runs | 18.58 | 108.3 | 0.00 | 0 | 0/12 |
| mix-both | v47 | 16.56 | 98.5 | 0.00 | 0 | 0/12 |
| mix-both | DuckDB | 11.39 | 63.6 | 0.00 | 0 | 0/12 |
| mix-both | stream-direct | 16.61 | 101.4 | 0.00 | 0 | 0/12 |
| mix-both | stream-runs | 17.38 | 102.6 | 0.00 | 0 | 0/12 |
| composite-sparse | v47 | 6.27 | 34.9 | 0.00 | 0 | 0/12 |
| composite-sparse | DuckDB | 7.02 | 34.4 | 0.00 | 0 | 0/12 |
| composite-sparse | stream-direct | 7.23 | 38.9 | 0.00 | 0 | 0/12 |
| composite-sparse | stream-runs | 6.44 | 39.8 | 0.00 | 0 | 0/12 |
| composite-one | v47 | 20.71 | 130.4 | 0.00 | 0 | 0/12 |
| composite-one | DuckDB | 19.11 | 121.7 | 0.00 | 0 | 0/12 |
| composite-one | stream-direct | 19.58 | 129.2 | 0.00 | 0 | 0/12 |
| composite-one | stream-runs | 21.30 | 140.0 | 0.00 | 0 | 0/12 |
| composite-hot | v47 | 7.03 | 44.4 | 0.00 | 0 | 0/12 |
| composite-hot | DuckDB | 8.42 | 42.9 | 0.00 | 0 | 0/12 |
| composite-hot | stream-direct | 7.01 | 44.2 | 0.00 | 0 | 0/12 |
| composite-hot | stream-runs | 7.02 | 44.0 | 0.00 | 0 | 0/12 |
| composite-wide | v47 | 35.50 | 220.2 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 20.28 | 126.1 | 0.00 | 0 | 0/12 |
| composite-wide | stream-direct | 28.34 | 166.0 | 0.00 | 0 | 0/12 |
| composite-wide | stream-runs | 30.40 | 188.4 | 0.00 | 0 | 0/12 |
| distinct-one | v47 | 23.96 | 153.5 | 0.00 | 0 | 0/12 |
| distinct-one | DuckDB | 30.88 | 206.2 | 0.00 | 0 | 0/12 |
| distinct-one | stream-direct | 24.06 | 152.6 | 0.00 | 0 | 0/12 |
| distinct-one | stream-runs | 23.83 | 151.7 | 0.00 | 0 | 0/12 |
| distinct-wide | v47 | 10.95 | 61.6 | 0.00 | 0 | 0/12 |
| distinct-wide | DuckDB | 20.93 | 124.5 | 0.00 | 0 | 0/12 |
| distinct-wide | stream-direct | 14.23 | 79.2 | 0.00 | 0 | 0/12 |
| distinct-wide | stream-runs | 12.94 | 75.0 | 0.00 | 0 | 0/12 |
| distinct-hot | v47 | 10.30 | 62.5 | 0.00 | 0 | 0/12 |
| distinct-hot | DuckDB | 20.08 | 123.0 | 0.00 | 0 | 0/12 |
| distinct-hot | stream-direct | 10.35 | 60.6 | 0.00 | 0 | 0/12 |
| distinct-hot | stream-runs | 10.02 | 59.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | v47 | 6.70 | 36.3 | 0.00 | 0 | 0/12 |
| distinct-sparse | DuckDB | 8.39 | 39.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | stream-direct | 7.53 | 41.8 | 0.00 | 0 | 0/12 |
| distinct-sparse | stream-runs | 6.76 | 38.6 | 0.00 | 0 | 0/12 |
| self-many-exact | v47 | 36.77 | 253.0 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 52.14 | 347.1 | 0.00 | 0 | 0/12 |
| self-many-exact | stream-direct | 43.48 | 306.3 | 0.00 | 0 | 0/12 |
| self-many-exact | stream-runs | 38.64 | 273.5 | 0.00 | 0 | 0/12 |
| self-many-group | v47 | 50.95 | 353.5 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 48.10 | 332.8 | 0.00 | 0 | 0/12 |
| self-many-group | stream-direct | 52.87 | 358.6 | 0.00 | 0 | 0/12 |
| self-many-group | stream-runs | 53.45 | 369.6 | 0.00 | 0 | 0/12 |
| self-hot-group | v47 | 14.69 | 101.5 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 20.77 | 133.9 | 0.00 | 0 | 0/12 |
| self-hot-group | stream-direct | 15.03 | 101.8 | 0.00 | 0 | 0/12 |
| self-hot-group | stream-runs | 14.92 | 103.1 | 0.00 | 0 | 0/12 |
| self-spread-group | v47 | 14.99 | 100.9 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 20.50 | 129.3 | 0.00 | 0 | 0/12 |
| self-spread-group | stream-direct | 14.52 | 96.8 | 0.00 | 0 | 0/12 |
| self-spread-group | stream-runs | 14.84 | 101.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v47 | 119.49 | 718.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 148.91 | 1018.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | stream-direct | 113.57 | 691.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | stream-runs | 121.82 | 738.7 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v47 | 141.15 | 850.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 213.47 | 1411.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | stream-direct | 138.90 | 873.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | stream-runs | 152.11 | 955.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v47 | 3.42 | 16.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.36 | 11.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | stream-direct | 3.44 | 16.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | stream-runs | 3.61 | 16.7 | 0.00 | 0 | 0/12 |

[stream48-a](stream48-a-stats.csv)
