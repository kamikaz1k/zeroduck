### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.20 | 235.9 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-range | 28.57 | 130.1 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-split | 26.76 | 121.7 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-divide | 27.79 | 123.4 | 0.00 | 0 | 0/5 |
| Q37 URL ranking | tag-eight | 26.33 | 118.1 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | DuckDB | 35.90 | 147.3 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-range | 13.09 | 58.5 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-split | 12.31 | 58.9 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-divide | 13.77 | 58.7 | 0.00 | 0 | 0/5 |
| Q38 Title ranking | tag-eight | 13.38 | 58.1 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | DuckDB | 429.51 | 3320.9 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-range | 263.44 | 1891.8 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-split | 264.66 | 1978.3 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-divide | 240.75 | 1776.2 | 0.00 | 0 | 0/5 |
| Q6 distinct phrases | tag-eight | 246.61 | 1846.7 | 0.00 | 0 | 0/5 |
| Q13 phrase ranking | DuckDB | 1009.98 | 7787.9 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | tag-range | 380.02 | 2862.7 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | tag-split | 317.06 | 2274.4 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | tag-divide | 455.07 | 3422.4 | 0.00 | 0 | 1/5 |
| Q13 phrase ranking | tag-eight | 287.46 | 2055.9 | 0.00 | 0 | 1/5 |
| large-8-exact | DuckDB | 88.95 | 658.5 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-range | 109.82 | 771.1 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-split | 146.51 | 1012.6 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-divide | 123.84 | 870.4 | 0.00 | 0 | 0/5 |
| large-8-exact | tag-eight | 120.89 | 829.4 | 0.00 | 0 | 0/5 |
| large-17-group | DuckDB | 381.13 | 2801.4 | 0.00 | 0 | 0/5 |
| large-17-group | tag-range | 575.43 | 4339.3 | 0.00 | 0 | 0/5 |
| large-17-group | tag-split | 641.81 | 4856.6 | 0.00 | 0 | 0/5 |
| large-17-group | tag-divide | 615.39 | 4591.4 | 0.00 | 0 | 0/5 |
| large-17-group | tag-eight | 805.55 | 6061.1 | 0.00 | 0 | 0/5 |
| large-24-exact | DuckDB | 326.82 | 2431.8 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-range | 985.13 | 7485.9 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-split | 917.39 | 6958.8 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-divide | 973.87 | 7371.3 | 0.00 | 0 | 0/5 |
| large-24-exact | tag-eight | 811.62 | 6156.4 | 0.00 | 0 | 0/5 |
| report-Q14-100 | DuckDB | 1307.34 | 10154.3 | 11.95 | 0 | 5/5 |
| report-Q14-100 | tag-range | 462.31 | 3399.7 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-split | 504.19 | 3752.4 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-divide | 849.37 | 6389.1 | 0.00 | 0 | 0/5 |
| report-Q14-100 | tag-eight | 474.20 | 3482.6 | 0.00 | 0 | 0/5 |
| report-Q15-100 | DuckDB | 811.37 | 6303.6 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-range | 693.80 | 5179.1 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-split | 516.70 | 3819.8 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-divide | 481.54 | 3562.1 | 0.00 | 0 | 0/5 |
| report-Q15-100 | tag-eight | 469.84 | 3509.8 | 0.00 | 0 | 0/5 |
| phrases8 | DuckDB | 35.86 | 227.3 | 0.00 | 0 | 0/5 |
| phrases8 | tag-range | 28.67 | 151.4 | 0.00 | 0 | 1/5 |
| phrases8 | tag-split | 28.32 | 150.1 | 0.00 | 0 | 0/5 |
| phrases8 | tag-divide | 28.86 | 149.0 | 0.00 | 0 | 0/5 |
| phrases8 | tag-eight | 29.14 | 151.7 | 0.00 | 0 | 0/5 |
| top8 | DuckDB | 52.31 | 337.1 | 0.00 | 0 | 0/5 |
| top8 | tag-range | 44.76 | 246.5 | 0.00 | 0 | 0/5 |
| top8 | tag-split | 35.24 | 187.5 | 0.00 | 0 | 0/5 |
| top8 | tag-divide | 39.84 | 211.2 | 0.00 | 0 | 0/5 |
| top8 | tag-eight | 47.31 | 231.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | DuckDB | 91.91 | 608.3 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-range | 51.26 | 296.8 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-split | 51.37 | 256.7 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-divide | 49.64 | 263.4 | 0.00 | 0 | 0/5 |
| report-Q14-8 | tag-eight | 55.32 | 301.2 | 0.00 | 0 | 0/5 |
| report-Q15-8 | DuckDB | 85.42 | 542.6 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-range | 80.72 | 485.1 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-split | 54.42 | 289.3 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-divide | 60.64 | 330.6 | 0.00 | 0 | 0/5 |
| report-Q15-8 | tag-eight | 56.61 | 325.3 | 0.00 | 0 | 0/5 |
| self-spread-group | DuckDB | 18.51 | 116.9 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-range | 12.03 | 81.0 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-split | 12.03 | 80.9 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-divide | 11.93 | 80.1 | 0.00 | 0 | 0/5 |
| self-spread-group | tag-eight | 11.97 | 80.5 | 0.00 | 0 | 0/5 |
| self-many-group | DuckDB | 53.25 | 352.7 | 0.00 | 0 | 0/5 |
| self-many-group | tag-range | 50.49 | 341.9 | 0.00 | 0 | 0/5 |
| self-many-group | tag-split | 54.49 | 361.3 | 0.00 | 0 | 0/5 |
| self-many-group | tag-divide | 54.85 | 378.9 | 0.00 | 0 | 0/5 |
| self-many-group | tag-eight | 51.74 | 357.3 | 0.00 | 0 | 0/5 |
| self-hot-group | DuckDB | 19.81 | 130.5 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-range | 14.34 | 98.4 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-split | 14.72 | 99.8 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-divide | 15.31 | 102.7 | 0.00 | 0 | 0/5 |
| self-hot-group | tag-eight | 13.93 | 96.2 | 0.00 | 0 | 0/5 |
| self-many-exact | DuckDB | 47.60 | 340.5 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-range | 30.94 | 209.1 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-split | 28.88 | 203.2 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-divide | 33.35 | 224.4 | 0.00 | 0 | 0/5 |
| self-many-exact | tag-eight | 28.34 | 200.6 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | DuckDB | 51.95 | 373.2 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-range | 102.45 | 729.8 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-split | 90.55 | 614.4 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-divide | 101.06 | 717.5 | 0.00 | 0 | 0/5 |
| many-dense-SNAPPY-group | tag-eight | 82.94 | 583.9 | 0.00 | 0 | 0/5 |
| exact-Title-8 | DuckDB | 173.38 | 1184.0 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-range | 119.92 | 738.1 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-split | 119.04 | 724.0 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-divide | 130.56 | 782.7 | 0.00 | 0 | 0/5 |
| exact-Title-8 | tag-eight | 123.36 | 756.5 | 0.00 | 0 | 0/5 |
| exact-URL-8 | DuckDB | 151.73 | 1059.1 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-range | 123.86 | 652.5 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-split | 126.46 | 740.4 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-divide | 101.32 | 634.2 | 0.00 | 0 | 0/5 |
| exact-URL-8 | tag-eight | 104.42 | 669.2 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | DuckDB | 171.05 | 1155.6 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-range | 115.65 | 699.7 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-split | 109.95 | 657.6 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-divide | 119.10 | 729.0 | 0.00 | 0 | 0/5 |
| exact-Referer-8 | tag-eight | 135.45 | 763.7 | 0.00 | 0 | 0/5 |
| short-be7-group | DuckDB | 8.31 | 36.3 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-range | 4.79 | 27.0 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-split | 4.16 | 20.7 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-divide | 4.11 | 22.1 | 0.00 | 0 | 0/5 |
| short-be7-group | tag-eight | 4.99 | 23.3 | 0.00 | 0 | 0/5 |
| short-collisions-exact | DuckDB | 4.83 | 17.9 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-range | 3.28 | 13.6 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-split | 3.56 | 17.0 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-divide | 3.04 | 13.5 | 0.00 | 0 | 0/5 |
| short-collisions-exact | tag-eight | 3.24 | 16.9 | 0.00 | 0 | 0/5 |

[range47-a](range47-a-stats.csv)
