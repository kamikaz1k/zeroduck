### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 63.07 | 243.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-index-next | 28.69 | 142.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | lend-fixed | 27.49 | 127.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | direct-lend | 28.10 | 132.2 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 28.09 | 128.6 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 34.55 | 137.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-index-next | 12.98 | 58.1 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | lend-fixed | 13.13 | 57.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | direct-lend | 12.69 | 57.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 12.93 | 58.1 | 0.00 | 0 | 0/20 |
| Q5 distinct users | DuckDB | 323.15 | 2478.7 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-index-next | 114.98 | 787.3 | 0.00 | 0 | 0/20 |
| Q5 distinct users | lend-fixed | 114.26 | 776.9 | 0.00 | 0 | 0/20 |
| Q5 distinct users | direct-lend | 110.64 | 750.2 | 0.00 | 0 | 0/20 |
| Q5 distinct users | v47 | 104.83 | 717.1 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 429.35 | 3252.7 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-index-next | 254.17 | 1876.0 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | lend-fixed | 247.59 | 1795.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | direct-lend | 249.80 | 1812.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 252.36 | 1866.2 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 476.17 | 3648.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-index-next | 268.14 | 1969.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | lend-fixed | 304.87 | 2224.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | direct-lend | 291.23 | 2130.9 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 292.71 | 2166.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | DuckDB | 469.92 | 3636.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-index-next | 225.54 | 1495.7 | 0.00 | 0 | 0/20 |
| report-Q9-100 | lend-fixed | 235.60 | 1575.6 | 0.00 | 0 | 0/20 |
| report-Q9-100 | direct-lend | 201.52 | 1354.9 | 0.00 | 0 | 0/20 |
| report-Q9-100 | v47 | 250.06 | 1684.7 | 0.00 | 0 | 0/20 |
| report-Q11-100 | DuckDB | 133.21 | 1005.8 | 0.00 | 0 | 1/20 |
| report-Q11-100 | direct-index-next | 53.27 | 382.9 | 0.00 | 0 | 0/20 |
| report-Q11-100 | lend-fixed | 52.67 | 378.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | direct-lend | 51.65 | 373.4 | 0.00 | 0 | 0/20 |
| report-Q11-100 | v47 | 53.22 | 382.9 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1012.46 | 7610.8 | 3.83 | 0 | 16/20 |
| report-Q14-100 | direct-index-next | 391.07 | 2772.9 | 0.00 | 0 | 5/20 |
| report-Q14-100 | lend-fixed | 442.57 | 3192.9 | 0.00 | 0 | 7/20 |
| report-Q14-100 | direct-lend | 391.23 | 2846.9 | 0.00 | 0 | 3/20 |
| report-Q14-100 | v47 | 488.18 | 3545.4 | 0.00 | 0 | 3/20 |
| report-Q15-100 | DuckDB | 642.00 | 4942.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | direct-index-next | 367.05 | 2660.7 | 0.00 | 0 | 1/20 |
| report-Q15-100 | lend-fixed | 379.28 | 2740.3 | 0.00 | 0 | 1/20 |
| report-Q15-100 | direct-lend | 352.36 | 2570.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 367.87 | 2706.3 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 38.56 | 242.7 | 0.00 | 0 | 0/20 |
| phrases8 | direct-index-next | 30.06 | 156.3 | 0.00 | 0 | 0/20 |
| phrases8 | lend-fixed | 25.79 | 155.2 | 0.00 | 0 | 0/20 |
| phrases8 | direct-lend | 25.73 | 155.3 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 29.06 | 153.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 165.23 | 1125.1 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-index-next | 114.60 | 718.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | lend-fixed | 110.72 | 720.6 | 0.00 | 0 | 0/20 |
| exact-URL-8 | direct-lend | 110.03 | 764.9 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 112.07 | 669.0 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 194.63 | 1301.2 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-index-next | 134.32 | 834.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | lend-fixed | 112.30 | 768.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | direct-lend | 113.48 | 756.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 128.42 | 777.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 165.90 | 1135.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-index-next | 120.18 | 724.0 | 0.00 | 0 | 1/20 |
| exact-Referer-8 | lend-fixed | 111.50 | 736.3 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | direct-lend | 108.54 | 738.6 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 113.03 | 657.0 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | DuckDB | 5.50 | 24.4 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-index-next | 1.33 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | lend-fixed | 1.36 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | direct-lend | 1.33 | 5.5 | 0.00 | 0 | 0/20 |
| exact-MobilePhoneModel-8 | v47 | 1.29 | 5.4 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | DuckDB | 38.59 | 235.1 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-index-next | 31.47 | 165.5 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | lend-fixed | 26.27 | 164.3 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | direct-lend | 27.20 | 161.7 | 0.00 | 0 | 0/20 |
| exact-SearchPhrase-8 | v47 | 28.89 | 154.3 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 40.03 | 265.2 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-index-next | 33.82 | 228.3 | 0.00 | 0 | 0/20 |
| self-many-exact | lend-fixed | 29.82 | 200.6 | 0.00 | 0 | 0/20 |
| self-many-exact | direct-lend | 31.60 | 214.9 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 29.76 | 200.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | DuckDB | 17.20 | 110.5 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-index-next | 9.37 | 60.9 | 0.00 | 0 | 0/20 |
| self-hot-exact | lend-fixed | 8.71 | 54.8 | 0.00 | 0 | 0/20 |
| self-hot-exact | direct-lend | 9.39 | 60.0 | 0.00 | 0 | 0/20 |
| self-hot-exact | v47 | 8.71 | 54.6 | 0.00 | 0 | 0/20 |
| self-spread-exact | DuckDB | 19.96 | 121.1 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-index-next | 10.56 | 67.3 | 0.00 | 0 | 0/20 |
| self-spread-exact | lend-fixed | 9.52 | 57.1 | 0.00 | 0 | 0/20 |
| self-spread-exact | direct-lend | 10.42 | 65.1 | 0.00 | 0 | 0/20 |
| self-spread-exact | v47 | 9.23 | 62.0 | 0.00 | 0 | 0/20 |
| self-dict-exact | DuckDB | 5.21 | 25.6 | 0.00 | 0 | 0/20 |
| self-dict-exact | direct-index-next | 2.26 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | lend-fixed | 2.21 | 12.5 | 0.00 | 0 | 0/20 |
| self-dict-exact | direct-lend | 2.39 | 12.8 | 0.00 | 0 | 0/20 |
| self-dict-exact | v47 | 2.28 | 12.7 | 0.00 | 0 | 0/20 |
| short-variable-exact | DuckDB | 5.80 | 24.0 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-index-next | 6.14 | 31.3 | 0.00 | 0 | 0/20 |
| short-variable-exact | lend-fixed | 5.25 | 30.2 | 0.00 | 0 | 0/20 |
| short-variable-exact | direct-lend | 4.99 | 27.8 | 0.00 | 0 | 0/20 |
| short-variable-exact | v47 | 4.94 | 28.5 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.34 | 11.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-index-next | 2.86 | 16.1 | 0.00 | 0 | 0/20 |
| short-collisions-exact | lend-fixed | 2.66 | 15.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | direct-lend | 3.28 | 16.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.09 | 16.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | DuckDB | 5.08 | 23.3 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-index-next | 4.61 | 24.0 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | lend-fixed | 4.22 | 22.7 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | direct-lend | 4.28 | 22.2 | 0.00 | 0 | 0/20 |
| equal-none-border-exact | v47 | 4.05 | 22.3 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | DuckDB | 14.46 | 71.4 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-index-next | 10.05 | 59.8 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | lend-fixed | 10.51 | 66.9 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | direct-lend | 10.02 | 60.5 | 0.00 | 0 | 0/20 |
| equal-snappy-longer-exact | v47 | 10.01 | 56.8 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 42.43 | 303.9 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-index-next | 56.87 | 372.7 | 0.00 | 0 | 0/20 |
| large-4-exact | lend-fixed | 55.72 | 362.1 | 0.00 | 0 | 0/20 |
| large-4-exact | direct-lend | 54.03 | 353.3 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 56.52 | 373.0 | 0.00 | 0 | 0/20 |
| large-17-exact | DuckDB | 205.79 | 1573.9 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-index-next | 324.86 | 2350.6 | 0.00 | 0 | 0/20 |
| large-17-exact | lend-fixed | 354.63 | 2605.0 | 0.00 | 0 | 0/20 |
| large-17-exact | direct-lend | 329.37 | 2398.8 | 0.00 | 0 | 0/20 |
| large-17-exact | v47 | 366.87 | 2726.6 | 0.00 | 0 | 0/20 |
| pairs-shuffled | DuckDB | 31.24 | 215.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-index-next | 20.31 | 122.9 | 0.00 | 0 | 0/20 |
| pairs-shuffled | lend-fixed | 22.64 | 133.4 | 0.00 | 0 | 0/20 |
| pairs-shuffled | direct-lend | 19.74 | 117.5 | 0.00 | 0 | 0/20 |
| pairs-shuffled | v47 | 22.55 | 133.7 | 0.00 | 0 | 0/20 |
| pairs-taxi | DuckDB | 95.37 | 720.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-index-next | 163.75 | 1038.5 | 0.00 | 0 | 0/20 |
| pairs-taxi | lend-fixed | 174.06 | 1092.0 | 0.00 | 0 | 0/20 |
| pairs-taxi | direct-lend | 160.02 | 1007.9 | 0.00 | 0 | 0/20 |
| pairs-taxi | v47 | 170.75 | 1071.7 | 0.00 | 0 | 0/20 |

[blendhelper48-a](blendhelper48-a-stats.csv)
