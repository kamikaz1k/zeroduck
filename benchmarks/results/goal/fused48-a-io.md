### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.45 | 221.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 26.13 | 119.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | fused-sign | 26.22 | 119.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | fused-once | 26.27 | 119.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.11 | 120.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.86 | 147.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 14.34 | 64.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | fused-sign | 14.15 | 64.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | fused-once | 13.70 | 61.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 14.07 | 64.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 339.45 | 2595.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 115.27 | 793.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | fused-sign | 110.56 | 767.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | fused-once | 111.17 | 765.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 117.45 | 800.4 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 428.54 | 3302.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 248.63 | 1768.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | fused-sign | 235.20 | 1711.6 | 0.00 | 0 | 1/20 |
| Q6 distinct phrases | fused-once | 238.67 | 1759.6 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 256.54 | 1889.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 479.41 | 3689.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 263.59 | 1904.9 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | fused-sign | 288.25 | 2058.7 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | fused-once | 255.85 | 1843.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 294.35 | 2109.5 | 0.00 | 0 | 2/20 |
| report-Q15-100 | DuckDB | 585.21 | 4506.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 343.47 | 2527.7 | 0.00 | 0 | 0/20 |
| report-Q15-100 | fused-sign | 373.71 | 2772.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | fused-once | 339.65 | 2505.3 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 367.78 | 2658.3 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 35.63 | 228.4 | 0.00 | 0 | 0/20 |
| phrases8 | direct-index-next | 29.03 | 153.4 | 0.00 | 0 | 0/20 |
| phrases8 | fused-sign | 27.50 | 145.8 | 0.00 | 0 | 0/20 |
| phrases8 | fused-once | 27.66 | 146.2 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 28.40 | 150.3 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 41.60 | 258.7 | 0.00 | 0 | 0/20 |
| top8 | direct-index-next | 32.77 | 162.2 | 0.00 | 0 | 0/20 |
| top8 | fused-sign | 33.24 | 164.1 | 0.00 | 0 | 0/20 |
| top8 | fused-once | 33.54 | 163.7 | 0.00 | 0 | 0/20 |
| top8 | v47 | 32.98 | 160.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 202.49 | 1358.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-index-next | 138.10 | 841.4 | 0.00 | 0 | 0/20 |
| exact-Title-8 | fused-sign | 129.64 | 818.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | fused-once | 140.55 | 856.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 132.77 | 779.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 147.20 | 1016.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-index-next | 110.61 | 682.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | fused-sign | 103.98 | 657.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | fused-once | 110.37 | 645.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 117.82 | 696.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 170.35 | 1146.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-index-next | 118.48 | 692.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | fused-sign | 121.61 | 725.1 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | fused-once | 116.65 | 702.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 119.30 | 715.1 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 6.13 | 26.7 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.51 | 5.9 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | fused-sign | 1.54 | 6.1 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | fused-once | 1.60 | 6.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.47 | 6.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 19.64 | 126.1 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-index-next | 10.12 | 64.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | fused-sign | 10.21 | 64.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | fused-once | 9.86 | 64.2 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 9.03 | 57.4 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 42.27 | 291.6 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-index-next | 31.02 | 212.7 | 0.00 | 0 | 0/20 |
| self-many-exact | fused-sign | 33.31 | 222.8 | 0.00 | 0 | 0/20 |
| self-many-exact | fused-once | 29.87 | 205.3 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 31.63 | 217.0 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 7.00 | 35.1 | 0.00 | 0 | 0/20 |
| self-dict-exact | direct-index-next | 3.02 | 15.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | fused-sign | 3.16 | 16.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | fused-once | 3.25 | 16.7 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 3.01 | 15.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 18.52 | 118.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-index-next | 9.96 | 63.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | fused-sign | 10.11 | 64.2 | 0.00 | 0 | 0/20 |
| self-spread-exact | fused-once | 9.97 | 64.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.79 | 55.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.60 | 19.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-index-next | 3.87 | 22.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | fused-sign | 3.95 | 21.4 | 0.00 | 0 | 0/20 |
| short-variable-exact | fused-once | 3.73 | 21.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 3.83 | 22.2 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 3.77 | 15.1 | 0.00 | 0 | 0/20 |
| short-be2-exact | direct-index-next | 1.65 | 7.7 | 0.00 | 0 | 0/20 |
| short-be2-exact | fused-sign | 1.59 | 7.6 | 0.00 | 0 | 0/20 |
| short-be2-exact | fused-once | 1.59 | 7.9 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.60 | 7.6 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 6.28 | 20.8 | 0.00 | 0 | 0/20 |
| short-le3-exact | direct-index-next | 2.74 | 10.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | fused-sign | 2.89 | 11.5 | 0.00 | 0 | 0/20 |
| short-le3-exact | fused-once | 2.84 | 11.0 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 2.68 | 9.9 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 5.33 | 21.3 | 0.00 | 0 | 0/20 |
| short-be16-exact | direct-index-next | 5.65 | 32.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | fused-sign | 5.80 | 32.5 | 0.00 | 0 | 0/20 |
| short-be16-exact | fused-once | 5.47 | 30.9 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 5.93 | 34.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 3.72 | 14.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | direct-index-next | 2.54 | 14.8 | 0.00 | 0 | 0/20 |
| short-digits-exact | fused-sign | 2.66 | 14.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | fused-once | 2.59 | 14.4 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 2.59 | 14.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.25 | 11.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.58 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | fused-sign | 2.50 | 15.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | fused-once | 2.56 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.59 | 15.5 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.34 | 18.5 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | direct-index-next | 4.04 | 23.3 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | fused-sign | 3.85 | 22.3 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | fused-once | 4.32 | 24.5 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 4.04 | 22.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.46 | 20.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-index-next | 3.80 | 21.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | fused-sign | 3.94 | 22.3 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | fused-once | 3.90 | 21.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.85 | 21.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 5.74 | 27.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | direct-index-next | 4.42 | 24.8 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | fused-sign | 4.52 | 25.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | fused-once | 4.66 | 26.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.61 | 26.5 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 11.05 | 56.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | direct-index-next | 7.21 | 40.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | fused-sign | 7.24 | 40.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | fused-once | 6.98 | 39.7 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 6.92 | 39.2 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.13 | 18.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | direct-index-next | 3.77 | 23.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | fused-sign | 3.90 | 23.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | fused-once | 3.92 | 23.8 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.83 | 21.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 6.87 | 32.0 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | direct-index-next | 5.32 | 30.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | fused-sign | 5.57 | 31.9 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | fused-once | 5.95 | 31.7 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 5.54 | 30.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.80 | 58.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-index-next | 7.70 | 44.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | fused-sign | 7.48 | 43.6 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | fused-once | 7.51 | 43.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.47 | 43.1 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 49.78 | 344.6 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-index-next | 65.09 | 436.6 | 0.00 | 0 | 0/20 |
| large-4-exact | fused-sign | 55.92 | 364.7 | 0.00 | 0 | 0/20 |
| large-4-exact | fused-once | 59.35 | 385.2 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 60.99 | 393.1 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 116.28 | 890.8 | 0.00 | 0 | 0/20 |
| large-12-exact | direct-index-next | 178.72 | 1256.8 | 0.00 | 0 | 0/20 |
| large-12-exact | fused-sign | 187.30 | 1323.7 | 0.00 | 0 | 0/20 |
| large-12-exact | fused-once | 191.92 | 1371.9 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 212.72 | 1517.1 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 189.80 | 1471.4 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-index-next | 318.79 | 2298.2 | 0.00 | 0 | 0/20 |
| large-17-exact | fused-sign | 321.85 | 2362.4 | 0.00 | 0 | 0/20 |
| large-17-exact | fused-once | 331.19 | 2424.8 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 373.11 | 2766.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 445.69 | 3441.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-next | 206.16 | 1368.0 | 0.00 | 0 | 0/20 |
| report-Q9-100 | fused-sign | 225.00 | 1497.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | fused-once | 215.11 | 1438.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 223.57 | 1476.7 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 124.70 | 945.7 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 52.76 | 374.3 | 0.00 | 0 | 0/20 |
| report-Q11-100 | fused-sign | 52.28 | 376.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | fused-once | 51.62 | 360.7 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 53.27 | 363.3 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1055.88 | 8167.5 | 4.90 | 0 | 17/20 |
| report-Q14-100 | direct-index-next | 361.24 | 2597.9 | 0.00 | 0 | 0/20 |
| report-Q14-100 | fused-sign | 430.97 | 3131.3 | 0.00 | 0 | 2/20 |
| report-Q14-100 | fused-once | 396.17 | 2883.1 | 0.00 | 0 | 1/20 |
| report-Q14-100 | v47 | 448.55 | 3278.2 | 0.00 | 0 | 2/20 |
| pairs-runs | DuckDB | 21.09 | 140.2 | 0.00 | 0 | 0/20 |
| pairs-runs | direct-index-next | 8.61 | 49.8 | 0.00 | 0 | 0/20 |
| pairs-runs | fused-sign | 8.86 | 53.6 | 0.00 | 0 | 0/20 |
| pairs-runs | fused-once | 8.80 | 51.4 | 0.00 | 0 | 0/20 |
| pairs-runs | v47 | 9.98 | 59.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 32.35 | 231.1 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index-next | 23.88 | 151.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | fused-sign | 23.05 | 140.7 | 0.00 | 0 | 0/20 |
| pairs-shuffled | fused-once | 21.78 | 130.8 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 25.01 | 140.0 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 42.85 | 285.4 | 0.00 | 0 | 0/20 |
| self-many-group | direct-index-next | 47.86 | 328.3 | 0.00 | 0 | 0/20 |
| self-many-group | fused-sign | 47.52 | 327.7 | 0.00 | 0 | 0/20 |
| self-many-group | fused-once | 46.64 | 326.4 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 45.38 | 314.5 | 0.00 | 0 | 0/20 |

[fused48-a](fused48-a-stats.csv)
