### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 54.72 | 220.3 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-scout | 26.49 | 117.1 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-ahead | 26.86 | 123.4 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-late | 25.77 | 116.5 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-eight | 25.68 | 116.1 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | DuckDB | 36.91 | 156.6 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-scout | 13.81 | 60.3 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-ahead | 13.26 | 58.5 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-late | 13.52 | 61.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-eight | 14.06 | 60.3 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | DuckDB | 375.72 | 2898.1 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-scout | 233.52 | 1633.7 | 0.00 | 0 | 1/5 |
| Q6 distinct phrases | tag-ahead | 235.11 | 1706.7 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-late | 235.96 | 1690.2 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-eight | 257.04 | 1884.1 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | DuckDB | 429.88 | 3313.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-scout | 263.10 | 1907.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-ahead | 244.55 | 1809.6 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-late | 238.01 | 1730.6 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-eight | 240.61 | 1755.5 | 0.00 | 0 | 0/5 |
| composite-wide | DuckDB | 17.35 | 111.0 | 0.00 | 0 | 0/5 |
| composite-wide | tag-scout | 24.65 | 145.4 | 0.00 | 0 | 0/5 |
| composite-wide | tag-ahead | 24.73 | 148.8 | 0.00 | 0 | 0/5 |
| composite-wide | tag-late | 24.14 | 143.6 | 0.00 | 0 | 0/5 |
| composite-wide | tag-eight | 24.93 | 150.5 | 0.00 | 0 | 0/5 |
| mix-long | DuckDB | 16.38 | 93.0 | 0.00 | 0 | 0/5 |
| mix-long | tag-scout | 15.46 | 91.2 | 0.00 | 0 | 0/5 |
| mix-long | tag-ahead | 15.74 | 92.5 | 0.00 | 0 | 0/5 |
| mix-long | tag-late | 15.47 | 90.7 | 0.00 | 0 | 0/5 |
| mix-long | tag-eight | 15.77 | 92.7 | 0.00 | 0 | 0/5 |
| mix-high | DuckDB | 10.56 | 61.6 | 0.00 | 0 | 0/5 |
| mix-high | tag-scout | 16.09 | 96.3 | 0.00 | 0 | 0/5 |
| mix-high | tag-ahead | 18.64 | 108.2 | 0.00 | 0 | 0/5 |
| mix-high | tag-late | 15.21 | 89.1 | 0.00 | 0 | 0/5 |
| mix-high | tag-eight | 15.76 | 92.1 | 0.00 | 0 | 0/5 |
| short-be3-group | DuckDB | 4.54 | 18.0 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-scout | 3.09 | 15.8 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-ahead | 3.15 | 16.4 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-late | 2.90 | 15.6 | 0.00 | 0 | 0/5 |
| short-be3-group | tag-eight | 3.00 | 16.1 | 0.00 | 0 | 0/5 |
| short-collisions-exact | DuckDB | 3.15 | 11.4 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-scout | 2.85 | 17.0 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-ahead | 2.50 | 15.4 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-late | 2.71 | 16.5 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-eight | 2.53 | 15.5 | 0.00 | 0 | 0/5 |
| short-be7-group | DuckDB | 3.87 | 15.3 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-scout | 2.55 | 15.1 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-ahead | 2.52 | 14.8 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-late | 2.48 | 14.9 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-eight | 2.49 | 14.8 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | DuckDB | 141.79 | 1019.7 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-scout | 107.51 | 641.4 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-ahead | 106.86 | 645.1 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-late | 116.48 | 643.9 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-eight | 115.06 | 681.9 | 0.00 | 0 | 0/5 |
| exact-URL-8 | DuckDB | 160.93 | 1076.7 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-scout | 110.28 | 715.7 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-ahead | 135.30 | 918.1 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-late | 126.88 | 754.9 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-eight | 105.68 | 659.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | DuckDB | 184.47 | 1214.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-scout | 113.77 | 702.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-ahead | 127.43 | 795.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-late | 119.56 | 725.8 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-eight | 138.41 | 901.7 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | DuckDB | 51.84 | 352.1 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-scout | 93.45 | 649.5 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-ahead | 87.56 | 622.9 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-late | 82.56 | 580.2 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-eight | 75.66 | 546.1 | 0.00 | 0 | 0/5 |
| self-many-exact | DuckDB | 40.79 | 282.9 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-scout | 39.35 | 282.6 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-ahead | 29.06 | 200.3 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-late | 41.34 | 288.4 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-eight | 45.74 | 310.3 | 0.00 | 0 | 0/5 |
| self-hot-group | DuckDB | 18.91 | 121.0 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-scout | 13.85 | 97.5 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-ahead | 13.45 | 95.4 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-late | 13.08 | 91.4 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-eight | 13.11 | 92.0 | 0.00 | 0 | 0/5 |
| self-many-group | DuckDB | 42.61 | 297.3 | 0.00 | 0 | 0/5 |
| self-many-group | tag-scout | 44.92 | 315.7 | 0.00 | 0 | 0/5 |
| self-many-group | tag-ahead | 43.43 | 304.1 | 0.00 | 0 | 0/5 |
| self-many-group | tag-late | 46.94 | 323.9 | 0.00 | 0 | 0/5 |
| self-many-group | tag-eight | 43.95 | 314.9 | 0.00 | 0 | 0/5 |
| self-spread-group | DuckDB | 19.30 | 121.1 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-scout | 13.88 | 97.6 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-ahead | 12.73 | 88.2 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-late | 12.45 | 84.1 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-eight | 13.15 | 88.4 | 0.00 | 0 | 0/5 |
| report-Q15-8 | DuckDB | 57.78 | 386.8 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-scout | 53.84 | 271.6 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-ahead | 52.84 | 268.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-late | 50.42 | 262.7 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-eight | 51.38 | 262.4 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 102.34 | 712.5 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-scout | 47.25 | 242.9 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-ahead | 47.21 | 240.9 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-late | 47.98 | 259.1 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-eight | 48.26 | 245.2 | 0.00 | 0 | 0/5 |
| top8 | DuckDB | 40.39 | 253.2 | 0.00 | 0 | 0/5 |
| top8 | tag-scout | 31.90 | 157.7 | 0.00 | 0 | 0/5 |
| top8 | tag-ahead | 32.19 | 166.0 | 0.00 | 0 | 0/5 |
| top8 | tag-late | 32.29 | 164.1 | 0.00 | 0 | 0/5 |
| top8 | tag-eight | 31.90 | 160.0 | 0.00 | 0 | 0/5 |
| phrases8 | DuckDB | 37.73 | 240.7 | 0.00 | 0 | 0/5 |
| phrases8 | tag-scout | 28.70 | 151.5 | 0.00 | 0 | 0/5 |
| phrases8 | tag-ahead | 28.14 | 149.0 | 0.00 | 0 | 0/5 |
| phrases8 | tag-late | 28.65 | 149.7 | 0.00 | 0 | 0/5 |
| phrases8 | tag-eight | 28.64 | 148.5 | 0.00 | 0 | 0/5 |
| report-Q15-100 | DuckDB | 579.48 | 4470.4 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-scout | 430.61 | 3179.2 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-ahead | 463.72 | 3475.9 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-late | 434.99 | 3237.0 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-eight | 406.64 | 3033.1 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 1100.22 | 8550.6 | 0.67 | 0 | 3/5 |
| report-Q14-100 | tag-scout | 449.68 | 3319.5 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-ahead | 406.14 | 2933.7 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-late | 426.24 | 3131.5 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-eight | 413.06 | 3048.6 | 0.00 | 0 | 0/5 |
| large-24-exact | DuckDB | 302.09 | 2315.3 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-scout | 781.25 | 5952.6 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-ahead | 766.85 | 5730.8 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-late | 851.95 | 6484.5 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-eight | 790.46 | 5939.3 | 0.00 | 0 | 0/5 |
| large-17-group | DuckDB | 234.15 | 1777.7 | 0.00 | 0 | 0/5 |
| large-17-group | tag-scout | 433.73 | 3195.5 | 0.00 | 0 | 0/5 |
| large-17-group | tag-ahead | 464.06 | 3394.4 | 0.00 | 0 | 0/5 |
| large-17-group | tag-late | 444.17 | 3284.4 | 0.00 | 0 | 0/5 |
| large-17-group | tag-eight | 448.30 | 3110.1 | 0.00 | 0 | 0/5 |
| large-8-exact | DuckDB | 77.46 | 569.6 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-scout | 135.83 | 906.2 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-ahead | 127.89 | 881.4 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-late | 121.94 | 833.6 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-eight | 130.39 | 887.5 | 0.00 | 0 | 0/5 |

[ahead47-b](ahead47-b-stats.csv)
