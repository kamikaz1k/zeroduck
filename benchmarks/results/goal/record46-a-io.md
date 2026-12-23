### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 67.26 | 265.2 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | gate-ready | 31.45 | 146.8 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | gate-compact | 31.00 | 139.8 | 0.00 | 0 | 0/8 |
| Q37 URL ranking | v45 | 29.94 | 144.2 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | DuckDB | 40.81 | 172.0 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | gate-ready | 17.05 | 78.9 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | gate-compact | 17.97 | 79.5 | 0.00 | 0 | 0/8 |
| Q38 Title ranking | v45 | 17.99 | 80.0 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | DuckDB | 465.62 | 3596.6 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | gate-ready | 330.58 | 2439.7 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | gate-compact | 283.53 | 2103.1 | 0.00 | 0 | 0/8 |
| Q6 distinct phrases | v45 | 306.23 | 2191.3 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | DuckDB | 452.62 | 3478.4 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | gate-ready | 297.50 | 2202.8 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | gate-compact | 277.97 | 2033.5 | 0.00 | 0 | 0/8 |
| Q13 phrase ranking | v45 | 365.55 | 2452.8 | 0.00 | 0 | 0/8 |
| report-Q14-100 | DuckDB | 1114.32 | 8576.3 | 9.85 | 0 | 8/8 |
| report-Q14-100 | gate-ready | 460.92 | 3370.5 | 0.00 | 0 | 0/8 |
| report-Q14-100 | gate-compact | 477.32 | 3462.4 | 0.00 | 0 | 0/8 |
| report-Q14-100 | v45 | 568.95 | 3976.0 | 0.00 | 0 | 0/8 |
| report-Q15-100 | DuckDB | 689.26 | 5298.1 | 0.00 | 0 | 0/8 |
| report-Q15-100 | gate-ready | 473.10 | 3476.2 | 0.00 | 0 | 0/8 |
| report-Q15-100 | gate-compact | 464.20 | 3441.2 | 0.00 | 0 | 0/8 |
| report-Q15-100 | v45 | 533.16 | 3750.8 | 0.00 | 0 | 0/8 |
| report-Q11-100 | DuckDB | 135.35 | 1022.2 | 0.00 | 0 | 0/8 |
| report-Q11-100 | gate-ready | 62.37 | 455.4 | 0.00 | 0 | 0/8 |
| report-Q11-100 | gate-compact | 58.74 | 412.6 | 0.00 | 0 | 0/8 |
| report-Q11-100 | v45 | 75.71 | 556.5 | 0.00 | 0 | 0/8 |
| report-Q9-100 | DuckDB | 563.40 | 4326.2 | 0.00 | 0 | 0/8 |
| report-Q9-100 | gate-ready | 323.94 | 2268.8 | 0.00 | 0 | 0/8 |
| report-Q9-100 | gate-compact | 312.60 | 2181.6 | 0.00 | 0 | 0/8 |
| report-Q9-100 | v45 | 296.21 | 2042.6 | 0.00 | 0 | 0/8 |
| phrases8 | DuckDB | 42.06 | 267.8 | 0.00 | 0 | 0/8 |
| phrases8 | gate-ready | 30.34 | 165.8 | 0.00 | 0 | 0/8 |
| phrases8 | gate-compact | 33.10 | 164.5 | 0.00 | 0 | 0/8 |
| phrases8 | v45 | 34.31 | 196.4 | 0.00 | 0 | 0/8 |
| top8 | DuckDB | 45.81 | 306.5 | 0.00 | 0 | 0/8 |
| top8 | gate-ready | 34.49 | 177.3 | 0.00 | 0 | 0/8 |
| top8 | gate-compact | 33.84 | 172.1 | 0.00 | 0 | 0/8 |
| top8 | v45 | 40.41 | 211.7 | 0.00 | 0 | 0/8 |
| report-Q14-8 | DuckDB | 80.79 | 549.2 | 0.00 | 0 | 0/8 |
| report-Q14-8 | gate-ready | 51.01 | 266.6 | 0.00 | 0 | 0/8 |
| report-Q14-8 | gate-compact | 51.73 | 269.0 | 0.00 | 0 | 0/8 |
| report-Q14-8 | v45 | 56.63 | 305.5 | 0.00 | 0 | 0/8 |
| report-Q15-8 | DuckDB | 68.89 | 441.5 | 0.00 | 0 | 0/8 |
| report-Q15-8 | gate-ready | 61.79 | 340.3 | 0.00 | 0 | 0/8 |
| report-Q15-8 | gate-compact | 54.96 | 310.4 | 0.00 | 0 | 0/8 |
| report-Q15-8 | v45 | 61.49 | 345.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | DuckDB | 15.32 | 74.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | gate-ready | 11.30 | 50.9 | 0.00 | 0 | 0/8 |
| report-Q11-8 | gate-compact | 10.40 | 50.7 | 0.00 | 0 | 0/8 |
| report-Q11-8 | v45 | 11.86 | 58.0 | 0.00 | 0 | 0/8 |
| report-Q9-8 | DuckDB | 41.37 | 269.8 | 0.00 | 0 | 0/8 |
| report-Q9-8 | gate-ready | 32.62 | 170.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | gate-compact | 32.98 | 174.3 | 0.00 | 0 | 0/8 |
| report-Q9-8 | v45 | 33.47 | 174.9 | 0.00 | 0 | 0/8 |
| self-many-group | DuckDB | 47.84 | 325.8 | 0.00 | 0 | 0/8 |
| self-many-group | gate-ready | 52.80 | 357.2 | 0.00 | 0 | 0/8 |
| self-many-group | gate-compact | 51.11 | 348.8 | 0.00 | 0 | 0/8 |
| self-many-group | v45 | 53.42 | 358.8 | 0.00 | 0 | 0/8 |
| self-spread-group | DuckDB | 20.44 | 129.9 | 0.00 | 0 | 0/8 |
| self-spread-group | gate-ready | 14.09 | 95.6 | 0.00 | 0 | 0/8 |
| self-spread-group | gate-compact | 19.46 | 140.9 | 0.00 | 0 | 0/8 |
| self-spread-group | v45 | 14.54 | 97.8 | 0.00 | 0 | 0/8 |
| self-hot-group | DuckDB | 22.67 | 144.5 | 0.00 | 0 | 0/8 |
| self-hot-group | gate-ready | 15.31 | 104.1 | 0.00 | 0 | 0/8 |
| self-hot-group | gate-compact | 15.54 | 105.7 | 0.00 | 0 | 0/8 |
| self-hot-group | v45 | 14.88 | 99.6 | 0.00 | 0 | 0/8 |
| self-dict-group | DuckDB | 6.82 | 35.2 | 0.00 | 0 | 0/8 |
| self-dict-group | gate-ready | 4.26 | 25.2 | 0.00 | 0 | 0/8 |
| self-dict-group | gate-compact | 4.37 | 27.2 | 0.00 | 0 | 0/8 |
| self-dict-group | v45 | 4.35 | 26.3 | 0.00 | 0 | 0/8 |
| composite-wide | DuckDB | 24.11 | 154.6 | 0.00 | 0 | 0/8 |
| composite-wide | gate-ready | 32.26 | 195.0 | 0.00 | 0 | 0/8 |
| composite-wide | gate-compact | 37.74 | 237.9 | 0.00 | 0 | 0/8 |
| composite-wide | v45 | 40.31 | 242.6 | 0.00 | 0 | 0/8 |
| composite-sparse | DuckDB | 7.24 | 34.1 | 0.00 | 0 | 0/8 |
| composite-sparse | gate-ready | 7.01 | 40.3 | 0.00 | 0 | 0/8 |
| composite-sparse | gate-compact | 5.93 | 31.9 | 0.00 | 0 | 0/8 |
| composite-sparse | v45 | 7.70 | 41.7 | 0.00 | 0 | 0/8 |
| composite-one | DuckDB | 19.86 | 117.8 | 0.00 | 0 | 0/8 |
| composite-one | gate-ready | 20.88 | 133.8 | 0.00 | 0 | 0/8 |
| composite-one | gate-compact | 20.21 | 134.5 | 0.00 | 0 | 0/8 |
| composite-one | v45 | 22.38 | 143.3 | 0.00 | 0 | 0/8 |
| composite-hot | DuckDB | 9.87 | 47.1 | 0.00 | 0 | 0/8 |
| composite-hot | gate-ready | 6.98 | 43.8 | 0.00 | 0 | 0/8 |
| composite-hot | gate-compact | 7.65 | 49.8 | 0.00 | 0 | 0/8 |
| composite-hot | v45 | 7.06 | 45.7 | 0.00 | 0 | 0/8 |
| distinct-wide | DuckDB | 24.98 | 142.8 | 0.00 | 0 | 0/8 |
| distinct-wide | gate-ready | 15.73 | 82.6 | 0.00 | 0 | 0/8 |
| distinct-wide | gate-compact | 17.95 | 85.9 | 0.00 | 0 | 0/8 |
| distinct-wide | v45 | 17.17 | 112.6 | 0.00 | 0 | 0/8 |
| distinct-sparse | DuckDB | 7.43 | 35.9 | 0.00 | 0 | 0/8 |
| distinct-sparse | gate-ready | 7.16 | 38.4 | 0.00 | 0 | 0/8 |
| distinct-sparse | gate-compact | 7.47 | 40.6 | 0.00 | 0 | 0/8 |
| distinct-sparse | v45 | 8.00 | 43.6 | 0.00 | 0 | 0/8 |
| distinct-one | DuckDB | 33.37 | 223.6 | 0.00 | 0 | 0/8 |
| distinct-one | gate-ready | 25.21 | 154.7 | 0.00 | 0 | 0/8 |
| distinct-one | gate-compact | 24.58 | 156.4 | 0.00 | 0 | 0/8 |
| distinct-one | v45 | 26.13 | 162.4 | 0.00 | 0 | 0/8 |
| distinct-hot | DuckDB | 23.84 | 149.8 | 0.00 | 0 | 0/8 |
| distinct-hot | gate-ready | 12.07 | 71.2 | 0.00 | 0 | 0/8 |
| distinct-hot | gate-compact | 11.60 | 68.0 | 0.00 | 0 | 0/8 |
| distinct-hot | v45 | 10.93 | 64.2 | 0.00 | 0 | 0/8 |
| mix-long | DuckDB | 17.97 | 104.2 | 0.00 | 0 | 0/8 |
| mix-long | gate-ready | 18.99 | 119.4 | 0.00 | 0 | 0/8 |
| mix-long | gate-compact | 18.38 | 110.1 | 0.00 | 0 | 0/8 |
| mix-long | v45 | 18.18 | 108.2 | 0.00 | 0 | 0/8 |
| mix-low | DuckDB | 13.74 | 77.1 | 0.00 | 0 | 0/8 |
| mix-low | gate-ready | 40.32 | 276.0 | 0.00 | 0 | 0/8 |
| mix-low | gate-compact | 37.87 | 265.6 | 0.00 | 0 | 0/8 |
| mix-low | v45 | 22.02 | 142.1 | 0.00 | 0 | 0/8 |
| mix-dense | DuckDB | 6.76 | 31.0 | 0.00 | 0 | 0/8 |
| mix-dense | gate-ready | 13.79 | 84.9 | 0.00 | 0 | 0/8 |
| mix-dense | gate-compact | 12.10 | 76.2 | 0.00 | 0 | 0/8 |
| mix-dense | v45 | 12.23 | 76.6 | 0.00 | 0 | 0/8 |
| mix-high | DuckDB | 14.55 | 82.8 | 0.00 | 0 | 0/8 |
| mix-high | gate-ready | 17.16 | 107.6 | 0.00 | 0 | 0/8 |
| mix-high | gate-compact | 18.56 | 111.1 | 0.00 | 0 | 0/8 |
| mix-high | v45 | 19.90 | 122.3 | 0.00 | 0 | 0/8 |
| mix-both | DuckDB | 10.61 | 60.9 | 0.00 | 0 | 0/8 |
| mix-both | gate-ready | 16.61 | 100.3 | 0.00 | 0 | 0/8 |
| mix-both | gate-compact | 16.51 | 98.2 | 0.00 | 0 | 0/8 |
| mix-both | v45 | 16.31 | 96.5 | 0.00 | 0 | 0/8 |

[record46-a](record46-a-stats.csv)
