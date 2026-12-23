### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.38 | 213.3 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-wide | 27.80 | 127.9 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-four | 27.90 | 131.7 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-sixteen | 27.70 | 127.3 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | tag-eight | 27.08 | 120.8 | 0.00 | 0 | 0/6 |
| Q37 URL ranking | span-int | 28.91 | 130.1 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | DuckDB | 42.08 | 179.5 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-wide | 15.88 | 74.2 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-four | 14.38 | 64.8 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-sixteen | 15.35 | 71.5 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | tag-eight | 16.02 | 71.8 | 0.00 | 0 | 0/6 |
| Q38 Title ranking | span-int | 15.41 | 71.3 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | DuckDB | 394.94 | 3022.4 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-wide | 287.64 | 2084.0 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-four | 226.54 | 1653.9 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-sixteen | 257.68 | 1910.7 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | tag-eight | 281.02 | 2114.6 | 0.00 | 0 | 0/6 |
| Q6 distinct phrases | span-int | 241.43 | 1767.9 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | DuckDB | 390.89 | 2997.6 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-wide | 258.70 | 1875.0 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-four | 240.23 | 1760.5 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-sixteen | 242.06 | 1782.8 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | tag-eight | 236.75 | 1745.5 | 0.00 | 0 | 0/6 |
| Q13 phrase ranking | span-int | 253.04 | 1879.7 | 0.00 | 0 | 0/6 |
| large-8-exact | DuckDB | 82.64 | 583.2 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-wide | 138.15 | 961.3 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-four | 121.69 | 851.3 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-sixteen | 118.23 | 806.9 | 0.00 | 0 | 0/6 |
| large-8-exact | tag-eight | 126.17 | 859.5 | 0.00 | 0 | 0/6 |
| large-8-exact | span-int | 263.70 | 1821.9 | 0.00 | 0 | 0/6 |
| large-17-group | DuckDB | 292.40 | 2254.6 | 0.00 | 0 | 0/6 |
| large-17-group | tag-wide | 452.74 | 3295.0 | 0.00 | 0 | 0/6 |
| large-17-group | tag-four | 456.22 | 3380.5 | 0.00 | 0 | 0/6 |
| large-17-group | tag-sixteen | 493.82 | 3598.8 | 0.00 | 0 | 0/6 |
| large-17-group | tag-eight | 430.09 | 3167.6 | 0.00 | 0 | 0/6 |
| large-17-group | span-int | 820.08 | 6134.1 | 0.00 | 0 | 0/6 |
| large-24-exact | DuckDB | 306.78 | 2367.8 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-wide | 547.53 | 4076.1 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-four | 720.20 | 5464.9 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-sixteen | 904.43 | 6833.4 | 0.00 | 0 | 0/6 |
| large-24-exact | tag-eight | 729.41 | 5496.1 | 0.00 | 0 | 0/6 |
| large-24-exact | span-int | 1254.47 | 9620.3 | 0.00 | 0 | 0/6 |
| report-Q14-100 | DuckDB | 940.96 | 7206.6 | 5.08 | 0 | 5/6 |
| report-Q14-100 | tag-wide | 410.41 | 2997.4 | 0.00 | 0 | 0/6 |
| report-Q14-100 | tag-four | 421.78 | 3076.9 | 0.00 | 0 | 0/6 |
| report-Q14-100 | tag-sixteen | 428.89 | 3193.1 | 0.00 | 0 | 0/6 |
| report-Q14-100 | tag-eight | 418.78 | 3089.3 | 0.00 | 0 | 0/6 |
| report-Q14-100 | span-int | 426.37 | 3082.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | DuckDB | 769.05 | 5821.3 | 0.00 | 0 | 0/6 |
| report-Q15-100 | tag-wide | 450.31 | 3388.4 | 0.00 | 0 | 2/6 |
| report-Q15-100 | tag-four | 405.69 | 2985.7 | 0.00 | 0 | 1/6 |
| report-Q15-100 | tag-sixteen | 506.40 | 3782.5 | 0.00 | 0 | 0/6 |
| report-Q15-100 | tag-eight | 432.65 | 3150.7 | 0.00 | 0 | 1/6 |
| report-Q15-100 | span-int | 415.64 | 3100.9 | 0.00 | 0 | 2/6 |
| phrases8 | DuckDB | 36.14 | 229.8 | 0.00 | 0 | 0/6 |
| phrases8 | tag-wide | 29.13 | 149.9 | 0.00 | 0 | 0/6 |
| phrases8 | tag-four | 28.82 | 149.7 | 0.00 | 0 | 0/6 |
| phrases8 | tag-sixteen | 28.30 | 149.9 | 0.00 | 0 | 0/6 |
| phrases8 | tag-eight | 28.40 | 148.0 | 0.00 | 0 | 0/6 |
| phrases8 | span-int | 28.63 | 152.1 | 0.00 | 0 | 0/6 |
| top8 | DuckDB | 41.14 | 259.1 | 0.00 | 0 | 0/6 |
| top8 | tag-wide | 33.95 | 172.6 | 0.00 | 0 | 0/6 |
| top8 | tag-four | 33.62 | 170.7 | 0.00 | 0 | 0/6 |
| top8 | tag-sixteen | 34.79 | 168.1 | 0.00 | 0 | 0/6 |
| top8 | tag-eight | 32.40 | 155.1 | 0.00 | 0 | 0/6 |
| top8 | span-int | 32.88 | 158.1 | 0.00 | 0 | 0/6 |
| report-Q14-8 | DuckDB | 105.19 | 711.5 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-wide | 58.77 | 327.5 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-four | 53.56 | 284.7 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-sixteen | 50.83 | 284.2 | 0.00 | 0 | 0/6 |
| report-Q14-8 | tag-eight | 53.33 | 281.3 | 0.00 | 0 | 0/6 |
| report-Q14-8 | span-int | 53.57 | 299.5 | 0.00 | 0 | 0/6 |
| report-Q15-8 | DuckDB | 66.34 | 440.9 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-wide | 55.78 | 292.0 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-four | 67.39 | 377.0 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-sixteen | 54.43 | 283.8 | 0.00 | 0 | 0/6 |
| report-Q15-8 | tag-eight | 52.85 | 274.8 | 0.00 | 0 | 0/6 |
| report-Q15-8 | span-int | 56.94 | 310.3 | 0.00 | 0 | 0/6 |
| self-spread-group | DuckDB | 19.75 | 121.3 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-wide | 13.26 | 91.0 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-four | 12.51 | 85.1 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-sixteen | 12.38 | 80.9 | 0.00 | 0 | 0/6 |
| self-spread-group | tag-eight | 12.34 | 84.4 | 0.00 | 0 | 0/6 |
| self-spread-group | span-int | 12.57 | 85.7 | 0.00 | 0 | 0/6 |
| self-many-group | DuckDB | 41.91 | 279.8 | 0.00 | 0 | 0/6 |
| self-many-group | tag-wide | 45.09 | 315.7 | 0.00 | 0 | 0/6 |
| self-many-group | tag-four | 43.53 | 309.0 | 0.00 | 0 | 0/6 |
| self-many-group | tag-sixteen | 44.00 | 311.8 | 0.00 | 0 | 0/6 |
| self-many-group | tag-eight | 45.01 | 313.7 | 0.00 | 0 | 0/6 |
| self-many-group | span-int | 47.66 | 330.2 | 0.00 | 0 | 0/6 |
| self-hot-group | DuckDB | 22.25 | 137.1 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-wide | 15.29 | 103.3 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-four | 15.04 | 94.3 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-sixteen | 14.21 | 94.9 | 0.00 | 0 | 0/6 |
| self-hot-group | tag-eight | 14.62 | 92.3 | 0.00 | 0 | 0/6 |
| self-hot-group | span-int | 15.11 | 97.8 | 0.00 | 0 | 0/6 |
| self-many-exact | DuckDB | 36.64 | 248.3 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-wide | 28.28 | 199.0 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-four | 27.79 | 193.6 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-sixteen | 29.64 | 200.4 | 0.00 | 0 | 0/6 |
| self-many-exact | tag-eight | 27.55 | 194.1 | 0.00 | 0 | 0/6 |
| self-many-exact | span-int | 30.85 | 210.3 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | DuckDB | 47.27 | 311.9 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-wide | 82.95 | 569.1 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-four | 74.45 | 528.8 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-sixteen | 74.81 | 525.5 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | tag-eight | 78.97 | 523.9 | 0.00 | 0 | 0/6 |
| many-dense-SNAPPY-group | span-int | 82.88 | 584.1 | 0.00 | 0 | 0/6 |
| exact-Title-8 | DuckDB | 169.12 | 1152.7 | 0.00 | 0 | 0/6 |
| exact-Title-8 | tag-wide | 124.07 | 758.1 | 0.00 | 0 | 1/6 |
| exact-Title-8 | tag-four | 121.20 | 718.0 | 0.00 | 0 | 1/6 |
| exact-Title-8 | tag-sixteen | 122.26 | 764.2 | 0.00 | 0 | 1/6 |
| exact-Title-8 | tag-eight | 118.59 | 727.9 | 0.00 | 0 | 0/6 |
| exact-Title-8 | span-int | 123.75 | 741.4 | 0.00 | 0 | 0/6 |
| exact-URL-8 | DuckDB | 150.85 | 1023.8 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-wide | 131.56 | 773.3 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-four | 115.18 | 699.6 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-sixteen | 108.87 | 655.8 | 0.00 | 0 | 0/6 |
| exact-URL-8 | tag-eight | 110.56 | 667.0 | 0.00 | 0 | 0/6 |
| exact-URL-8 | span-int | 119.81 | 685.9 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | DuckDB | 180.91 | 1234.8 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-wide | 134.58 | 767.1 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-four | 136.81 | 824.8 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | tag-sixteen | 126.97 | 742.0 | 0.00 | 0 | 1/6 |
| exact-Referer-8 | tag-eight | 118.27 | 705.5 | 0.00 | 0 | 0/6 |
| exact-Referer-8 | span-int | 139.89 | 832.9 | 0.00 | 0 | 0/6 |
| short-be7-group | DuckDB | 4.76 | 17.9 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-wide | 3.61 | 18.7 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-four | 3.33 | 17.1 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-sixteen | 2.98 | 16.7 | 0.00 | 0 | 0/6 |
| short-be7-group | tag-eight | 3.39 | 17.8 | 0.00 | 0 | 0/6 |
| short-be7-group | span-int | 3.43 | 17.1 | 0.00 | 0 | 0/6 |
| short-collisions-exact | DuckDB | 3.70 | 12.9 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-wide | 3.64 | 16.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-four | 3.43 | 16.5 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-sixteen | 3.57 | 16.5 | 0.00 | 0 | 0/6 |
| short-collisions-exact | tag-eight | 3.53 | 16.7 | 0.00 | 0 | 0/6 |
| short-collisions-exact | span-int | 3.46 | 16.4 | 0.00 | 0 | 0/6 |

[tag47-a](tag47-a-stats.csv)
