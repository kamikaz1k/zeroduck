### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 27.55 | 124.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 56.27 | 221.3 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-seven | 27.14 | 126.0 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-span | 26.69 | 120.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 13.62 | 64.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 38.43 | 163.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-seven | 14.78 | 66.8 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-span | 14.50 | 65.3 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 242.47 | 1777.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 387.12 | 2976.9 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-seven | 240.29 | 1749.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-span | 231.97 | 1681.9 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 274.52 | 1985.6 | 0.00 | 0 | 1/12 |
| Q13 phrase ranking | DuckDB | 432.68 | 3343.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-seven | 271.11 | 1973.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-span | 273.66 | 2015.2 | 0.00 | 0 | 1/12 |
| large-8-exact | v46 | 137.23 | 931.2 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 89.08 | 660.7 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-seven | 131.60 | 883.6 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-span | 260.61 | 1792.3 | 0.00 | 0 | 0/12 |
| large-17-group | v46 | 403.84 | 2981.3 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 264.83 | 2053.1 | 0.00 | 0 | 0/12 |
| large-17-group | grow-seven | 310.38 | 2228.4 | 0.00 | 0 | 0/12 |
| large-17-group | grow-span | 1956.65 | 13719.7 | 0.00 | 0 | 0/12 |
| large-24-exact | v46 | 693.52 | 5237.5 | 0.00 | 0 | 0/12 |
| large-24-exact | DuckDB | 393.91 | 2937.0 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-seven | 636.38 | 4687.6 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-span | 12744.66 | 88278.6 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 474.07 | 3400.8 | 0.00 | 0 | 2/12 |
| report-Q14-100 | DuckDB | 1237.02 | 9521.8 | 17.46 | 0 | 10/12 |
| report-Q14-100 | grow-seven | 469.87 | 3458.6 | 0.00 | 0 | 1/12 |
| report-Q14-100 | grow-span | 573.05 | 4195.0 | 0.00 | 0 | 3/12 |
| report-Q15-100 | v46 | 398.41 | 2929.0 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 567.27 | 4372.7 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-seven | 391.98 | 2899.5 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-span | 390.13 | 2895.3 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 35.01 | 180.5 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 48.28 | 313.6 | 0.00 | 0 | 0/12 |
| phrases8 | grow-seven | 37.81 | 211.1 | 0.00 | 0 | 0/12 |
| phrases8 | grow-span | 38.85 | 237.4 | 0.00 | 0 | 0/12 |
| top8 | v46 | 39.40 | 206.2 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 61.45 | 395.7 | 0.00 | 0 | 0/12 |
| top8 | grow-seven | 45.69 | 251.3 | 0.00 | 0 | 0/12 |
| top8 | grow-span | 38.40 | 203.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 50.64 | 268.7 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 85.23 | 574.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-seven | 67.01 | 376.1 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-span | 54.78 | 295.8 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 62.37 | 316.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 67.07 | 446.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-seven | 64.47 | 344.9 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-span | 54.53 | 297.0 | 0.00 | 0 | 0/12 |
| self-spread-group | v46 | 12.46 | 82.7 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 19.78 | 119.3 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-seven | 12.21 | 82.3 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-span | 13.07 | 82.9 | 0.00 | 0 | 0/12 |
| self-many-group | v46 | 47.88 | 328.5 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 49.28 | 339.7 | 0.00 | 0 | 0/12 |
| self-many-group | grow-seven | 48.31 | 329.0 | 0.00 | 0 | 0/12 |
| self-many-group | grow-span | 48.73 | 331.5 | 0.00 | 0 | 0/12 |
| self-hot-group | v46 | 15.44 | 102.4 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 22.20 | 142.8 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-seven | 15.65 | 103.9 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-span | 15.20 | 103.4 | 0.00 | 0 | 0/12 |
| self-many-exact | v46 | 32.24 | 223.8 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 41.12 | 272.7 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-seven | 32.35 | 222.2 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-span | 34.22 | 233.3 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v46 | 86.95 | 588.4 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 48.22 | 330.4 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-seven | 84.69 | 573.4 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-span | 85.67 | 587.5 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v46 | 150.96 | 950.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 177.28 | 1198.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-seven | 137.72 | 840.9 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-span | 156.56 | 976.4 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v46 | 115.54 | 709.3 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 173.47 | 1150.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-seven | 139.43 | 792.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-span | 142.68 | 847.4 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v46 | 115.94 | 748.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 166.56 | 1114.9 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-seven | 132.42 | 791.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-span | 129.28 | 767.5 | 0.00 | 0 | 0/12 |
| short-be7-group | v46 | 2.70 | 15.2 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 3.94 | 16.1 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-seven | 2.74 | 15.5 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-span | 2.67 | 15.1 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v46 | 3.55 | 17.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.60 | 13.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-seven | 3.66 | 17.0 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-span | 3.84 | 17.1 | 0.00 | 0 | 0/12 |
| large-1-exact | v46 | 14.62 | 90.2 | 0.00 | 0 | 0/12 |
| large-1-exact | DuckDB | 11.88 | 64.8 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-seven | 14.91 | 91.7 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-span | 16.11 | 90.5 | 0.00 | 0 | 0/12 |
| large-2-exact | v46 | 29.00 | 179.3 | 0.00 | 0 | 0/12 |
| large-2-exact | DuckDB | 23.30 | 142.7 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-seven | 26.51 | 172.0 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-span | 27.02 | 177.2 | 0.00 | 0 | 0/12 |
| large-4-exact | v46 | 58.71 | 363.4 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 42.93 | 303.0 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-seven | 67.93 | 452.0 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-span | 76.74 | 472.3 | 0.00 | 0 | 0/12 |
| large-12-exact | v46 | 225.28 | 1589.6 | 0.00 | 0 | 0/12 |
| large-12-exact | DuckDB | 127.84 | 967.7 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-seven | 198.60 | 1435.1 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-span | 650.93 | 4608.2 | 0.00 | 0 | 0/12 |
| short-be3-group | v46 | 4.37 | 21.9 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 5.88 | 25.7 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-seven | 3.63 | 19.3 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-span | 4.05 | 20.8 | 0.00 | 0 | 0/12 |
| mix-high | v46 | 15.74 | 92.8 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 11.10 | 63.7 | 0.00 | 0 | 0/12 |
| mix-high | grow-seven | 16.08 | 94.8 | 0.00 | 0 | 0/12 |
| mix-high | grow-span | 16.53 | 99.9 | 0.00 | 0 | 0/12 |
| mix-long | v46 | 28.83 | 192.6 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 24.09 | 144.8 | 0.00 | 0 | 0/12 |
| mix-long | grow-seven | 20.57 | 122.7 | 0.00 | 0 | 0/12 |
| mix-long | grow-span | 24.48 | 155.4 | 0.00 | 0 | 0/12 |
| composite-wide | v46 | 27.16 | 159.2 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 19.95 | 119.4 | 0.00 | 0 | 0/12 |
| composite-wide | grow-seven | 26.42 | 155.3 | 0.00 | 0 | 0/12 |
| composite-wide | grow-span | 31.71 | 200.2 | 0.00 | 0 | 0/12 |

[seven47-a](seven47-a-stats.csv)
