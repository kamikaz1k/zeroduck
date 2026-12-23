### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 28.16 | 127.7 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 58.85 | 231.5 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | grow-seven | 27.07 | 124.3 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | grow-blend | 27.43 | 126.6 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v46 | 12.95 | 58.5 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 33.99 | 143.8 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | grow-seven | 13.60 | 59.7 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | grow-blend | 13.12 | 58.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v46 | 277.38 | 1998.7 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 448.84 | 3439.0 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | grow-seven | 286.32 | 2012.2 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | grow-blend | 269.36 | 1964.0 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | v46 | 274.46 | 2021.4 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | DuckDB | 443.35 | 3419.3 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | grow-seven | 266.36 | 1930.2 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | grow-blend | 281.44 | 2044.5 | 0.00 | 0 | 0/24 |
| large-8-exact | v46 | 145.20 | 988.7 | 0.00 | 0 | 0/24 |
| large-8-exact | DuckDB | 87.47 | 639.6 | 0.00 | 0 | 0/24 |
| large-8-exact | grow-seven | 133.79 | 925.3 | 0.00 | 0 | 0/24 |
| large-8-exact | grow-blend | 142.46 | 984.4 | 0.00 | 0 | 0/24 |
| large-17-group | v46 | 426.52 | 3168.0 | 0.00 | 0 | 0/24 |
| large-17-group | DuckDB | 241.99 | 1865.6 | 0.00 | 0 | 0/24 |
| large-17-group | grow-seven | 349.78 | 2527.8 | 0.00 | 0 | 0/24 |
| large-17-group | grow-blend | 329.28 | 2411.1 | 0.00 | 0 | 0/24 |
| large-24-exact | v46 | 695.81 | 5199.6 | 0.00 | 0 | 0/24 |
| large-24-exact | DuckDB | 295.90 | 2260.9 | 0.00 | 0 | 0/24 |
| large-24-exact | grow-seven | 610.43 | 4521.3 | 0.00 | 0 | 0/24 |
| large-24-exact | grow-blend | 585.26 | 4281.3 | 0.00 | 0 | 0/24 |
| large-27-exact | v46 | 862.72 | 6469.9 | 0.00 | 0 | 0/24 |
| large-27-exact | DuckDB | 387.59 | 2992.4 | 0.00 | 0 | 0/24 |
| large-27-exact | grow-seven | 874.00 | 6409.8 | 0.00 | 0 | 0/24 |
| large-27-exact | grow-blend | 813.21 | 6054.7 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v46 | 448.34 | 3293.2 | 0.00 | 0 | 5/24 |
| report-Q14-100 | DuckDB | 966.37 | 7497.2 | 3.99 | 0 | 20/24 |
| report-Q14-100 | grow-seven | 444.50 | 3240.6 | 0.00 | 0 | 2/24 |
| report-Q14-100 | grow-blend | 432.31 | 3165.8 | 0.00 | 0 | 4/24 |
| report-Q15-100 | v46 | 423.14 | 3136.2 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 707.05 | 5400.2 | 0.00 | 0 | 0/24 |
| report-Q15-100 | grow-seven | 485.87 | 3620.9 | 0.00 | 0 | 0/24 |
| report-Q15-100 | grow-blend | 471.28 | 3544.9 | 0.00 | 0 | 0/24 |
| phrases8 | v46 | 28.88 | 153.7 | 0.00 | 0 | 0/24 |
| phrases8 | DuckDB | 38.10 | 237.9 | 0.00 | 0 | 0/24 |
| phrases8 | grow-seven | 29.04 | 158.4 | 0.00 | 0 | 0/24 |
| phrases8 | grow-blend | 28.86 | 155.4 | 0.00 | 0 | 0/24 |
| top8 | v46 | 33.99 | 169.3 | 0.00 | 0 | 0/24 |
| top8 | DuckDB | 42.41 | 278.7 | 0.00 | 0 | 0/24 |
| top8 | grow-seven | 33.22 | 162.5 | 0.00 | 0 | 0/24 |
| top8 | grow-blend | 33.46 | 161.7 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v46 | 49.02 | 260.6 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 74.98 | 505.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | grow-seven | 48.31 | 250.6 | 0.00 | 0 | 0/24 |
| report-Q14-8 | grow-blend | 50.00 | 254.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v46 | 54.00 | 281.4 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 60.42 | 397.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | grow-seven | 56.33 | 315.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | grow-blend | 53.15 | 279.7 | 0.00 | 0 | 0/24 |
| self-spread-group | v46 | 12.40 | 83.7 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 19.46 | 121.4 | 0.00 | 0 | 0/24 |
| self-spread-group | grow-seven | 12.45 | 85.2 | 0.00 | 0 | 0/24 |
| self-spread-group | grow-blend | 12.84 | 87.0 | 0.00 | 0 | 0/24 |
| self-many-group | v46 | 45.16 | 317.7 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 42.09 | 288.4 | 0.00 | 0 | 0/24 |
| self-many-group | grow-seven | 45.67 | 317.2 | 0.00 | 0 | 0/24 |
| self-many-group | grow-blend | 47.01 | 317.1 | 0.00 | 0 | 0/24 |
| self-hot-group | v46 | 13.87 | 94.0 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 20.05 | 126.7 | 0.00 | 0 | 0/24 |
| self-hot-group | grow-seven | 13.86 | 96.4 | 0.00 | 0 | 0/24 |
| self-hot-group | grow-blend | 13.78 | 95.1 | 0.00 | 0 | 0/24 |
| self-many-exact | v46 | 29.45 | 201.5 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 38.65 | 271.5 | 0.00 | 0 | 0/24 |
| self-many-exact | grow-seven | 30.48 | 208.4 | 0.00 | 0 | 0/24 |
| self-many-exact | grow-blend | 30.73 | 209.0 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | v46 | 83.92 | 583.4 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | DuckDB | 46.22 | 317.7 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | grow-seven | 84.16 | 572.2 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | grow-blend | 80.40 | 556.0 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v46 | 120.17 | 754.4 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 175.28 | 1191.5 | 0.00 | 0 | 0/24 |
| exact-Title-8 | grow-seven | 137.15 | 833.6 | 0.00 | 0 | 0/24 |
| exact-Title-8 | grow-blend | 133.03 | 794.3 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v46 | 106.86 | 641.3 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 151.26 | 1022.1 | 0.00 | 0 | 0/24 |
| exact-URL-8 | grow-seven | 125.17 | 770.2 | 0.00 | 0 | 0/24 |
| exact-URL-8 | grow-blend | 122.69 | 744.8 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | v46 | 116.17 | 735.1 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | DuckDB | 157.95 | 1090.5 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | grow-seven | 135.14 | 810.5 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | grow-blend | 145.67 | 880.7 | 0.00 | 0 | 0/24 |
| short-be7-group | v46 | 2.80 | 15.4 | 0.00 | 0 | 0/24 |
| short-be7-group | DuckDB | 4.06 | 16.7 | 0.00 | 0 | 0/24 |
| short-be7-group | grow-seven | 2.84 | 15.5 | 0.00 | 0 | 0/24 |
| short-be7-group | grow-blend | 2.71 | 15.2 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v46 | 3.77 | 17.7 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.54 | 12.8 | 0.00 | 0 | 0/24 |
| short-collisions-exact | grow-seven | 3.88 | 17.1 | 0.00 | 0 | 0/24 |
| short-collisions-exact | grow-blend | 3.92 | 17.3 | 0.00 | 0 | 0/24 |
| large-1-exact | v46 | 15.21 | 90.5 | 0.00 | 0 | 0/24 |
| large-1-exact | DuckDB | 13.22 | 66.8 | 0.00 | 0 | 0/24 |
| large-1-exact | grow-seven | 15.28 | 90.0 | 0.00 | 0 | 0/24 |
| large-1-exact | grow-blend | 14.95 | 92.5 | 0.00 | 0 | 0/24 |
| large-2-exact | v46 | 28.92 | 177.0 | 0.00 | 0 | 0/24 |
| large-2-exact | DuckDB | 24.73 | 151.0 | 0.00 | 0 | 0/24 |
| large-2-exact | grow-seven | 28.86 | 179.0 | 0.00 | 0 | 0/24 |
| large-2-exact | grow-blend | 28.31 | 180.0 | 0.00 | 0 | 0/24 |
| large-4-exact | v46 | 53.87 | 341.0 | 0.00 | 0 | 0/24 |
| large-4-exact | DuckDB | 44.13 | 309.0 | 0.00 | 0 | 0/24 |
| large-4-exact | grow-seven | 67.04 | 425.9 | 0.00 | 0 | 0/24 |
| large-4-exact | grow-blend | 67.76 | 441.4 | 0.00 | 0 | 0/24 |
| large-12-exact | v46 | 230.32 | 1652.2 | 0.00 | 0 | 0/24 |
| large-12-exact | DuckDB | 119.03 | 899.3 | 0.00 | 0 | 0/24 |
| large-12-exact | grow-seven | 210.36 | 1485.0 | 0.00 | 0 | 0/24 |
| large-12-exact | grow-blend | 197.67 | 1408.1 | 0.00 | 0 | 0/24 |
| short-be3-group | v46 | 2.93 | 15.4 | 0.00 | 0 | 0/24 |
| short-be3-group | DuckDB | 4.68 | 17.6 | 0.00 | 0 | 0/24 |
| short-be3-group | grow-seven | 2.94 | 15.9 | 0.00 | 0 | 0/24 |
| short-be3-group | grow-blend | 2.86 | 15.8 | 0.00 | 0 | 0/24 |
| mix-high | v46 | 16.11 | 95.4 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 11.17 | 65.1 | 0.00 | 0 | 0/24 |
| mix-high | grow-seven | 15.98 | 94.4 | 0.00 | 0 | 0/24 |
| mix-high | grow-blend | 16.00 | 95.5 | 0.00 | 0 | 0/24 |
| mix-long | v46 | 15.81 | 93.2 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 15.10 | 94.8 | 0.00 | 0 | 0/24 |
| mix-long | grow-seven | 15.87 | 92.6 | 0.00 | 0 | 0/24 |
| mix-long | grow-blend | 16.08 | 93.9 | 0.00 | 0 | 0/24 |
| composite-wide | v46 | 24.90 | 143.8 | 0.00 | 0 | 0/24 |
| composite-wide | DuckDB | 17.53 | 112.4 | 0.00 | 0 | 0/24 |
| composite-wide | grow-seven | 24.59 | 144.1 | 0.00 | 0 | 0/24 |
| composite-wide | grow-blend | 24.77 | 142.6 | 0.00 | 0 | 0/24 |

[blend48-a](blend48-a-stats.csv) · [blend48-b](blend48-b-stats.csv)
