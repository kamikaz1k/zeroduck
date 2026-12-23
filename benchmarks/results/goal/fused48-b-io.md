### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.14 | 217.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | fused-once | 25.98 | 118.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | fused-sign | 26.52 | 118.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 26.36 | 117.5 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 26.29 | 118.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 33.66 | 138.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | fused-once | 12.90 | 58.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | fused-sign | 12.93 | 57.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 13.16 | 57.8 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.14 | 57.5 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 356.80 | 2762.4 | 0.00 | 0 | 0/20 |
| Q5 distinct users | fused-once | 110.95 | 761.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | fused-sign | 129.12 | 894.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 123.11 | 833.6 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 115.69 | 798.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 427.47 | 3293.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | fused-once | 229.73 | 1664.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | fused-sign | 252.55 | 1873.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 235.62 | 1731.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 247.57 | 1818.4 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 504.66 | 3893.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | fused-once | 294.06 | 2127.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | fused-sign | 293.13 | 2104.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 332.48 | 2475.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 277.78 | 1995.9 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 45.82 | 303.8 | 0.00 | 0 | 0/20 |
| self-many-group | fused-once | 50.20 | 338.0 | 0.00 | 0 | 0/20 |
| self-many-group | fused-sign | 51.18 | 351.1 | 0.00 | 0 | 0/20 |
| self-many-group | direct-index-next | 50.90 | 347.8 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 48.55 | 330.6 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 34.58 | 244.0 | 0.00 | 0 | 0/20 |
| pairs-shuffled | fused-once | 20.10 | 121.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | fused-sign | 21.91 | 134.8 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index-next | 21.07 | 123.0 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 22.41 | 132.3 | 0.00 | 0 | 0/20 |
| pairs-runs | DuckDB | 17.40 | 113.0 | 0.00 | 0 | 0/20 |
| pairs-runs | fused-once | 7.95 | 45.3 | 0.00 | 0 | 0/20 |
| pairs-runs | fused-sign | 7.54 | 41.9 | 0.00 | 0 | 0/20 |
| pairs-runs | direct-index-next | 7.60 | 42.5 | 0.00 | 0 | 0/20 |
| pairs-runs | v47 | 7.99 | 44.5 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 895.75 | 6916.4 | 2.70 | 0 | 15/20 |
| report-Q14-100 | fused-once | 373.57 | 2699.7 | 0.00 | 0 | 0/20 |
| report-Q14-100 | fused-sign | 388.32 | 2733.6 | 0.00 | 0 | 0/20 |
| report-Q14-100 | direct-index-next | 372.70 | 2669.0 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 396.64 | 2871.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 123.30 | 911.4 | 0.00 | 0 | 1/20 |
| report-Q11-100 | fused-once | 50.78 | 362.2 | 0.00 | 0 | 0/20 |
| report-Q11-100 | fused-sign | 52.06 | 363.8 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-index-next | 52.61 | 378.5 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 55.14 | 393.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 490.44 | 3728.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | fused-once | 214.73 | 1427.3 | 0.00 | 0 | 0/20 |
| report-Q9-100 | fused-sign | 214.60 | 1391.2 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-next | 206.89 | 1366.8 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 222.06 | 1485.0 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 196.06 | 1509.4 | 0.00 | 0 | 0/20 |
| large-17-exact | fused-once | 363.65 | 2589.9 | 0.00 | 0 | 0/20 |
| large-17-exact | fused-sign | 323.57 | 2328.2 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-index-next | 321.20 | 2305.9 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 384.75 | 2815.1 | 0.00 | 0 | 0/20 |
| large-12-exact | DuckDB | 143.80 | 1082.4 | 0.00 | 0 | 0/20 |
| large-12-exact | fused-once | 205.02 | 1456.1 | 0.00 | 0 | 0/20 |
| large-12-exact | fused-sign | 224.74 | 1604.6 | 0.00 | 0 | 0/20 |
| large-12-exact | direct-index-next | 208.87 | 1463.7 | 0.00 | 0 | 0/20 |
| large-12-exact | v47 | 253.66 | 1788.5 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 41.84 | 289.9 | 0.00 | 0 | 0/20 |
| large-4-exact | fused-once | 51.50 | 337.7 | 0.00 | 0 | 0/20 |
| large-4-exact | fused-sign | 51.77 | 344.0 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-index-next | 55.48 | 356.2 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 52.92 | 346.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 10.82 | 58.2 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | fused-once | 7.28 | 43.0 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | fused-sign | 7.33 | 43.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-index-next | 7.37 | 42.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 7.49 | 43.2 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | DuckDB | 5.77 | 27.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | fused-once | 4.66 | 27.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | fused-sign | 4.57 | 25.8 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | direct-index-next | 4.77 | 26.6 | 0.00 | 0 | 0/20 |
| equal-snappy-medium-exact | v47 | 4.53 | 26.3 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | DuckDB | 4.25 | 18.4 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | fused-once | 3.81 | 23.1 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | fused-sign | 3.89 | 23.2 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | direct-index-next | 3.97 | 23.7 | 0.00 | 0 | 0/20 |
| equal-snappy-small-exact | v47 | 3.81 | 23.4 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | DuckDB | 10.17 | 55.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | fused-once | 7.07 | 39.8 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | fused-sign | 7.08 | 39.3 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | direct-index-next | 6.94 | 38.0 | 0.00 | 0 | 0/20 |
| equal-none-longer-exact | v47 | 6.91 | 39.1 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | DuckDB | 5.74 | 27.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | fused-once | 4.89 | 27.0 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | fused-sign | 4.75 | 26.9 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | direct-index-next | 4.75 | 26.8 | 0.00 | 0 | 0/20 |
| equal-none-medium-exact | v47 | 4.78 | 26.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 4.46 | 19.9 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | fused-once | 3.76 | 20.8 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | fused-sign | 3.69 | 20.4 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-index-next | 3.89 | 22.1 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 3.67 | 20.4 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | DuckDB | 4.33 | 18.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | fused-once | 3.82 | 20.8 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | fused-sign | 3.84 | 20.4 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | direct-index-next | 3.90 | 20.6 | 0.00 | 0 | 0/20 |
| equal-none-small-exact | v47 | 3.94 | 21.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 2.99 | 10.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | fused-once | 2.69 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | fused-sign | 2.51 | 15.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.53 | 15.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 2.50 | 15.5 | 0.00 | 0 | 0/20 |
| short-digits-exact | DuckDB | 3.90 | 15.2 | 0.00 | 0 | 0/20 |
| short-digits-exact | fused-once | 2.68 | 14.7 | 0.00 | 0 | 0/20 |
| short-digits-exact | fused-sign | 2.70 | 15.3 | 0.00 | 0 | 0/20 |
| short-digits-exact | direct-index-next | 2.69 | 14.6 | 0.00 | 0 | 0/20 |
| short-digits-exact | v47 | 3.01 | 15.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | DuckDB | 4.50 | 18.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | fused-once | 5.00 | 29.9 | 0.00 | 0 | 0/20 |
| short-be16-exact | fused-sign | 4.97 | 30.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | direct-index-next | 5.20 | 30.1 | 0.00 | 0 | 0/20 |
| short-be16-exact | v47 | 5.04 | 30.4 | 0.00 | 0 | 0/20 |
| short-le3-exact | DuckDB | 3.67 | 14.7 | 0.00 | 0 | 0/20 |
| short-le3-exact | fused-once | 1.60 | 7.7 | 0.00 | 0 | 0/20 |
| short-le3-exact | fused-sign | 1.61 | 8.0 | 0.00 | 0 | 0/20 |
| short-le3-exact | direct-index-next | 1.61 | 7.7 | 0.00 | 0 | 0/20 |
| short-le3-exact | v47 | 1.58 | 7.6 | 0.00 | 0 | 0/20 |
| short-be2-exact | DuckDB | 3.69 | 14.6 | 0.00 | 0 | 0/20 |
| short-be2-exact | fused-once | 1.52 | 7.4 | 0.00 | 0 | 0/20 |
| short-be2-exact | fused-sign | 1.54 | 7.5 | 0.00 | 0 | 0/20 |
| short-be2-exact | direct-index-next | 1.55 | 7.5 | 0.00 | 0 | 0/20 |
| short-be2-exact | v47 | 1.53 | 7.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 4.97 | 20.0 | 0.00 | 0 | 0/20 |
| short-variable-exact | fused-once | 4.12 | 22.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | fused-sign | 4.17 | 24.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-index-next | 4.11 | 22.9 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.13 | 23.4 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 19.05 | 125.1 | 0.00 | 0 | 0/20 |
| self-spread-exact | fused-once | 9.88 | 61.9 | 0.00 | 0 | 0/20 |
| self-spread-exact | fused-sign | 9.52 | 61.5 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-index-next | 9.57 | 60.8 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 8.73 | 55.8 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 4.96 | 25.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | fused-once | 2.17 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | fused-sign | 2.20 | 12.3 | 0.00 | 0 | 0/20 |
| self-dict-exact | direct-index-next | 2.19 | 12.4 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.24 | 12.5 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 40.52 | 272.2 | 0.00 | 0 | 0/20 |
| self-many-exact | fused-once | 32.28 | 222.7 | 0.00 | 0 | 0/20 |
| self-many-exact | fused-sign | 32.67 | 227.3 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-index-next | 33.24 | 228.0 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 33.07 | 231.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 20.57 | 131.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | fused-once | 10.69 | 68.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | fused-sign | 10.33 | 66.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-index-next | 10.66 | 70.9 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 9.35 | 59.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.73 | 25.3 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | fused-once | 1.36 | 5.6 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | fused-sign | 1.37 | 5.6 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.34 | 5.6 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.37 | 5.6 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 162.79 | 1124.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | fused-once | 114.61 | 689.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | fused-sign | 113.76 | 714.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-index-next | 121.08 | 757.0 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 117.63 | 689.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 158.50 | 1082.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | fused-once | 109.60 | 677.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | fused-sign | 111.61 | 684.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-index-next | 121.55 | 739.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 116.75 | 730.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 190.63 | 1278.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | fused-once | 131.97 | 775.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | fused-sign | 123.64 | 786.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-index-next | 129.98 | 799.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 124.08 | 767.0 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 41.29 | 259.0 | 0.00 | 0 | 0/20 |
| top8 | fused-once | 33.13 | 168.1 | 0.00 | 0 | 0/20 |
| top8 | fused-sign | 34.69 | 179.1 | 0.00 | 0 | 0/20 |
| top8 | direct-index-next | 33.36 | 162.5 | 0.00 | 0 | 0/20 |
| top8 | v47 | 32.33 | 163.4 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 41.58 | 266.2 | 0.00 | 0 | 0/20 |
| phrases8 | fused-once | 27.72 | 148.6 | 0.00 | 0 | 0/20 |
| phrases8 | fused-sign | 29.62 | 170.7 | 0.00 | 0 | 0/20 |
| phrases8 | direct-index-next | 30.91 | 166.4 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.75 | 173.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 705.62 | 5408.4 | 0.00 | 0 | 0/20 |
| report-Q15-100 | fused-once | 387.92 | 2878.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | fused-sign | 351.21 | 2577.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 372.28 | 2768.6 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 381.50 | 2777.0 | 0.00 | 0 | 0/20 |

[fused48-b](fused48-b-stats.csv)
