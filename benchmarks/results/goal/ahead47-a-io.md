### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.31 | 232.3 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-late | 27.14 | 122.5 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-ahead | 26.18 | 121.3 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-scout | 26.53 | 119.5 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-eight | 28.96 | 131.3 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | DuckDB | 33.16 | 141.8 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-late | 13.13 | 57.5 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-ahead | 13.28 | 57.6 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-scout | 12.66 | 57.8 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-eight | 12.21 | 55.4 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | DuckDB | 388.61 | 2923.1 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-late | 240.77 | 1759.0 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-ahead | 234.45 | 1728.3 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-scout | 243.79 | 1811.8 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-eight | 240.75 | 1754.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | DuckDB | 426.60 | 3245.6 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-late | 248.88 | 1856.7 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-ahead | 242.85 | 1759.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-scout | 232.50 | 1717.2 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-eight | 237.40 | 1754.9 | 0.00 | 0 | 0/5 |
| large-8-exact | DuckDB | 74.14 | 547.2 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-late | 123.00 | 817.4 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-ahead | 128.63 | 894.0 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-scout | 123.78 | 871.3 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-eight | 124.49 | 841.5 | 0.00 | 0 | 0/5 |
| large-17-group | DuckDB | 220.01 | 1692.4 | 0.00 | 0 | 0/5 |
| large-17-group | tag-late | 419.82 | 3077.8 | 0.00 | 0 | 0/5 |
| large-17-group | tag-ahead | 472.10 | 3499.8 | 0.00 | 0 | 0/5 |
| large-17-group | tag-scout | 522.39 | 3966.3 | 0.00 | 0 | 0/5 |
| large-17-group | tag-eight | 430.27 | 3148.7 | 0.00 | 0 | 0/5 |
| large-24-exact | DuckDB | 280.90 | 2148.8 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-late | 708.92 | 5194.1 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-ahead | 762.53 | 5727.9 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-scout | 1008.50 | 7619.9 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-eight | 811.90 | 6064.5 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 923.23 | 7082.4 | 7.04 | 0 | 4/5 |
| report-Q14-100 | tag-late | 380.61 | 2820.2 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-ahead | 384.28 | 2838.0 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-scout | 397.14 | 2906.1 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-eight | 379.92 | 2754.2 | 0.00 | 0 | 0/5 |
| report-Q15-100 | DuckDB | 616.14 | 4676.7 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-late | 391.52 | 2858.8 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-ahead | 384.86 | 2855.5 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-scout | 405.27 | 2983.2 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-eight | 414.80 | 3049.1 | 0.00 | 0 | 0/5 |
| phrases8 | DuckDB | 51.97 | 319.4 | 0.00 | 0 | 0/5 |
| phrases8 | tag-late | 37.86 | 221.8 | 0.00 | 0 | 0/5 |
| phrases8 | tag-ahead | 32.44 | 178.7 | 0.00 | 0 | 0/5 |
| phrases8 | tag-scout | 33.10 | 184.0 | 0.00 | 0 | 0/5 |
| phrases8 | tag-eight | 32.12 | 180.9 | 0.00 | 0 | 0/5 |
| top8 | DuckDB | 39.11 | 257.9 | 0.00 | 0 | 0/5 |
| top8 | tag-late | 33.13 | 160.7 | 0.00 | 0 | 0/5 |
| top8 | tag-ahead | 32.67 | 156.3 | 0.00 | 0 | 0/5 |
| top8 | tag-scout | 32.20 | 159.0 | 0.00 | 0 | 0/5 |
| top8 | tag-eight | 32.42 | 154.9 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 73.12 | 499.7 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-late | 48.44 | 248.6 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-ahead | 46.84 | 239.0 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-scout | 48.30 | 240.9 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-eight | 48.95 | 248.6 | 0.00 | 0 | 0/5 |
| report-Q15-8 | DuckDB | 62.02 | 392.9 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-late | 56.77 | 328.5 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-ahead | 53.11 | 298.3 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-scout | 52.87 | 286.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-eight | 55.62 | 260.4 | 0.00 | 0 | 0/5 |
| self-spread-group | DuckDB | 17.54 | 117.6 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-late | 12.19 | 82.0 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-ahead | 12.60 | 86.0 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-scout | 12.70 | 87.0 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-eight | 11.89 | 80.1 | 0.00 | 0 | 0/5 |
| self-many-group | DuckDB | 46.13 | 329.3 | 0.00 | 0 | 0/5 |
| self-many-group | tag-late | 53.18 | 371.0 | 0.00 | 0 | 0/5 |
| self-many-group | tag-ahead | 51.45 | 349.9 | 0.00 | 0 | 0/5 |
| self-many-group | tag-scout | 46.97 | 319.4 | 0.00 | 0 | 0/5 |
| self-many-group | tag-eight | 45.47 | 316.0 | 0.00 | 0 | 0/5 |
| self-hot-group | DuckDB | 18.73 | 124.3 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-late | 13.19 | 92.3 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-ahead | 13.36 | 95.4 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-scout | 13.73 | 97.3 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-eight | 13.53 | 94.0 | 0.00 | 0 | 0/5 |
| self-many-exact | DuckDB | 42.93 | 298.0 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-late | 28.50 | 205.0 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-ahead | 27.44 | 193.5 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-scout | 32.79 | 224.7 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-eight | 31.41 | 216.7 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | DuckDB | 47.38 | 337.7 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-late | 79.36 | 554.6 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-ahead | 72.45 | 532.8 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-scout | 81.31 | 559.3 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-eight | 72.30 | 518.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | DuckDB | 170.43 | 1186.9 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-late | 116.14 | 705.3 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-ahead | 118.79 | 754.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-scout | 128.49 | 779.3 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-eight | 114.23 | 732.1 | 0.00 | 0 | 0/5 |
| exact-URL-8 | DuckDB | 138.10 | 949.0 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-late | 109.89 | 647.3 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-ahead | 107.62 | 668.8 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-scout | 112.69 | 668.3 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-eight | 105.08 | 646.4 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | DuckDB | 154.10 | 1051.2 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-late | 111.35 | 644.8 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-ahead | 111.26 | 652.9 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-scout | 108.57 | 646.1 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-eight | 105.06 | 629.3 | 0.00 | 0 | 0/5 |
| short-be7-group | DuckDB | 4.26 | 17.8 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-late | 2.87 | 15.2 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-ahead | 3.30 | 16.2 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-scout | 3.19 | 16.3 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-eight | 2.96 | 15.5 | 0.00 | 0 | 0/5 |
| short-collisions-exact | DuckDB | 3.11 | 10.9 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-late | 2.81 | 16.7 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-ahead | 2.49 | 15.6 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-scout | 2.71 | 17.0 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-eight | 2.66 | 15.7 | 0.00 | 0 | 0/5 |
| short-be3-group | DuckDB | 4.72 | 19.0 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-late | 3.14 | 17.0 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-ahead | 2.98 | 16.7 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-scout | 3.03 | 15.7 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-eight | 3.16 | 16.7 | 0.00 | 0 | 0/5 |
| mix-high | DuckDB | 12.26 | 67.8 | 0.00 | 0 | 0/5 |
| mix-high | tag-late | 20.75 | 124.4 | 0.00 | 0 | 0/5 |
| mix-high | tag-ahead | 21.78 | 134.4 | 0.00 | 0 | 0/5 |
| mix-high | tag-scout | 21.52 | 135.9 | 0.00 | 0 | 0/5 |
| mix-high | tag-eight | 22.69 | 145.3 | 0.00 | 0 | 0/5 |
| mix-long | DuckDB | 17.21 | 105.8 | 0.00 | 0 | 0/5 |
| mix-long | tag-late | 16.79 | 103.4 | 0.00 | 0 | 0/5 |
| mix-long | tag-ahead | 18.18 | 105.8 | 0.00 | 0 | 0/5 |
| mix-long | tag-scout | 16.72 | 104.8 | 0.00 | 0 | 0/5 |
| mix-long | tag-eight | 16.01 | 98.0 | 0.00 | 0 | 0/5 |
| composite-wide | DuckDB | 18.13 | 110.6 | 0.00 | 0 | 0/5 |
| composite-wide | tag-late | 24.29 | 142.8 | 0.00 | 0 | 0/5 |
| composite-wide | tag-ahead | 24.95 | 150.9 | 0.00 | 0 | 0/5 |
| composite-wide | tag-scout | 25.43 | 143.2 | 0.00 | 0 | 0/5 |
| composite-wide | tag-eight | 24.13 | 142.0 | 0.00 | 0 | 0/5 |

[ahead47-a](ahead47-a-stats.csv)
