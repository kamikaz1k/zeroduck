### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.18 | 220.6 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | direct-index-next | 26.22 | 118.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | fused-sign | 26.41 | 119.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | fused-once | 26.11 | 119.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 26.27 | 118.8 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 34.59 | 144.1 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | direct-index-next | 13.38 | 60.9 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | fused-sign | 13.13 | 59.1 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | fused-once | 13.38 | 59.0 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 13.45 | 60.4 | 0.00 | 0 | 0/40 |
| Q5 distinct users | DuckDB | 346.89 | 2673.2 | 0.00 | 0 | 0/40 |
| Q5 distinct users | direct-index-next | 119.42 | 827.0 | 0.00 | 0 | 0/40 |
| Q5 distinct users | fused-sign | 117.43 | 811.3 | 0.00 | 0 | 0/40 |
| Q5 distinct users | fused-once | 111.17 | 763.2 | 0.00 | 0 | 0/40 |
| Q5 distinct users | v47 | 117.45 | 800.4 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 427.47 | 3293.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | direct-index-next | 241.66 | 1745.1 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | fused-sign | 243.58 | 1790.9 | 0.00 | 0 | 1/40 |
| Q6 distinct phrases | fused-once | 236.03 | 1747.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 249.31 | 1834.1 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 487.66 | 3764.4 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | direct-index-next | 274.08 | 2029.7 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | fused-sign | 293.13 | 2104.6 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | fused-once | 264.01 | 1882.3 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 283.36 | 2050.9 | 0.00 | 0 | 2/40 |
| report-Q15-100 | DuckDB | 615.88 | 4726.1 | 0.00 | 0 | 0/40 |
| report-Q15-100 | direct-index-next | 352.35 | 2585.7 | 0.00 | 0 | 0/40 |
| report-Q15-100 | fused-sign | 366.46 | 2702.0 | 0.00 | 0 | 0/40 |
| report-Q15-100 | fused-once | 362.51 | 2606.0 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 373.46 | 2714.0 | 0.00 | 0 | 0/40 |
| phrases8 | DuckDB | 37.25 | 235.6 | 0.00 | 0 | 0/40 |
| phrases8 | direct-index-next | 29.42 | 156.1 | 0.00 | 0 | 0/40 |
| phrases8 | fused-sign | 27.76 | 149.1 | 0.00 | 0 | 0/40 |
| phrases8 | fused-once | 27.67 | 146.9 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 28.56 | 151.9 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 41.60 | 259.0 | 0.00 | 0 | 0/40 |
| top8 | direct-index-next | 32.88 | 162.2 | 0.00 | 0 | 0/40 |
| top8 | fused-sign | 33.57 | 167.4 | 0.00 | 0 | 0/40 |
| top8 | fused-once | 33.41 | 165.9 | 0.00 | 0 | 0/40 |
| top8 | v47 | 32.88 | 160.6 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 196.43 | 1309.3 | 0.00 | 0 | 0/40 |
| exact-Title-8 | direct-index-next | 134.58 | 812.1 | 0.00 | 0 | 0/40 |
| exact-Title-8 | fused-sign | 129.42 | 806.3 | 0.00 | 0 | 0/40 |
| exact-Title-8 | fused-once | 134.95 | 806.3 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 126.65 | 770.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 155.76 | 1065.6 | 0.00 | 0 | 0/40 |
| exact-URL-8 | direct-index-next | 116.80 | 705.5 | 0.00 | 0 | 0/40 |
| exact-URL-8 | fused-sign | 107.99 | 676.4 | 0.00 | 0 | 0/40 |
| exact-URL-8 | fused-once | 110.37 | 659.6 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 116.92 | 700.6 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 166.74 | 1132.9 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | direct-index-next | 118.54 | 696.6 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | fused-sign | 119.77 | 722.8 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | fused-once | 116.13 | 699.9 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 118.07 | 689.6 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | DuckDB | 6.03 | 26.2 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.47 | 5.8 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | fused-sign | 1.45 | 5.8 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | fused-once | 1.46 | 5.8 | 0.00 | 0 | 0/40 |
| exact-MobilePhoneModel-8 | v47 | 1.43 | 5.6 | 0.00 | 0 | 0/40 |
| self-hot-exact | DuckDB | 20.31 | 130.2 | 0.00 | 0 | 0/40 |
| self-hot-exact | direct-index-next | 10.21 | 65.5 | 0.00 | 0 | 0/40 |
| self-hot-exact | fused-sign | 10.26 | 65.5 | 0.00 | 0 | 0/40 |
| self-hot-exact | fused-once | 10.02 | 65.1 | 0.00 | 0 | 0/40 |
| self-hot-exact | v47 | 9.25 | 58.8 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 41.34 | 283.5 | 0.00 | 0 | 0/40 |
| self-many-exact | direct-index-next | 32.47 | 224.6 | 0.00 | 0 | 0/40 |
| self-many-exact | fused-sign | 32.89 | 227.3 | 0.00 | 0 | 0/40 |
| self-many-exact | fused-once | 31.42 | 214.8 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 32.40 | 220.1 | 0.00 | 0 | 0/40 |
| self-dict-exact | DuckDB | 5.44 | 27.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | direct-index-next | 2.30 | 13.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | fused-sign | 2.62 | 13.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | fused-once | 2.56 | 13.0 | 0.00 | 0 | 0/40 |
| self-dict-exact | v47 | 2.48 | 13.4 | 0.00 | 0 | 0/40 |
| self-spread-exact | DuckDB | 18.83 | 120.2 | 0.00 | 0 | 0/40 |
| self-spread-exact | direct-index-next | 9.92 | 61.8 | 0.00 | 0 | 0/40 |
| self-spread-exact | fused-sign | 9.55 | 62.2 | 0.00 | 0 | 0/40 |
| self-spread-exact | fused-once | 9.96 | 63.8 | 0.00 | 0 | 0/40 |
| self-spread-exact | v47 | 8.75 | 55.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | DuckDB | 4.67 | 19.6 | 0.00 | 0 | 0/40 |
| short-variable-exact | direct-index-next | 4.01 | 22.7 | 0.00 | 0 | 0/40 |
| short-variable-exact | fused-sign | 4.05 | 22.9 | 0.00 | 0 | 0/40 |
| short-variable-exact | fused-once | 3.79 | 22.1 | 0.00 | 0 | 0/40 |
| short-variable-exact | v47 | 3.98 | 22.4 | 0.00 | 0 | 0/40 |
| short-be2-exact | DuckDB | 3.76 | 14.7 | 0.00 | 0 | 0/40 |
| short-be2-exact | direct-index-next | 1.58 | 7.6 | 0.00 | 0 | 0/40 |
| short-be2-exact | fused-sign | 1.56 | 7.5 | 0.00 | 0 | 0/40 |
| short-be2-exact | fused-once | 1.55 | 7.5 | 0.00 | 0 | 0/40 |
| short-be2-exact | v47 | 1.56 | 7.4 | 0.00 | 0 | 0/40 |
| short-le3-exact | DuckDB | 4.26 | 17.2 | 0.00 | 0 | 0/40 |
| short-le3-exact | direct-index-next | 1.94 | 8.7 | 0.00 | 0 | 0/40 |
| short-le3-exact | fused-sign | 1.90 | 8.5 | 0.00 | 0 | 0/40 |
| short-le3-exact | fused-once | 1.92 | 8.7 | 0.00 | 0 | 0/40 |
| short-le3-exact | v47 | 1.83 | 8.5 | 0.00 | 0 | 0/40 |
| short-be16-exact | DuckDB | 4.83 | 19.8 | 0.00 | 0 | 0/40 |
| short-be16-exact | direct-index-next | 5.43 | 30.8 | 0.00 | 0 | 0/40 |
| short-be16-exact | fused-sign | 5.20 | 30.3 | 0.00 | 0 | 0/40 |
| short-be16-exact | fused-once | 5.28 | 30.4 | 0.00 | 0 | 0/40 |
| short-be16-exact | v47 | 5.59 | 31.2 | 0.00 | 0 | 0/40 |
| short-digits-exact | DuckDB | 3.74 | 14.9 | 0.00 | 0 | 0/40 |
| short-digits-exact | direct-index-next | 2.59 | 14.8 | 0.00 | 0 | 0/40 |
| short-digits-exact | fused-sign | 2.70 | 14.9 | 0.00 | 0 | 0/40 |
| short-digits-exact | fused-once | 2.62 | 14.7 | 0.00 | 0 | 0/40 |
| short-digits-exact | v47 | 2.68 | 14.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 3.20 | 11.1 | 0.00 | 0 | 0/40 |
| short-collisions-exact | direct-index-next | 2.57 | 15.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | fused-sign | 2.51 | 15.5 | 0.00 | 0 | 0/40 |
| short-collisions-exact | fused-once | 2.58 | 15.7 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 2.59 | 15.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | DuckDB | 4.34 | 18.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | direct-index-next | 3.98 | 22.5 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | fused-sign | 3.85 | 21.6 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | fused-once | 4.09 | 22.2 | 0.00 | 0 | 0/40 |
| equal-none-small-exact | v47 | 3.97 | 21.8 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | DuckDB | 4.46 | 20.3 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | direct-index-next | 3.86 | 21.5 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | fused-sign | 3.82 | 20.9 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | fused-once | 3.78 | 21.0 | 0.00 | 0 | 0/40 |
| equal-none-border-exact | v47 | 3.81 | 20.7 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | DuckDB | 5.74 | 27.9 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | direct-index-next | 4.66 | 26.3 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | fused-sign | 4.65 | 26.3 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | fused-once | 4.67 | 26.6 | 0.00 | 0 | 0/40 |
| equal-none-medium-exact | v47 | 4.64 | 26.4 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | DuckDB | 10.47 | 55.9 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | direct-index-next | 7.01 | 39.9 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | fused-sign | 7.13 | 39.8 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | fused-once | 7.04 | 39.7 | 0.00 | 0 | 0/40 |
| equal-none-longer-exact | v47 | 6.92 | 39.2 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | DuckDB | 4.16 | 18.3 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | direct-index-next | 3.92 | 23.5 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | fused-sign | 3.90 | 23.3 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | fused-once | 3.88 | 23.5 | 0.00 | 0 | 0/40 |
| equal-snappy-small-exact | v47 | 3.81 | 22.6 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | DuckDB | 5.95 | 29.3 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | direct-index-next | 4.88 | 28.2 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | fused-sign | 4.90 | 27.7 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | fused-once | 5.25 | 30.1 | 0.00 | 0 | 0/40 |
| equal-snappy-medium-exact | v47 | 4.87 | 27.8 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | DuckDB | 10.80 | 58.4 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | direct-index-next | 7.54 | 44.0 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | fused-sign | 7.41 | 43.6 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | fused-once | 7.37 | 43.0 | 0.00 | 0 | 0/40 |
| equal-snappy-longer-exact | v47 | 7.47 | 43.1 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 44.61 | 312.2 | 0.00 | 0 | 0/40 |
| large-4-exact | direct-index-next | 58.81 | 391.8 | 0.00 | 0 | 0/40 |
| large-4-exact | fused-sign | 54.40 | 352.2 | 0.00 | 0 | 0/40 |
| large-4-exact | fused-once | 55.33 | 364.3 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 56.62 | 365.4 | 0.00 | 0 | 0/40 |
| large-12-exact | DuckDB | 124.61 | 939.3 | 0.00 | 0 | 0/40 |
| large-12-exact | direct-index-next | 186.34 | 1312.4 | 0.00 | 0 | 0/40 |
| large-12-exact | fused-sign | 208.79 | 1446.5 | 0.00 | 0 | 0/40 |
| large-12-exact | fused-once | 198.04 | 1409.1 | 0.00 | 0 | 0/40 |
| large-12-exact | v47 | 234.79 | 1669.9 | 0.00 | 0 | 0/40 |
| large-17-exact | DuckDB | 192.93 | 1483.7 | 0.00 | 0 | 0/40 |
| large-17-exact | direct-index-next | 320.29 | 2301.1 | 0.00 | 0 | 0/40 |
| large-17-exact | fused-sign | 323.57 | 2348.6 | 0.00 | 0 | 0/40 |
| large-17-exact | fused-once | 333.90 | 2450.3 | 0.00 | 0 | 0/40 |
| large-17-exact | v47 | 379.29 | 2777.5 | 0.00 | 0 | 0/40 |
| report-Q9-100 | DuckDB | 477.86 | 3680.5 | 0.00 | 0 | 0/40 |
| report-Q9-100 | direct-index-next | 206.16 | 1368.0 | 0.00 | 0 | 0/40 |
| report-Q9-100 | fused-sign | 221.03 | 1482.2 | 0.00 | 0 | 0/40 |
| report-Q9-100 | fused-once | 214.73 | 1438.7 | 0.00 | 0 | 0/40 |
| report-Q9-100 | v47 | 222.90 | 1481.5 | 0.00 | 0 | 0/40 |
| report-Q11-100 | DuckDB | 123.34 | 926.5 | 0.00 | 0 | 1/40 |
| report-Q11-100 | direct-index-next | 52.72 | 377.8 | 0.00 | 0 | 0/40 |
| report-Q11-100 | fused-sign | 52.28 | 369.5 | 0.00 | 0 | 0/40 |
| report-Q11-100 | fused-once | 50.95 | 362.2 | 0.00 | 0 | 0/40 |
| report-Q11-100 | v47 | 54.52 | 376.6 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 963.42 | 7466.9 | 4.01 | 0 | 32/40 |
| report-Q14-100 | direct-index-next | 367.40 | 2639.8 | 0.00 | 0 | 0/40 |
| report-Q14-100 | fused-sign | 425.54 | 3072.5 | 0.00 | 0 | 2/40 |
| report-Q14-100 | fused-once | 383.84 | 2747.7 | 0.00 | 0 | 1/40 |
| report-Q14-100 | v47 | 435.93 | 3112.4 | 0.00 | 0 | 2/40 |
| pairs-runs | DuckDB | 18.88 | 122.2 | 0.00 | 0 | 0/40 |
| pairs-runs | direct-index-next | 7.72 | 44.8 | 0.00 | 0 | 0/40 |
| pairs-runs | fused-sign | 7.65 | 43.8 | 0.00 | 0 | 0/40 |
| pairs-runs | fused-once | 8.03 | 46.8 | 0.00 | 0 | 0/40 |
| pairs-runs | v47 | 8.58 | 46.9 | 0.00 | 0 | 0/40 |
| pairs-shuffled | DuckDB | 33.20 | 236.4 | 0.00 | 0 | 0/40 |
| pairs-shuffled | direct-index-next | 22.28 | 129.4 | 0.00 | 0 | 0/40 |
| pairs-shuffled | fused-sign | 22.20 | 137.8 | 0.00 | 0 | 0/40 |
| pairs-shuffled | fused-once | 20.97 | 125.9 | 0.00 | 0 | 0/40 |
| pairs-shuffled | v47 | 24.14 | 139.2 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 44.35 | 290.9 | 0.00 | 0 | 0/40 |
| self-many-group | direct-index-next | 49.94 | 337.8 | 0.00 | 0 | 0/40 |
| self-many-group | fused-sign | 50.50 | 339.5 | 0.00 | 0 | 0/40 |
| self-many-group | fused-once | 48.70 | 328.7 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 46.61 | 317.1 | 0.00 | 0 | 0/40 |

[fused48-a](fused48-a-stats.csv) · [fused48-b](fused48-b-stats.csv)
