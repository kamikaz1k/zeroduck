### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 27.37 | 122.7 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | DuckDB | 56.12 | 226.0 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | grow-seven | 27.14 | 124.5 | 0.00 | 0 | 0/24 |
| Q37 URL ranking | grow-span | 26.35 | 119.9 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | v46 | 13.76 | 62.1 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | DuckDB | 37.34 | 157.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | grow-seven | 15.21 | 68.4 | 0.00 | 0 | 0/24 |
| Q38 Title ranking | grow-span | 13.73 | 62.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | v46 | 244.67 | 1783.5 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | DuckDB | 402.56 | 3065.8 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | grow-seven | 242.19 | 1780.4 | 0.00 | 0 | 0/24 |
| Q6 distinct phrases | grow-span | 241.12 | 1758.5 | 0.00 | 0 | 1/24 |
| Q13 phrase ranking | v46 | 269.25 | 1956.2 | 0.00 | 0 | 4/24 |
| Q13 phrase ranking | DuckDB | 528.56 | 4043.7 | 0.00 | 0 | 0/24 |
| Q13 phrase ranking | grow-seven | 265.10 | 1905.5 | 0.00 | 0 | 2/24 |
| Q13 phrase ranking | grow-span | 279.09 | 2034.4 | 0.00 | 0 | 7/24 |
| large-8-exact | v46 | 137.23 | 931.2 | 0.00 | 0 | 0/24 |
| large-8-exact | DuckDB | 80.46 | 608.5 | 0.00 | 0 | 0/24 |
| large-8-exact | grow-seven | 125.67 | 868.0 | 0.00 | 0 | 0/24 |
| large-8-exact | grow-span | 237.86 | 1631.5 | 0.00 | 0 | 0/24 |
| large-17-group | v46 | 401.36 | 2942.6 | 0.00 | 0 | 0/24 |
| large-17-group | DuckDB | 261.83 | 2032.9 | 0.00 | 0 | 0/24 |
| large-17-group | grow-seven | 316.35 | 2298.8 | 0.00 | 0 | 0/24 |
| large-17-group | grow-span | 1949.08 | 13826.5 | 0.00 | 0 | 0/24 |
| large-24-exact | v46 | 699.39 | 5269.4 | 0.00 | 0 | 0/24 |
| large-24-exact | DuckDB | 456.78 | 3531.8 | 0.00 | 0 | 0/24 |
| large-24-exact | grow-seven | 652.29 | 4817.3 | 0.00 | 0 | 0/24 |
| large-24-exact | grow-span | 13138.15 | 90698.0 | 0.00 | 0 | 0/24 |
| report-Q14-100 | v46 | 433.88 | 3172.7 | 0.00 | 0 | 2/24 |
| report-Q14-100 | DuckDB | 993.70 | 7652.0 | 17.46 | 0 | 19/24 |
| report-Q14-100 | grow-seven | 437.51 | 3182.0 | 0.00 | 0 | 1/24 |
| report-Q14-100 | grow-span | 450.95 | 3279.8 | 0.00 | 0 | 4/24 |
| report-Q15-100 | v46 | 425.21 | 3112.7 | 0.00 | 0 | 0/24 |
| report-Q15-100 | DuckDB | 623.58 | 4790.3 | 0.00 | 0 | 0/24 |
| report-Q15-100 | grow-seven | 402.05 | 3004.3 | 0.00 | 0 | 0/24 |
| report-Q15-100 | grow-span | 413.85 | 3066.6 | 0.00 | 0 | 0/24 |
| phrases8 | v46 | 30.09 | 171.6 | 0.00 | 0 | 0/24 |
| phrases8 | DuckDB | 40.52 | 267.5 | 0.00 | 0 | 0/24 |
| phrases8 | grow-seven | 32.00 | 174.8 | 0.00 | 0 | 0/24 |
| phrases8 | grow-span | 31.66 | 179.5 | 0.00 | 0 | 0/24 |
| top8 | v46 | 38.54 | 200.1 | 0.00 | 0 | 0/24 |
| top8 | DuckDB | 55.26 | 378.5 | 0.00 | 0 | 0/24 |
| top8 | grow-seven | 35.16 | 188.5 | 0.00 | 0 | 0/24 |
| top8 | grow-span | 38.03 | 195.8 | 0.00 | 0 | 0/24 |
| report-Q14-8 | v46 | 49.04 | 251.4 | 0.00 | 0 | 0/24 |
| report-Q14-8 | DuckDB | 77.55 | 528.5 | 0.00 | 0 | 0/24 |
| report-Q14-8 | grow-seven | 51.78 | 268.9 | 0.00 | 0 | 0/24 |
| report-Q14-8 | grow-span | 48.94 | 258.7 | 0.00 | 0 | 0/24 |
| report-Q15-8 | v46 | 53.78 | 277.3 | 0.00 | 0 | 0/24 |
| report-Q15-8 | DuckDB | 63.85 | 428.8 | 0.00 | 0 | 0/24 |
| report-Q15-8 | grow-seven | 55.34 | 299.5 | 0.00 | 0 | 0/24 |
| report-Q15-8 | grow-span | 52.89 | 292.6 | 0.00 | 0 | 0/24 |
| self-spread-group | v46 | 12.64 | 87.2 | 0.00 | 0 | 0/24 |
| self-spread-group | DuckDB | 19.53 | 119.3 | 0.00 | 0 | 0/24 |
| self-spread-group | grow-seven | 12.26 | 82.9 | 0.00 | 0 | 0/24 |
| self-spread-group | grow-span | 13.07 | 85.7 | 0.00 | 0 | 0/24 |
| self-many-group | v46 | 46.36 | 321.3 | 0.00 | 0 | 0/24 |
| self-many-group | DuckDB | 45.79 | 305.4 | 0.00 | 0 | 0/24 |
| self-many-group | grow-seven | 48.31 | 326.4 | 0.00 | 0 | 0/24 |
| self-many-group | grow-span | 45.88 | 318.2 | 0.00 | 0 | 0/24 |
| self-hot-group | v46 | 13.68 | 95.5 | 0.00 | 0 | 0/24 |
| self-hot-group | DuckDB | 20.12 | 124.8 | 0.00 | 0 | 0/24 |
| self-hot-group | grow-seven | 13.89 | 95.5 | 0.00 | 0 | 0/24 |
| self-hot-group | grow-span | 13.80 | 95.1 | 0.00 | 0 | 0/24 |
| self-many-exact | v46 | 30.94 | 212.5 | 0.00 | 0 | 0/24 |
| self-many-exact | DuckDB | 38.69 | 265.2 | 0.00 | 0 | 0/24 |
| self-many-exact | grow-seven | 30.93 | 211.1 | 0.00 | 0 | 0/24 |
| self-many-exact | grow-span | 32.39 | 222.1 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | v46 | 80.69 | 561.0 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | DuckDB | 47.28 | 312.0 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | grow-seven | 82.42 | 556.5 | 0.00 | 0 | 0/24 |
| many-dense-SNAPPY-group | grow-span | 78.62 | 537.7 | 0.00 | 0 | 0/24 |
| exact-Title-8 | v46 | 127.13 | 799.5 | 0.00 | 0 | 0/24 |
| exact-Title-8 | DuckDB | 175.25 | 1183.3 | 0.00 | 0 | 0/24 |
| exact-Title-8 | grow-seven | 135.84 | 819.1 | 0.00 | 0 | 0/24 |
| exact-Title-8 | grow-span | 144.20 | 878.0 | 0.00 | 0 | 0/24 |
| exact-URL-8 | v46 | 120.86 | 763.1 | 0.00 | 0 | 0/24 |
| exact-URL-8 | DuckDB | 177.39 | 1215.6 | 0.00 | 0 | 0/24 |
| exact-URL-8 | grow-seven | 139.21 | 799.8 | 0.00 | 0 | 0/24 |
| exact-URL-8 | grow-span | 136.30 | 827.1 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | v46 | 115.17 | 676.3 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | DuckDB | 156.59 | 1092.6 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | grow-seven | 130.13 | 766.2 | 0.00 | 0 | 0/24 |
| exact-Referer-8 | grow-span | 127.15 | 759.4 | 0.00 | 0 | 0/24 |
| short-be7-group | v46 | 3.16 | 16.5 | 0.00 | 0 | 0/24 |
| short-be7-group | DuckDB | 4.60 | 17.7 | 0.00 | 0 | 0/24 |
| short-be7-group | grow-seven | 3.14 | 16.5 | 0.00 | 0 | 0/24 |
| short-be7-group | grow-span | 2.96 | 15.7 | 0.00 | 0 | 0/24 |
| short-collisions-exact | v46 | 3.54 | 17.0 | 0.00 | 0 | 0/24 |
| short-collisions-exact | DuckDB | 3.55 | 12.1 | 0.00 | 0 | 0/24 |
| short-collisions-exact | grow-seven | 3.59 | 16.9 | 0.00 | 0 | 0/24 |
| short-collisions-exact | grow-span | 3.64 | 16.8 | 0.00 | 0 | 0/24 |
| large-1-exact | v46 | 14.41 | 90.2 | 0.00 | 0 | 0/24 |
| large-1-exact | DuckDB | 11.92 | 64.5 | 0.00 | 0 | 0/24 |
| large-1-exact | grow-seven | 14.61 | 90.6 | 0.00 | 0 | 0/24 |
| large-1-exact | grow-span | 15.06 | 90.5 | 0.00 | 0 | 0/24 |
| large-2-exact | v46 | 28.70 | 176.9 | 0.00 | 0 | 0/24 |
| large-2-exact | DuckDB | 22.47 | 141.1 | 0.00 | 0 | 0/24 |
| large-2-exact | grow-seven | 26.61 | 170.7 | 0.00 | 0 | 0/24 |
| large-2-exact | grow-span | 27.02 | 177.3 | 0.00 | 0 | 0/24 |
| large-4-exact | v46 | 55.96 | 354.8 | 0.00 | 0 | 0/24 |
| large-4-exact | DuckDB | 41.81 | 293.1 | 0.00 | 0 | 0/24 |
| large-4-exact | grow-seven | 66.09 | 433.4 | 0.00 | 0 | 0/24 |
| large-4-exact | grow-span | 73.11 | 459.9 | 0.00 | 0 | 0/24 |
| large-12-exact | v46 | 235.16 | 1692.7 | 0.00 | 0 | 0/24 |
| large-12-exact | DuckDB | 132.49 | 993.2 | 0.00 | 0 | 0/24 |
| large-12-exact | grow-seven | 193.57 | 1389.7 | 0.00 | 0 | 0/24 |
| large-12-exact | grow-span | 644.24 | 4608.2 | 0.00 | 0 | 0/24 |
| short-be3-group | v46 | 3.42 | 17.9 | 0.00 | 0 | 0/24 |
| short-be3-group | DuckDB | 4.90 | 19.4 | 0.00 | 0 | 0/24 |
| short-be3-group | grow-seven | 3.13 | 16.5 | 0.00 | 0 | 0/24 |
| short-be3-group | grow-span | 3.30 | 17.2 | 0.00 | 0 | 0/24 |
| mix-high | v46 | 16.41 | 99.6 | 0.00 | 0 | 0/24 |
| mix-high | DuckDB | 11.72 | 66.6 | 0.00 | 0 | 0/24 |
| mix-high | grow-seven | 16.16 | 95.0 | 0.00 | 0 | 0/24 |
| mix-high | grow-span | 16.53 | 99.7 | 0.00 | 0 | 0/24 |
| mix-long | v46 | 17.59 | 106.4 | 0.00 | 0 | 0/24 |
| mix-long | DuckDB | 16.82 | 99.8 | 0.00 | 0 | 0/24 |
| mix-long | grow-seven | 16.48 | 95.6 | 0.00 | 0 | 0/24 |
| mix-long | grow-span | 17.05 | 99.9 | 0.00 | 0 | 0/24 |
| composite-wide | v46 | 25.93 | 155.0 | 0.00 | 0 | 0/24 |
| composite-wide | DuckDB | 17.97 | 115.0 | 0.00 | 0 | 0/24 |
| composite-wide | grow-seven | 25.57 | 149.7 | 0.00 | 0 | 0/24 |
| composite-wide | grow-span | 26.02 | 153.8 | 0.00 | 0 | 0/24 |

[seven47-a](seven47-a-stats.csv) · [seven47-b](seven47-b-stats.csv)
