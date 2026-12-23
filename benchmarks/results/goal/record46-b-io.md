### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.63 | 250.1 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | gate-compact | 29.09 | 132.8 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | gate-ready | 27.66 | 126.5 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v45 | 29.98 | 140.0 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 39.23 | 170.8 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | gate-compact | 15.58 | 70.1 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | gate-ready | 17.27 | 74.3 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v45 | 15.45 | 67.3 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 477.57 | 3676.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | gate-compact | 276.04 | 2031.9 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | gate-ready | 307.24 | 2271.4 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | v45 | 310.56 | 2233.2 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | DuckDB | 965.00 | 7402.3 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | gate-compact | 629.19 | 4533.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | gate-ready | 417.03 | 2998.9 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | v45 | 1004.82 | 7409.2 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 10.27 | 59.4 | 0.00 | 0 | 0/8 |
| mix-both | gate-compact | 17.70 | 109.6 | 0.00 | 0 | 0/8 |
| mix-both | gate-ready | 16.10 | 98.5 | 0.00 | 0 | 0/8 |
| mix-both | v45 | 16.08 | 95.2 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 12.76 | 70.8 | 0.00 | 0 | 0/8 |
| mix-high | gate-compact | 17.21 | 106.6 | 0.00 | 0 | 0/8 |
| mix-high | gate-ready | 18.73 | 110.1 | 0.00 | 0 | 0/8 |
| mix-high | v45 | 18.52 | 116.7 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 6.37 | 27.1 | 0.00 | 0 | 0/8 |
| mix-dense | gate-compact | 11.78 | 75.6 | 0.00 | 0 | 0/8 |
| mix-dense | gate-ready | 12.17 | 73.5 | 0.00 | 0 | 0/8 |
| mix-dense | v45 | 11.50 | 72.3 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 14.24 | 80.0 | 0.00 | 0 | 0/8 |
| mix-low | gate-compact | 18.66 | 109.7 | 0.00 | 0 | 0/8 |
| mix-low | gate-ready | 18.77 | 103.7 | 0.00 | 0 | 0/8 |
| mix-low | v45 | 17.88 | 107.2 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 17.42 | 106.5 | 0.00 | 0 | 0/8 |
| mix-long | gate-compact | 17.79 | 104.3 | 0.00 | 0 | 0/8 |
| mix-long | gate-ready | 17.88 | 107.3 | 0.00 | 0 | 0/8 |
| mix-long | v45 | 16.93 | 103.6 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 18.65 | 118.5 | 0.00 | 0 | 0/8 |
| distinct-hot | gate-compact | 10.53 | 61.5 | 0.00 | 0 | 0/8 |
| distinct-hot | gate-ready | 10.37 | 61.9 | 0.00 | 0 | 0/8 |
| distinct-hot | v45 | 9.89 | 60.0 | 0.00 | 0 | 0/8 |
| distinct-one | DuckDB | 32.26 | 222.1 | 0.00 | 0 | 0/8 |
| distinct-one | gate-compact | 26.38 | 165.2 | 0.00 | 0 | 0/8 |
| distinct-one | gate-ready | 25.78 | 163.3 | 0.00 | 0 | 0/8 |
| distinct-one | v45 | 26.43 | 166.0 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 9.23 | 47.7 | 0.00 | 0 | 0/8 |
| distinct-sparse | gate-compact | 11.50 | 58.9 | 0.00 | 0 | 0/8 |
| distinct-sparse | gate-ready | 11.83 | 69.4 | 0.00 | 0 | 0/8 |
| distinct-sparse | v45 | 11.10 | 54.7 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 30.42 | 197.4 | 0.00 | 0 | 0/8 |
| distinct-wide | gate-compact | 17.98 | 119.1 | 0.00 | 0 | 0/8 |
| distinct-wide | gate-ready | 19.18 | 125.6 | 0.00 | 0 | 0/8 |
| distinct-wide | v45 | 18.61 | 118.5 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 8.11 | 42.8 | 0.00 | 0 | 0/8 |
| composite-hot | gate-compact | 7.09 | 45.0 | 0.00 | 0 | 0/8 |
| composite-hot | gate-ready | 6.77 | 43.3 | 0.00 | 0 | 0/8 |
| composite-hot | v45 | 6.63 | 42.6 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 19.43 | 121.9 | 0.00 | 0 | 0/8 |
| composite-one | gate-compact | 20.42 | 134.1 | 0.00 | 0 | 0/8 |
| composite-one | gate-ready | 22.01 | 142.2 | 0.00 | 0 | 0/8 |
| composite-one | v45 | 24.72 | 158.2 | 0.00 | 0 | 0/8 |
| composite-sparse | DuckDB | 6.56 | 31.6 | 0.00 | 0 | 0/8 |
| composite-sparse | gate-compact | 5.66 | 33.2 | 0.00 | 0 | 0/8 |
| composite-sparse | gate-ready | 5.71 | 32.6 | 0.00 | 0 | 0/8 |
| composite-sparse | v45 | 6.72 | 37.0 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 22.39 | 139.9 | 0.00 | 0 | 0/8 |
| composite-wide | gate-compact | 33.30 | 209.7 | 0.00 | 0 | 0/8 |
| composite-wide | gate-ready | 44.31 | 226.7 | 0.00 | 0 | 0/8 |
| composite-wide | v45 | 43.10 | 245.3 | 0.00 | 0 | 0/8 |
| self-dict-group | DuckDB | 6.55 | 32.7 | 0.00 | 0 | 0/8 |
| self-dict-group | gate-compact | 4.59 | 26.7 | 0.00 | 0 | 0/8 |
| self-dict-group | gate-ready | 4.00 | 24.9 | 0.00 | 0 | 0/8 |
| self-dict-group | v45 | 4.32 | 27.2 | 0.00 | 0 | 0/8 |
| self-hot-group | DuckDB | 21.91 | 144.3 | 0.00 | 0 | 0/8 |
| self-hot-group | gate-compact | 15.75 | 108.9 | 0.00 | 0 | 0/8 |
| self-hot-group | gate-ready | 15.48 | 105.5 | 0.00 | 0 | 0/8 |
| self-hot-group | v45 | 14.44 | 101.5 | 0.00 | 0 | 0/8 |
| self-spread-group | DuckDB | 19.53 | 124.3 | 0.00 | 0 | 0/8 |
| self-spread-group | gate-compact | 25.72 | 185.6 | 0.00 | 0 | 0/8 |
| self-spread-group | gate-ready | 14.95 | 102.1 | 0.00 | 0 | 0/8 |
| self-spread-group | v45 | 15.17 | 103.5 | 0.00 | 0 | 0/8 |
| self-many-group | DuckDB | 50.66 | 345.9 | 0.00 | 0 | 0/8 |
| self-many-group | gate-compact | 52.02 | 360.5 | 0.00 | 0 | 0/8 |
| self-many-group | gate-ready | 60.22 | 409.7 | 0.00 | 0 | 0/8 |
| self-many-group | v45 | 50.66 | 336.9 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 36.69 | 227.9 | 0.00 | 0 | 0/8 |
| report-Q9-8 | gate-compact | 31.71 | 164.7 | 0.00 | 0 | 0/8 |
| report-Q9-8 | gate-ready | 30.05 | 150.5 | 0.00 | 0 | 0/8 |
| report-Q9-8 | v45 | 31.67 | 175.0 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 25.06 | 121.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | gate-compact | 14.03 | 56.5 | 0.00 | 0 | 0/8 |
| report-Q11-8 | gate-ready | 15.36 | 68.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | v45 | 14.54 | 66.6 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 83.93 | 574.6 | 0.00 | 0 | 0/8 |
| report-Q15-8 | gate-compact | 80.13 | 500.8 | 0.00 | 0 | 0/8 |
| report-Q15-8 | gate-ready | 65.16 | 376.7 | 0.00 | 0 | 0/8 |
| report-Q15-8 | v45 | 69.24 | 391.1 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 86.24 | 596.8 | 0.00 | 0 | 0/8 |
| report-Q14-8 | gate-compact | 52.43 | 289.8 | 0.00 | 0 | 0/8 |
| report-Q14-8 | gate-ready | 50.37 | 289.9 | 0.00 | 0 | 0/8 |
| report-Q14-8 | v45 | 56.70 | 305.3 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 60.76 | 400.4 | 0.00 | 0 | 0/8 |
| top8 | gate-compact | 41.00 | 215.2 | 0.00 | 0 | 0/8 |
| top8 | gate-ready | 36.96 | 203.8 | 0.00 | 0 | 0/8 |
| top8 | v45 | 41.62 | 227.7 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 39.11 | 243.5 | 0.00 | 0 | 0/8 |
| phrases8 | gate-compact | 29.55 | 166.0 | 0.00 | 0 | 0/8 |
| phrases8 | gate-ready | 30.64 | 166.9 | 0.00 | 0 | 0/8 |
| phrases8 | v45 | 35.22 | 181.9 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 571.94 | 4407.5 | 0.00 | 0 | 0/8 |
| report-Q9-100 | gate-compact | 295.97 | 2033.3 | 0.00 | 0 | 0/8 |
| report-Q9-100 | gate-ready | 310.84 | 2181.9 | 0.00 | 0 | 0/8 |
| report-Q9-100 | v45 | 315.03 | 2170.0 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 137.01 | 1039.9 | 0.00 | 0 | 0/8 |
| report-Q11-100 | gate-compact | 61.83 | 429.9 | 0.00 | 0 | 0/8 |
| report-Q11-100 | gate-ready | 60.24 | 435.0 | 0.00 | 0 | 0/8 |
| report-Q11-100 | v45 | 77.19 | 572.5 | 0.00 | 0 | 0/8 |
| report-Q15-100 | DuckDB | 940.13 | 7151.8 | 0.00 | 0 | 0/8 |
| report-Q15-100 | gate-compact | 538.58 | 4009.6 | 0.00 | 0 | 0/8 |
| report-Q15-100 | gate-ready | 521.70 | 3950.8 | 0.00 | 0 | 0/8 |
| report-Q15-100 | v45 | 604.27 | 4218.1 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 2401.08 | 18287.5 | 20.03 | 0 | 8/8 |
| report-Q14-100 | gate-compact | 960.37 | 7295.9 | 0.00 | 0 | 0/8 |
| report-Q14-100 | gate-ready | 852.39 | 6501.5 | 0.00 | 0 | 0/8 |
| report-Q14-100 | v45 | 738.57 | 5246.0 | 0.00 | 0 | 0/8 |

[record46-b](record46-b-stats.csv)
