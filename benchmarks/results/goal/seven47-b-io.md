### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | v46 | 26.31 | 117.7 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | DuckDB | 55.47 | 228.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-span | 25.73 | 119.1 | 0.00 | 0 | 0/12 |
| Q37 URL ranking | grow-seven | 26.93 | 119.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | v46 | 13.76 | 60.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | DuckDB | 36.59 | 148.9 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-span | 13.09 | 59.5 | 0.00 | 0 | 0/12 |
| Q38 Title ranking | grow-seven | 15.53 | 70.8 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | v46 | 251.70 | 1818.1 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | DuckDB | 450.58 | 3458.2 | 0.00 | 0 | 0/12 |
| Q6 distinct phrases | grow-span | 245.13 | 1801.2 | 0.00 | 0 | 1/12 |
| Q6 distinct phrases | grow-seven | 245.44 | 1815.7 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | v46 | 265.23 | 1912.7 | 0.00 | 0 | 3/12 |
| Q13 phrase ranking | DuckDB | 583.41 | 4523.6 | 0.00 | 0 | 0/12 |
| Q13 phrase ranking | grow-span | 297.84 | 2171.1 | 0.00 | 0.5 | 6/12 |
| Q13 phrase ranking | grow-seven | 258.95 | 1876.0 | 0.00 | 0 | 2/12 |
| composite-wide | v46 | 25.06 | 146.3 | 0.00 | 0 | 0/12 |
| composite-wide | DuckDB | 17.06 | 109.3 | 0.00 | 0 | 0/12 |
| composite-wide | grow-span | 24.92 | 143.8 | 0.00 | 0 | 0/12 |
| composite-wide | grow-seven | 25.23 | 145.2 | 0.00 | 0 | 0/12 |
| mix-long | v46 | 16.21 | 94.8 | 0.00 | 0 | 0/12 |
| mix-long | DuckDB | 15.04 | 90.4 | 0.00 | 0 | 0/12 |
| mix-long | grow-span | 15.74 | 91.5 | 0.00 | 0 | 0/12 |
| mix-long | grow-seven | 16.24 | 94.6 | 0.00 | 0 | 0/12 |
| mix-high | v46 | 17.41 | 107.8 | 0.00 | 0 | 0/12 |
| mix-high | DuckDB | 12.32 | 71.4 | 0.00 | 0 | 0/12 |
| mix-high | grow-span | 16.15 | 98.2 | 0.00 | 0 | 0/12 |
| mix-high | grow-seven | 18.72 | 114.3 | 0.00 | 0 | 0/12 |
| short-be3-group | v46 | 2.96 | 17.0 | 0.00 | 0 | 0/12 |
| short-be3-group | DuckDB | 4.46 | 18.3 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-span | 2.93 | 16.7 | 0.00 | 0 | 0/12 |
| short-be3-group | grow-seven | 2.93 | 16.3 | 0.00 | 0 | 0/12 |
| large-12-exact | v46 | 252.30 | 1772.0 | 0.00 | 0 | 0/12 |
| large-12-exact | DuckDB | 133.98 | 998.6 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-span | 637.34 | 4711.3 | 0.00 | 0 | 0/12 |
| large-12-exact | grow-seven | 193.16 | 1376.0 | 0.00 | 0 | 0/12 |
| large-4-exact | v46 | 51.94 | 341.8 | 0.00 | 0 | 0/12 |
| large-4-exact | DuckDB | 41.08 | 290.3 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-span | 72.94 | 459.9 | 0.00 | 0 | 0/12 |
| large-4-exact | grow-seven | 65.89 | 428.8 | 0.00 | 0 | 0/12 |
| large-2-exact | v46 | 28.12 | 176.4 | 0.00 | 0 | 0/12 |
| large-2-exact | DuckDB | 21.73 | 138.6 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-span | 27.61 | 177.3 | 0.00 | 0 | 0/12 |
| large-2-exact | grow-seven | 26.71 | 170.2 | 0.00 | 0 | 0/12 |
| large-1-exact | v46 | 14.10 | 90.3 | 0.00 | 0 | 0/12 |
| large-1-exact | DuckDB | 11.98 | 63.3 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-span | 14.79 | 90.5 | 0.00 | 0 | 0/12 |
| large-1-exact | grow-seven | 14.12 | 90.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | v46 | 3.47 | 16.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | DuckDB | 3.50 | 11.5 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-span | 3.54 | 16.6 | 0.00 | 0 | 0/12 |
| short-collisions-exact | grow-seven | 3.56 | 16.9 | 0.00 | 0 | 0/12 |
| short-be7-group | v46 | 3.68 | 18.6 | 0.00 | 0 | 0/12 |
| short-be7-group | DuckDB | 5.23 | 20.1 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-span | 3.38 | 16.4 | 0.00 | 0 | 0/12 |
| short-be7-group | grow-seven | 3.52 | 19.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | v46 | 112.79 | 670.7 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | DuckDB | 154.65 | 1069.1 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-span | 122.09 | 743.0 | 0.00 | 0 | 0/12 |
| exact-Referer-8 | grow-seven | 122.87 | 731.1 | 0.00 | 0 | 0/12 |
| exact-URL-8 | v46 | 136.83 | 824.7 | 0.00 | 0 | 0/12 |
| exact-URL-8 | DuckDB | 201.28 | 1388.9 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-span | 135.73 | 793.2 | 0.00 | 0 | 0/12 |
| exact-URL-8 | grow-seven | 138.47 | 816.1 | 0.00 | 0 | 0/12 |
| exact-Title-8 | v46 | 123.72 | 783.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | DuckDB | 170.83 | 1166.3 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-span | 142.28 | 860.0 | 0.00 | 0 | 0/12 |
| exact-Title-8 | grow-seven | 133.32 | 809.2 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | v46 | 73.07 | 522.1 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | DuckDB | 46.44 | 308.7 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-span | 74.91 | 529.1 | 0.00 | 0 | 0/12 |
| many-dense-SNAPPY-group | grow-seven | 80.73 | 550.1 | 0.00 | 0 | 0/12 |
| self-many-exact | v46 | 29.82 | 193.8 | 0.00 | 0 | 0/12 |
| self-many-exact | DuckDB | 36.13 | 249.7 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-span | 30.90 | 211.2 | 0.00 | 0 | 0/12 |
| self-many-exact | grow-seven | 29.91 | 203.2 | 0.00 | 0 | 0/12 |
| self-hot-group | v46 | 13.38 | 92.3 | 0.00 | 0 | 0/12 |
| self-hot-group | DuckDB | 19.40 | 121.1 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-span | 13.38 | 93.3 | 0.00 | 0 | 0/12 |
| self-hot-group | grow-seven | 13.21 | 92.4 | 0.00 | 0 | 0/12 |
| self-many-group | v46 | 44.98 | 316.2 | 0.00 | 0 | 0/12 |
| self-many-group | DuckDB | 43.33 | 295.5 | 0.00 | 0 | 0/12 |
| self-many-group | grow-span | 45.59 | 317.1 | 0.00 | 0 | 0/12 |
| self-many-group | grow-seven | 46.65 | 323.2 | 0.00 | 0 | 0/12 |
| self-spread-group | v46 | 13.10 | 88.2 | 0.00 | 0 | 0/12 |
| self-spread-group | DuckDB | 18.97 | 119.5 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-span | 13.04 | 87.8 | 0.00 | 0 | 0/12 |
| self-spread-group | grow-seven | 12.32 | 84.2 | 0.00 | 0 | 0/12 |
| report-Q15-8 | v46 | 52.61 | 270.1 | 0.00 | 0 | 0/12 |
| report-Q15-8 | DuckDB | 61.47 | 417.5 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-span | 52.68 | 278.0 | 0.00 | 0 | 0/12 |
| report-Q15-8 | grow-seven | 51.40 | 265.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | v46 | 47.34 | 249.2 | 0.00 | 0 | 0/12 |
| report-Q14-8 | DuckDB | 75.44 | 503.5 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-span | 47.23 | 243.8 | 0.00 | 0 | 0/12 |
| report-Q14-8 | grow-seven | 47.78 | 249.0 | 0.00 | 0 | 0/12 |
| top8 | v46 | 34.48 | 178.5 | 0.00 | 0 | 0/12 |
| top8 | DuckDB | 44.57 | 286.0 | 0.00 | 0 | 0/12 |
| top8 | grow-span | 33.81 | 173.2 | 0.00 | 0 | 0/12 |
| top8 | grow-seven | 32.11 | 157.2 | 0.00 | 0 | 0/12 |
| phrases8 | v46 | 28.84 | 160.9 | 0.00 | 0 | 0/12 |
| phrases8 | DuckDB | 38.54 | 247.5 | 0.00 | 0 | 0/12 |
| phrases8 | grow-span | 29.61 | 166.1 | 0.00 | 0 | 0/12 |
| phrases8 | grow-seven | 29.83 | 161.8 | 0.00 | 0 | 0/12 |
| report-Q15-100 | v46 | 435.08 | 3239.6 | 0.00 | 0 | 0/12 |
| report-Q15-100 | DuckDB | 651.80 | 4957.2 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-span | 431.61 | 3218.9 | 0.00 | 0 | 0/12 |
| report-Q15-100 | grow-seven | 410.01 | 3043.0 | 0.00 | 0 | 0/12 |
| report-Q14-100 | v46 | 418.45 | 3048.1 | 0.00 | 0 | 0/12 |
| report-Q14-100 | DuckDB | 968.65 | 7401.9 | 16.55 | 0 | 9/12 |
| report-Q14-100 | grow-span | 420.29 | 3066.7 | 0.00 | 0 | 1/12 |
| report-Q14-100 | grow-seven | 425.05 | 3085.1 | 0.00 | 0 | 0/12 |
| large-24-exact | v46 | 742.61 | 5601.3 | 0.00 | 0 | 0/12 |
| large-24-exact | DuckDB | 492.83 | 3808.2 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-span | 13281.81 | 91575.3 | 0.00 | 0 | 0/12 |
| large-24-exact | grow-seven | 692.61 | 5144.8 | 0.00 | 0 | 0/12 |
| large-17-group | v46 | 394.62 | 2880.5 | 0.00 | 0 | 0/12 |
| large-17-group | DuckDB | 257.30 | 1992.1 | 0.00 | 0 | 0/12 |
| large-17-group | grow-span | 1930.17 | 13873.3 | 0.00 | 0 | 0/12 |
| large-17-group | grow-seven | 355.06 | 2561.5 | 0.00 | 0 | 0/12 |
| large-8-exact | v46 | 136.89 | 905.0 | 0.00 | 0 | 0/12 |
| large-8-exact | DuckDB | 78.39 | 586.6 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-span | 231.85 | 1595.4 | 0.00 | 0 | 0/12 |
| large-8-exact | grow-seven | 124.43 | 859.8 | 0.00 | 0 | 0/12 |

[seven47-b](seven47-b-stats.csv)
