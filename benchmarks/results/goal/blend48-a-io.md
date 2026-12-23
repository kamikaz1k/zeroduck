### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 27.38 | 127.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 61.21 | 245.9 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-seven | 26.55 | 121.8 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-blend | 26.86 | 122.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 13.30 | 60.3 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 36.48 | 148.7 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-seven | 13.79 | 61.1 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-blend | 14.00 | 61.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 277.38 | 2020.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 417.65 | 3205.0 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-seven | 261.36 | 1897.5 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-blend | 269.36 | 1962.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 262.35 | 1891.1 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | DuckDB | 433.92 | 3313.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-seven | 250.84 | 1788.2 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-blend | 267.07 | 1929.4 | 0.00 | 0 | 0/12 |
| large-8-exact | v46 | 131.93 | 897.2 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 83.84 | 614.5 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-seven | 137.57 | 960.4 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-blend | 135.90 | 942.5 | 0.00 | 0 | 0/12 |
| large-17-group | v46 | 414.60 | 3028.3 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 228.53 | 1755.6 | 0.00 | 0 | 0/12 |
| large-17-group | grow-seven | 366.10 | 2650.4 | 0.00 | 0 | 0/12 |
| large-17-group | grow-blend | 321.63 | 2345.1 | 0.00 | 0 | 0/12 |
| large-24-exact | v46 | 780.05 | 5865.8 | 0.00 | 0 | 0/12 |
| large-24-exact | DuckDB | 280.47 | 2174.8 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-seven | 630.27 | 4641.0 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-blend | 561.31 | 4199.9 | 0.00 | 0 | 0/12 |
| large-27-exact | v46 | 796.40 | 6013.8 | 0.00 | 0 | 0/12 |
| large-27-exact | DuckDB | 347.79 | 2683.3 | 0.00 | 0 | 0/12 |
| large-27-exact | grow-seven | 846.65 | 6217.5 | 0.00 | 0 | 0/12 |
| large-27-exact | grow-blend | 765.84 | 5573.2 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 420.05 | 3028.9 | 0.00 | 0 | 5/12 |
| report-Q14-100 | DuckDB | 999.00 | 7702.6 | 3.99 | 0 | 12/12 |
| report-Q14-100 | grow-seven | 408.21 | 2971.2 | 0.00 | 0 | 2/12 |
| report-Q14-100 | grow-blend | 435.34 | 3172.0 | 0.00 | 0 | 4/12 |
| report-Q15-100 | v46 | 485.62 | 3606.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 749.88 | 5776.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-seven | 577.79 | 4287.4 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-blend | 451.75 | 3369.5 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 29.02 | 151.9 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 37.92 | 235.9 | 0.00 | 0 | 0/12 |
| phrases8 | grow-seven | 29.53 | 160.1 | 0.00 | 0 | 0/12 |
| phrases8 | grow-blend | 29.00 | 153.6 | 0.00 | 0 | 0/12 |
| top8 | v46 | 34.44 | 165.5 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 41.33 | 266.1 | 0.00 | 0 | 0/12 |
| top8 | grow-seven | 33.53 | 163.3 | 0.00 | 0 | 0/12 |
| top8 | grow-blend | 33.09 | 161.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 49.41 | 260.6 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 74.44 | 501.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-seven | 48.91 | 252.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-blend | 51.21 | 259.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 55.70 | 308.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 60.42 | 396.3 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-seven | 59.05 | 320.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-blend | 56.35 | 292.0 | 0.00 | 0 | 0/12 |
| self-spread-group | v46 | 12.38 | 82.9 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.07 | 121.4 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-seven | 12.63 | 85.9 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-blend | 12.69 | 87.5 | 0.00 | 0 | 0/12 |
| self-many-group | v46 | 49.19 | 332.6 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 43.52 | 296.8 | 0.00 | 0 | 0/12 |
| self-many-group | grow-seven | 50.47 | 339.1 | 0.00 | 0 | 0/12 |
| self-many-group | grow-blend | 51.41 | 350.7 | 0.00 | 0 | 0/12 |
| self-hot-group | v46 | 13.87 | 94.6 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 20.79 | 126.3 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-seven | 14.07 | 96.9 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-blend | 14.03 | 95.9 | 0.00 | 0 | 0/12 |
| self-many-exact | v46 | 30.16 | 203.4 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 40.38 | 277.0 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-seven | 31.75 | 218.8 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-blend | 31.00 | 212.7 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v46 | 86.74 | 601.7 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 45.06 | 307.3 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-seven | 90.03 | 598.6 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-blend | 84.70 | 567.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v46 | 124.49 | 747.8 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 168.50 | 1154.2 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-seven | 134.42 | 800.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-blend | 129.99 | 790.6 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v46 | 104.32 | 629.0 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 141.98 | 967.5 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-seven | 124.53 | 729.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-blend | 121.56 | 728.7 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v46 | 109.98 | 660.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 153.51 | 1051.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-seven | 138.16 | 813.3 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-blend | 135.93 | 843.9 | 0.00 | 0 | 0/12 |
| short-be7-group | v46 | 3.20 | 15.5 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 4.16 | 17.3 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-seven | 2.84 | 15.7 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-blend | 2.89 | 15.8 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v46 | 5.22 | 23.2 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 4.41 | 16.4 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-seven | 4.40 | 21.7 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-blend | 4.73 | 22.9 | 0.00 | 0 | 0/12 |
| large-1-exact | v46 | 15.46 | 91.7 | 0.00 | 0 | 0/12 |
| large-1-exact | DuckDB | 13.49 | 68.2 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-seven | 16.35 | 94.6 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-blend | 16.27 | 97.4 | 0.00 | 0 | 0/12 |
| large-2-exact | v46 | 33.10 | 203.2 | 0.00 | 0 | 0/12 |
| large-2-exact | DuckDB | 27.94 | 166.5 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-seven | 31.06 | 192.4 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-blend | 32.49 | 201.1 | 0.00 | 0 | 0/12 |
| large-4-exact | v46 | 51.17 | 335.2 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 42.84 | 288.4 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-seven | 63.27 | 411.6 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-blend | 65.89 | 430.6 | 0.00 | 0 | 0/12 |
| large-12-exact | v46 | 227.24 | 1618.7 | 0.00 | 0 | 0/12 |
| large-12-exact | DuckDB | 117.56 | 897.0 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-seven | 194.78 | 1391.5 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-blend | 201.98 | 1435.9 | 0.00 | 0 | 0/12 |
| short-be3-group | v46 | 3.00 | 15.5 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 4.68 | 18.2 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-seven | 3.33 | 16.9 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-blend | 3.17 | 16.1 | 0.00 | 0 | 0/12 |
| mix-high | v46 | 16.30 | 95.9 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 11.42 | 68.0 | 0.00 | 0 | 0/12 |
| mix-high | grow-seven | 16.13 | 95.8 | 0.00 | 0 | 0/12 |
| mix-high | grow-blend | 16.03 | 95.5 | 0.00 | 0 | 0/12 |
| mix-long | v46 | 15.61 | 91.4 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 15.05 | 93.3 | 0.00 | 0 | 0/12 |
| mix-long | grow-seven | 15.73 | 89.0 | 0.00 | 0 | 0/12 |
| mix-long | grow-blend | 15.51 | 91.4 | 0.00 | 0 | 0/12 |
| composite-wide | v46 | 24.79 | 142.3 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 17.20 | 110.9 | 0.00 | 0 | 0/12 |
| composite-wide | grow-seven | 24.22 | 142.9 | 0.00 | 0 | 0/12 |
| composite-wide | grow-blend | 23.99 | 141.3 | 0.00 | 0 | 0/12 |

[blend48-a](blend48-a-stats.csv)
