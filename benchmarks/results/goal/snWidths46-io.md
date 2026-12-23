### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| NYC taxi | DuckDB | 29.36 | 213.1 | 0.00 | 0 | 0/10 |
| NYC taxi | sn-adaptive | 10.17 | 76.5 | 0.00 | 0 | 0/10 |
| NYC taxi | sn-narrow | 10.03 | 76.0 | 0.00 | 0 | 0/10 |
| NYC taxi | sn-limitless | 10.57 | 79.6 | 0.00 | 0 | 0/10 |
| NYC taxi | v45 | 10.11 | 76.1 | 0.00 | 0 | 0/10 |
| Hits regions | DuckDB | 8.18 | 51.6 | 0.00 | 0 | 0/10 |
| Hits regions | sn-adaptive | 3.97 | 27.4 | 0.00 | 0 | 0/10 |
| Hits regions | sn-narrow | 3.94 | 27.4 | 0.00 | 0 | 0/10 |
| Hits regions | sn-limitless | 3.92 | 27.2 | 0.00 | 0 | 0/10 |
| Hits regions | v45 | 3.91 | 27.1 | 0.00 | 0 | 0/10 |
| SF10 lineitem | DuckDB | 111.06 | 865.3 | 0.00 | 0 | 0/10 |
| SF10 lineitem | sn-adaptive | 44.86 | 328.3 | 0.00 | 0 | 0/10 |
| SF10 lineitem | sn-narrow | 41.71 | 327.5 | 0.00 | 0 | 0/10 |
| SF10 lineitem | sn-limitless | 41.50 | 327.4 | 0.00 | 0 | 0/10 |
| SF10 lineitem | v45 | 41.42 | 326.8 | 0.00 | 0 | 0/10 |
| URL nonempty | DuckDB | 49.03 | 316.6 | 0.00 | 0 | 0/10 |
| URL nonempty | sn-adaptive | 10.46 | 39.8 | 0.00 | 0 | 0/10 |
| URL nonempty | sn-narrow | 10.54 | 39.3 | 0.00 | 0 | 0/10 |
| URL nonempty | sn-limitless | 11.91 | 42.8 | 0.00 | 0 | 0/10 |
| URL nonempty | v45 | 10.48 | 38.3 | 0.00 | 0 | 0/10 |
| Title nonempty | DuckDB | 85.89 | 525.4 | 0.00 | 0 | 0/10 |
| Title nonempty | sn-adaptive | 37.12 | 204.6 | 0.00 | 0 | 0/10 |
| Title nonempty | sn-narrow | 37.37 | 212.3 | 0.00 | 0 | 0/10 |
| Title nonempty | sn-limitless | 39.57 | 218.5 | 0.00 | 0 | 0/10 |
| Title nonempty | v45 | 37.08 | 208.2 | 0.00 | 0 | 0/10 |
| Model nonempty | DuckDB | 3.63 | 18.1 | 0.00 | 0 | 0/10 |
| Model nonempty | sn-adaptive | 0.84 | 3.8 | 0.00 | 0 | 0/10 |
| Model nonempty | sn-narrow | 0.84 | 3.8 | 0.00 | 0 | 0/10 |
| Model nonempty | sn-limitless | 0.82 | 3.8 | 0.00 | 0 | 0/10 |
| Model nonempty | v45 | 0.84 | 3.8 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | DuckDB | 59.69 | 226.2 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | sn-adaptive | 26.77 | 121.1 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | sn-narrow | 26.46 | 120.9 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | sn-limitless | 27.57 | 122.7 | 0.00 | 0 | 0/10 |
| Q37 URL ranking | v45 | 27.50 | 124.7 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | DuckDB | 42.17 | 184.4 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | sn-adaptive | 16.09 | 78.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | sn-narrow | 14.75 | 65.9 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | sn-limitless | 14.59 | 64.3 | 0.00 | 0 | 0/10 |
| Q38 Title ranking | v45 | 17.40 | 74.5 | 0.00 | 0 | 0/10 |
| Q5 distinct users | DuckDB | 338.25 | 2622.7 | 0.00 | 0 | 0/10 |
| Q5 distinct users | sn-adaptive | 115.28 | 790.9 | 0.00 | 0 | 0/10 |
| Q5 distinct users | sn-narrow | 121.86 | 838.4 | 0.00 | 0 | 0/10 |
| Q5 distinct users | sn-limitless | 120.14 | 819.9 | 0.00 | 0 | 0/10 |
| Q5 distinct users | v45 | 136.69 | 926.5 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | DuckDB | 402.63 | 3076.1 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | sn-adaptive | 260.23 | 1824.3 | 0.00 | 0 | 0/10 |
| Q6 distinct phrases | sn-narrow | 271.48 | 1932.5 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | sn-limitless | 265.98 | 1899.1 | 0.00 | 0 | 1/10 |
| Q6 distinct phrases | v45 | 247.42 | 1742.4 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | DuckDB | 393.27 | 3034.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | sn-adaptive | 333.99 | 2170.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | sn-narrow | 348.91 | 2332.9 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | sn-limitless | 309.29 | 2019.5 | 0.00 | 0 | 0/10 |
| Q13 phrase ranking | v45 | 324.52 | 2153.8 | 0.00 | 0 | 0/10 |
| Q21 URL contains | DuckDB | 1238.54 | 9700.8 | 0.00 | 0 | 0/10 |
| Q21 URL contains | sn-adaptive | 467.44 | 3664.4 | 0.00 | 0 | 0/10 |
| Q21 URL contains | sn-narrow | 429.29 | 3357.8 | 0.00 | 0 | 0/10 |
| Q21 URL contains | sn-limitless | 512.85 | 4032.7 | 0.00 | 0 | 0/10 |
| Q21 URL contains | v45 | 412.81 | 3220.9 | 0.00 | 0 | 0/10 |
| find-url | DuckDB | 124.82 | 818.4 | 0.00 | 0 | 0/10 |
| find-url | sn-adaptive | 39.67 | 261.5 | 0.00 | 0 | 0/10 |
| find-url | sn-narrow | 39.64 | 247.7 | 0.00 | 0 | 0/10 |
| find-url | sn-limitless | 43.40 | 282.3 | 0.00 | 0 | 0/10 |
| find-url | v45 | 40.82 | 255.3 | 0.00 | 0 | 0/10 |
| find-title | DuckDB | 257.44 | 1735.6 | 0.00 | 0 | 0/10 |
| find-title | sn-adaptive | 56.52 | 380.6 | 0.00 | 0 | 0/10 |
| find-title | sn-narrow | 55.69 | 377.7 | 0.00 | 0 | 0/10 |
| find-title | sn-limitless | 57.39 | 391.2 | 0.00 | 0 | 0/10 |
| find-title | v45 | 55.32 | 371.8 | 0.00 | 0 | 0/10 |
| search-labels-pending | DuckDB | 11.59 | 64.4 | 0.00 | 0 | 0/10 |
| search-labels-pending | sn-adaptive | 4.57 | 25.7 | 0.00 | 0 | 0/10 |
| search-labels-pending | sn-narrow | 3.83 | 23.8 | 0.00 | 0 | 0/10 |
| search-labels-pending | sn-limitless | 4.37 | 26.0 | 0.00 | 0 | 0/10 |
| search-labels-pending | v45 | 3.91 | 23.9 | 0.00 | 0 | 0/10 |
| search-alternating-aac | DuckDB | 64.54 | 404.8 | 0.00 | 0 | 0/10 |
| search-alternating-aac | sn-adaptive | 4.52 | 24.4 | 0.00 | 0 | 0/10 |
| search-alternating-aac | sn-narrow | 4.43 | 24.1 | 0.00 | 0 | 0/10 |
| search-alternating-aac | sn-limitless | 4.45 | 25.2 | 0.00 | 0 | 0/10 |
| search-alternating-aac | v45 | 4.37 | 23.8 | 0.00 | 0 | 0/10 |
| spread-dense-SNAPPY-count | DuckDB | 13.78 | 84.9 | 0.00 | 0 | 0/10 |
| spread-dense-SNAPPY-count | sn-adaptive | 7.05 | 53.1 | 0.00 | 0 | 0/10 |
| spread-dense-SNAPPY-count | sn-narrow | 7.32 | 54.5 | 0.00 | 0 | 0/10 |
| spread-dense-SNAPPY-count | sn-limitless | 7.04 | 52.5 | 0.00 | 0 | 0/10 |
| spread-dense-SNAPPY-count | v45 | 7.04 | 52.4 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-count | DuckDB | 16.11 | 99.5 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-count | sn-adaptive | 8.48 | 64.1 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-count | sn-narrow | 8.41 | 63.4 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-count | sn-limitless | 8.39 | 63.4 | 0.00 | 0 | 0/10 |
| many-dense-SNAPPY-count | v45 | 8.43 | 63.6 | 0.00 | 0 | 0/10 |
| URL-dense-SNAPPY-count | DuckDB | 28.78 | 192.6 | 0.00 | 0 | 0/10 |
| URL-dense-SNAPPY-count | sn-adaptive | 18.25 | 130.8 | 0.00 | 0 | 0/10 |
| URL-dense-SNAPPY-count | sn-narrow | 18.07 | 127.5 | 0.00 | 0 | 0/10 |
| URL-dense-SNAPPY-count | sn-limitless | 19.73 | 138.9 | 0.00 | 0 | 0/10 |
| URL-dense-SNAPPY-count | v45 | 17.93 | 127.1 | 0.00 | 0 | 0/10 |
| Title-sparse-SNAPPY-count | DuckDB | 42.40 | 269.1 | 0.00 | 0 | 0/10 |
| Title-sparse-SNAPPY-count | sn-adaptive | 29.80 | 189.0 | 0.00 | 0 | 0/10 |
| Title-sparse-SNAPPY-count | sn-narrow | 29.57 | 188.1 | 0.00 | 0 | 0/10 |
| Title-sparse-SNAPPY-count | sn-limitless | 31.02 | 196.2 | 0.00 | 0 | 0/10 |
| Title-sparse-SNAPPY-count | v45 | 29.44 | 186.2 | 0.00 | 0 | 0/10 |
| self-dict-group | DuckDB | 5.38 | 29.4 | 0.00 | 0 | 0/10 |
| self-dict-group | sn-adaptive | 3.46 | 23.2 | 0.00 | 0 | 0/10 |
| self-dict-group | sn-narrow | 3.57 | 24.0 | 0.00 | 0 | 0/10 |
| self-dict-group | sn-limitless | 3.54 | 23.9 | 0.00 | 0 | 0/10 |
| self-dict-group | v45 | 3.43 | 23.1 | 0.00 | 0 | 0/10 |
| self-many-group | DuckDB | 48.26 | 330.5 | 0.00 | 0 | 0/10 |
| self-many-group | sn-adaptive | 50.17 | 330.6 | 0.00 | 0 | 0/10 |
| self-many-group | sn-narrow | 52.44 | 347.5 | 0.00 | 0 | 0/10 |
| self-many-group | sn-limitless | 49.59 | 328.9 | 0.00 | 0 | 0/10 |
| self-many-group | v45 | 53.32 | 360.8 | 0.00 | 0 | 0/10 |
| report-Q9-100 | DuckDB | 448.87 | 3451.4 | 0.00 | 0 | 1/10 |
| report-Q9-100 | sn-adaptive | 257.27 | 1751.3 | 0.00 | 0 | 0/10 |
| report-Q9-100 | sn-narrow | 280.01 | 1927.0 | 0.00 | 0 | 1/10 |
| report-Q9-100 | sn-limitless | 271.04 | 1875.3 | 0.00 | 0 | 1/10 |
| report-Q9-100 | v45 | 251.74 | 1743.2 | 0.00 | 0 | 0/10 |
| report-Q11-100 | DuckDB | 116.13 | 854.0 | 0.00 | 0 | 1/10 |
| report-Q11-100 | sn-adaptive | 63.18 | 459.9 | 0.00 | 0 | 0/10 |
| report-Q11-100 | sn-narrow | 62.44 | 457.1 | 0.00 | 0 | 0/10 |
| report-Q11-100 | sn-limitless | 67.69 | 494.0 | 0.00 | 0 | 0/10 |
| report-Q11-100 | v45 | 64.67 | 472.4 | 0.00 | 0 | 0/10 |
| report-Q14-100 | DuckDB | 818.57 | 6229.6 | 0.22 | 0 | 5/10 |
| report-Q14-100 | sn-adaptive | 448.28 | 3031.3 | 0.00 | 0 | 0/10 |
| report-Q14-100 | sn-narrow | 455.37 | 3071.5 | 0.00 | 0 | 0/10 |
| report-Q14-100 | sn-limitless | 448.72 | 3013.0 | 0.00 | 0 | 0/10 |
| report-Q14-100 | v45 | 443.85 | 3007.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | DuckDB | 618.61 | 4752.2 | 0.00 | 0 | 0/10 |
| report-Q15-100 | sn-adaptive | 438.15 | 3000.7 | 0.00 | 0 | 0/10 |
| report-Q15-100 | sn-narrow | 454.97 | 3148.8 | 0.00 | 0 | 0/10 |
| report-Q15-100 | sn-limitless | 442.56 | 3049.6 | 0.00 | 0 | 0/10 |
| report-Q15-100 | v45 | 450.02 | 3090.8 | 0.00 | 0 | 0/10 |

[snWidths46](snWidths46-stats.csv)
