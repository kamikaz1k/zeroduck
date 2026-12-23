### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 60.16 | 254.8 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-divide | 28.25 | 129.6 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-split | 26.92 | 120.3 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-range | 27.10 | 122.2 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-eight | 27.67 | 123.7 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | DuckDB | 34.48 | 141.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-divide | 13.31 | 58.1 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-split | 12.76 | 57.3 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-range | 12.42 | 56.5 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-eight | 12.63 | 57.0 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | DuckDB | 425.02 | 3249.9 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-divide | 261.03 | 1918.1 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-split | 265.90 | 1986.4 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-range | 253.07 | 1857.7 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-eight | 276.90 | 2042.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | DuckDB | 511.63 | 3935.2 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-divide | 260.45 | 1903.1 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-split | 279.37 | 2072.6 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-range | 268.07 | 1990.5 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | tag-eight | 258.50 | 1874.5 | 0.00 | 0 | 0/5 |
| short-collisions-exact | DuckDB | 4.33 | 14.4 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-divide | 3.26 | 15.4 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-split | 4.01 | 16.9 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-range | 2.73 | 13.9 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-eight | 3.99 | 16.9 | 0.00 | 0 | 0/5 |
| short-be7-group | DuckDB | 5.29 | 20.7 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-divide | 3.69 | 17.5 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-split | 3.59 | 18.0 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-range | 3.73 | 17.7 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-eight | 3.28 | 16.8 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | DuckDB | 155.59 | 1106.2 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-divide | 153.22 | 809.0 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-split | 118.25 | 723.5 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-range | 131.91 | 815.7 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-eight | 162.91 | 934.0 | 0.00 | 0 | 0/5 |
| exact-URL-8 | DuckDB | 146.13 | 1008.3 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-divide | 104.84 | 624.9 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-split | 119.22 | 733.1 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-range | 104.08 | 630.6 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-eight | 102.75 | 618.6 | 0.00 | 0 | 0/5 |
| exact-Title-8 | DuckDB | 197.69 | 1283.7 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-divide | 137.11 | 850.2 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-split | 141.13 | 854.6 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-range | 132.93 | 792.6 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-eight | 128.28 | 804.2 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | DuckDB | 54.72 | 380.8 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-divide | 88.51 | 607.5 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-split | 81.07 | 568.8 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-range | 88.87 | 618.9 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-eight | 80.60 | 543.7 | 0.00 | 0 | 0/5 |
| self-many-exact | DuckDB | 34.93 | 243.2 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-divide | 27.44 | 193.0 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-split | 28.00 | 196.4 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-range | 27.43 | 192.5 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-eight | 28.33 | 195.8 | 0.00 | 0 | 0/5 |
| self-hot-group | DuckDB | 23.15 | 154.0 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-divide | 13.61 | 94.5 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-split | 13.42 | 92.9 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-range | 13.45 | 93.0 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-eight | 14.77 | 98.1 | 0.00 | 0 | 0/5 |
| self-many-group | DuckDB | 49.06 | 326.5 | 0.00 | 0 | 0/5 |
| self-many-group | tag-divide | 52.37 | 351.7 | 0.00 | 0 | 0/5 |
| self-many-group | tag-split | 55.25 | 375.8 | 0.00 | 0 | 0/5 |
| self-many-group | tag-range | 49.11 | 345.7 | 0.00 | 0 | 0/5 |
| self-many-group | tag-eight | 49.17 | 334.6 | 0.00 | 0 | 0/5 |
| self-spread-group | DuckDB | 18.79 | 120.9 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-divide | 12.39 | 83.6 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-split | 12.60 | 85.3 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-range | 12.46 | 84.0 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-eight | 12.50 | 81.9 | 0.00 | 0 | 0/5 |
| report-Q15-8 | DuckDB | 71.21 | 488.7 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-divide | 59.70 | 293.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-split | 53.07 | 270.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-range | 54.03 | 263.7 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-eight | 53.36 | 300.6 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 83.87 | 565.0 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-divide | 54.60 | 299.5 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-split | 57.32 | 324.4 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-range | 48.77 | 262.4 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-eight | 47.95 | 247.9 | 0.00 | 0 | 0/5 |
| top8 | DuckDB | 47.91 | 297.6 | 0.00 | 0 | 0/5 |
| top8 | tag-divide | 35.67 | 175.3 | 0.00 | 0 | 0/5 |
| top8 | tag-split | 32.84 | 168.7 | 0.00 | 0 | 0/5 |
| top8 | tag-range | 33.17 | 172.4 | 0.00 | 0 | 0/5 |
| top8 | tag-eight | 33.98 | 166.7 | 0.00 | 0 | 0/5 |
| phrases8 | DuckDB | 36.14 | 235.1 | 0.00 | 0 | 0/5 |
| phrases8 | tag-divide | 28.36 | 148.1 | 0.00 | 0 | 0/5 |
| phrases8 | tag-split | 28.14 | 148.2 | 0.00 | 0 | 0/5 |
| phrases8 | tag-range | 28.43 | 149.2 | 0.00 | 0 | 0/5 |
| phrases8 | tag-eight | 28.41 | 149.5 | 0.00 | 0 | 0/5 |
| report-Q15-100 | DuckDB | 695.79 | 5300.9 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-divide | 430.62 | 3234.8 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-split | 404.18 | 2989.1 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-range | 444.37 | 3278.1 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-eight | 420.37 | 3124.4 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 855.50 | 6557.6 | 44.80 | 0 | 5/5 |
| report-Q14-100 | tag-divide | 373.50 | 2740.1 | 0.00 | 0 | 1/5 |
| report-Q14-100 | tag-split | 568.25 | 4227.9 | 0.00 | 0 | 2/5 |
| report-Q14-100 | tag-range | 717.95 | 5348.4 | 0.00 | 0 | 1/5 |
| report-Q14-100 | tag-eight | 626.96 | 4732.7 | 0.00 | 0 | 1/5 |
| large-24-exact | DuckDB | 368.78 | 2873.5 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-divide | 917.72 | 6988.1 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-split | 774.84 | 5821.3 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-range | 954.67 | 7354.0 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-eight | 831.03 | 6349.7 | 0.00 | 0 | 0/5 |
| large-17-group | DuckDB | 270.84 | 2056.1 | 0.00 | 0 | 0/5 |
| large-17-group | tag-divide | 471.78 | 3482.5 | 0.00 | 0 | 0/5 |
| large-17-group | tag-split | 510.98 | 3737.7 | 0.00 | 0 | 0/5 |
| large-17-group | tag-range | 407.26 | 2982.7 | 0.00 | 0 | 0/5 |
| large-17-group | tag-eight | 435.73 | 3158.9 | 0.00 | 0 | 0/5 |
| large-8-exact | DuckDB | 78.67 | 593.6 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-divide | 122.87 | 819.3 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-split | 127.87 | 843.4 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-range | 134.82 | 912.0 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-eight | 125.63 | 838.3 | 0.00 | 0 | 0/5 |

[range47-b](range47-b-stats.csv)
