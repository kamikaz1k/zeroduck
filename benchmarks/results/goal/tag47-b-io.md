### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.81 | 220.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-eight | 27.01 | 124.3 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-sixteen | 26.36 | 119.9 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-four | 27.42 | 124.4 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-wide | 26.41 | 120.2 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | span-int | 26.74 | 120.2 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 36.22 | 142.6 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-eight | 13.88 | 60.7 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-sixteen | 12.85 | 58.3 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-four | 13.81 | 62.8 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-wide | 13.07 | 60.0 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | span-int | 13.39 | 59.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 404.76 | 3107.1 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-eight | 252.35 | 1829.9 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-sixteen | 269.28 | 1944.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-four | 265.12 | 1940.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-wide | 249.38 | 1808.1 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | span-int | 249.14 | 1796.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 468.28 | 3599.4 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-eight | 250.10 | 1800.5 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-sixteen | 261.70 | 1924.7 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-four | 255.39 | 1843.9 | 0.00 | 0 | 1/6 |
| Q13 phrase ranking | tag-wide | 313.18 | 2285.1 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | span-int | 307.19 | 2228.4 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.66 | 13.0 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-eight | 3.84 | 17.0 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-sixteen | 3.85 | 17.1 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-four | 3.81 | 16.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-wide | 3.53 | 16.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | span-int | 3.74 | 16.8 | 0.00 | 0 | 0/6 |
| short-be7-group | DuckDB | 4.29 | 16.6 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-eight | 2.73 | 15.6 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-sixteen | 2.58 | 15.2 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-four | 2.58 | 15.2 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-wide | 2.69 | 15.6 | 0.00 | 0 | 0/6 |
| short-be7-group | span-int | 2.70 | 15.2 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 175.44 | 1239.7 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-eight | 113.84 | 673.4 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-sixteen | 111.22 | 687.9 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-four | 109.70 | 655.0 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-wide | 127.02 | 702.2 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | span-int | 129.41 | 735.5 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 159.44 | 1078.7 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-eight | 113.29 | 690.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-sixteen | 107.69 | 631.1 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-four | 123.88 | 780.5 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-wide | 141.70 | 887.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | span-int | 128.87 | 732.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 190.96 | 1288.3 | 0.00 | 0 | 0/6 |
| exact-Title-8 | tag-eight | 127.18 | 750.5 | 0.00 | 0 | 0/6 |
| exact-Title-8 | tag-sixteen | 151.22 | 953.2 | 0.00 | 0 | 0/6 |
| exact-Title-8 | tag-four | 140.93 | 869.6 | 0.00 | 0 | 0/6 |
| exact-Title-8 | tag-wide | 130.19 | 780.3 | 0.00 | 0 | 0/6 |
| exact-Title-8 | span-int | 139.27 | 866.1 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | DuckDB | 50.40 | 358.0 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-eight | 78.48 | 538.9 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-sixteen | 76.19 | 532.8 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-four | 90.68 | 635.4 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-wide | 84.85 | 580.3 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | span-int | 92.69 | 650.1 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 47.07 | 324.2 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-eight | 38.40 | 274.5 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-sixteen | 32.58 | 227.0 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-four | 35.53 | 228.8 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-wide | 36.46 | 254.0 | 0.00 | 0 | 0/6 |
| self-many-exact | span-int | 37.99 | 257.1 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 27.02 | 179.7 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-eight | 17.18 | 123.1 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-sixteen | 15.29 | 103.3 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-four | 14.38 | 99.2 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-wide | 14.12 | 97.5 | 0.00 | 0 | 0/6 |
| self-hot-group | span-int | 14.85 | 103.6 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 43.99 | 303.0 | 0.00 | 0 | 0/6 |
| self-many-group | tag-eight | 49.98 | 338.7 | 0.00 | 0 | 0/6 |
| self-many-group | tag-sixteen | 48.30 | 323.5 | 0.00 | 0 | 0/6 |
| self-many-group | tag-four | 45.13 | 314.8 | 0.00 | 0 | 0/6 |
| self-many-group | tag-wide | 47.57 | 329.9 | 0.00 | 0 | 0/6 |
| self-many-group | span-int | 52.73 | 353.4 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 20.69 | 130.7 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-eight | 14.43 | 100.7 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-sixteen | 13.89 | 95.6 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-four | 14.23 | 95.3 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-wide | 13.92 | 98.3 | 0.00 | 0 | 0/6 |
| self-spread-group | span-int | 13.82 | 91.4 | 0.00 | 0 | 0/6 |
| report-Q15-8 | DuckDB | 63.39 | 425.3 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-eight | 52.51 | 267.2 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-sixteen | 53.10 | 271.3 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-four | 53.11 | 277.8 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-wide | 52.79 | 264.6 | 0.00 | 0 | 0/6 |
| report-Q15-8 | span-int | 53.50 | 267.6 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 77.34 | 536.8 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-eight | 50.51 | 260.6 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-sixteen | 50.49 | 255.8 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-four | 48.45 | 247.0 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-wide | 49.26 | 246.1 | 0.00 | 0 | 0/6 |
| report-Q14-8 | span-int | 49.90 | 258.2 | 0.00 | 0 | 0/6 |
| top8 | DuckDB | 42.96 | 270.4 | 0.00 | 0 | 0/6 |
| top8 | tag-eight | 32.76 | 157.4 | 0.00 | 0 | 0/6 |
| top8 | tag-sixteen | 33.52 | 167.1 | 0.00 | 0 | 0/6 |
| top8 | tag-four | 34.93 | 165.6 | 0.00 | 0 | 0/6 |
| top8 | tag-wide | 32.75 | 174.8 | 0.00 | 0 | 0/6 |
| top8 | span-int | 32.55 | 165.3 | 0.00 | 0 | 0/6 |
| phrases8 | DuckDB | 35.84 | 222.7 | 0.00 | 0 | 0/6 |
| phrases8 | tag-eight | 28.34 | 148.3 | 0.00 | 0 | 0/6 |
| phrases8 | tag-sixteen | 28.22 | 148.5 | 0.00 | 0 | 0/6 |
| phrases8 | tag-four | 28.69 | 150.2 | 0.00 | 0 | 0/6 |
| phrases8 | tag-wide | 28.88 | 151.1 | 0.00 | 0 | 0/6 |
| phrases8 | span-int | 28.58 | 150.8 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 595.07 | 4582.7 | 0.00 | 0 | 0/6 |
| report-Q15-100 | tag-eight | 375.63 | 2790.1 | 0.00 | 0 | 0/6 |
| report-Q15-100 | tag-sixteen | 428.56 | 3138.0 | 0.00 | 0 | 1/6 |
| report-Q15-100 | tag-four | 391.27 | 2910.7 | 0.00 | 0 | 2/6 |
| report-Q15-100 | tag-wide | 511.36 | 3784.7 | 0.00 | 0 | 2/6 |
| report-Q15-100 | span-int | 425.07 | 3165.5 | 0.00 | 0 | 1/6 |
| report-Q14-100 | DuckDB | 1052.02 | 8179.3 | 2.52 | 0 | 3/6 |
| report-Q14-100 | tag-eight | 454.95 | 3331.7 | 0.00 | 0 | 2/6 |
| report-Q14-100 | tag-sixteen | 437.95 | 3162.8 | 0.00 | 0 | 1/6 |
| report-Q14-100 | tag-four | 438.80 | 3098.6 | 0.00 | 0 | 2/6 |
| report-Q14-100 | tag-wide | 406.02 | 2908.8 | 0.00 | 0 | 1/6 |
| report-Q14-100 | span-int | 454.68 | 3309.7 | 0.00 | 0 | 1/6 |
| large-24-exact | DuckDB | 313.80 | 2418.7 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-eight | 766.72 | 5760.5 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-sixteen | 886.95 | 6665.9 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-four | 649.20 | 4833.7 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-wide | 586.57 | 4378.4 | 0.00 | 0 | 0/6 |
| large-24-exact | span-int | 1446.73 | 11047.5 | 0.00 | 0 | 0/6 |
| large-17-group | DuckDB | 208.36 | 1588.9 | 0.00 | 0 | 0/6 |
| large-17-group | tag-eight | 425.73 | 3058.9 | 0.00 | 0 | 0/6 |
| large-17-group | tag-sixteen | 512.48 | 3738.5 | 0.00 | 0 | 0/6 |
| large-17-group | tag-four | 369.34 | 2693.0 | 0.00 | 0 | 0/6 |
| large-17-group | tag-wide | 376.68 | 2792.4 | 0.00 | 0 | 0/6 |
| large-17-group | span-int | 714.62 | 5327.5 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 80.99 | 597.2 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-eight | 130.62 | 890.5 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-sixteen | 126.13 | 851.2 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-four | 148.72 | 1034.8 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-wide | 128.94 | 907.0 | 0.00 | 0 | 0/6 |
| large-8-exact | span-int | 245.03 | 1729.1 | 0.00 | 0 | 0/6 |

[tag47-b](tag47-b-stats.csv)
