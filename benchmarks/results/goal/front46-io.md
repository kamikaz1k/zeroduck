### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 55.43 | 209.3 | 0.00 | 0 | 0/7 |
| Q37 URL ranking | probe-two | 26.46 | 125.6 | 0.00 | 0 | 0/7 |
| Q37 URL ranking | probe-three | 25.79 | 121.1 | 0.00 | 0 | 0/7 |
| Q37 URL ranking | probe-four | 26.18 | 119.6 | 0.00 | 0 | 0/7 |
| Q37 URL ranking | queue-8 | 25.56 | 116.5 | 0.00 | 0 | 0/7 |
| Q37 URL ranking | queue-32 | 25.16 | 120.2 | 0.00 | 0 | 0/7 |
| Q37 URL ranking | v45 | 25.41 | 115.1 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | DuckDB | 34.35 | 135.2 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | probe-two | 12.29 | 56.0 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | probe-three | 12.16 | 55.6 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | probe-four | 12.38 | 54.6 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | queue-8 | 12.46 | 55.5 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | queue-32 | 12.39 | 56.9 | 0.00 | 0 | 0/7 |
| Q38 Title ranking | v45 | 12.34 | 55.3 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | DuckDB | 435.85 | 3376.3 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | probe-two | 248.86 | 1739.6 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | probe-three | 283.66 | 2025.3 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | probe-four | 251.03 | 1763.4 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | queue-8 | 261.99 | 1847.9 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | queue-32 | 263.26 | 1852.3 | 0.00 | 0 | 0/7 |
| Q6 distinct phrases | v45 | 268.16 | 1895.1 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | DuckDB | 499.62 | 3697.2 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | probe-two | 361.96 | 2358.6 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | probe-three | 296.39 | 1921.9 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | probe-four | 284.73 | 1806.0 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | queue-8 | 323.07 | 2127.0 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | queue-32 | 369.71 | 2437.8 | 0.00 | 0 | 0/7 |
| Q13 phrase ranking | v45 | 360.79 | 2374.0 | 0.00 | 0 | 0/7 |
| exact-URL-8 | DuckDB | 149.36 | 1020.4 | 0.00 | 0 | 0/7 |
| exact-URL-8 | probe-two | 138.79 | 758.9 | 0.00 | 0 | 0/7 |
| exact-URL-8 | probe-three | 126.69 | 740.4 | 0.00 | 0 | 0/7 |
| exact-URL-8 | probe-four | 133.57 | 767.0 | 0.00 | 0 | 0/7 |
| exact-URL-8 | queue-8 | 149.70 | 961.4 | 0.00 | 0 | 0/7 |
| exact-URL-8 | queue-32 | 130.79 | 725.5 | 0.00 | 0 | 0/7 |
| exact-URL-8 | v45 | 141.98 | 822.2 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | DuckDB | 148.14 | 1017.2 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | probe-two | 131.73 | 746.2 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | probe-three | 128.30 | 722.3 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | probe-four | 128.48 | 768.0 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | queue-8 | 128.52 | 742.4 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | queue-32 | 127.82 | 717.5 | 0.00 | 0 | 0/7 |
| exact-Referer-8 | v45 | 130.82 | 739.2 | 0.00 | 0 | 0/7 |
| self-spread-group | DuckDB | 20.40 | 130.0 | 0.00 | 0 | 0/7 |
| self-spread-group | probe-two | 15.37 | 105.0 | 0.00 | 0 | 0/7 |
| self-spread-group | probe-three | 15.13 | 105.2 | 0.00 | 0 | 0/7 |
| self-spread-group | probe-four | 14.29 | 100.8 | 0.00 | 0 | 0/7 |
| self-spread-group | queue-8 | 14.69 | 104.1 | 0.00 | 0 | 0/7 |
| self-spread-group | queue-32 | 14.36 | 102.7 | 0.00 | 0 | 0/7 |
| self-spread-group | v45 | 15.12 | 104.8 | 0.00 | 0 | 0/7 |
| self-hot-group | DuckDB | 21.33 | 130.2 | 0.00 | 0 | 0/7 |
| self-hot-group | probe-two | 13.04 | 92.1 | 0.00 | 0 | 0/7 |
| self-hot-group | probe-three | 13.06 | 93.2 | 0.00 | 0 | 0/7 |
| self-hot-group | probe-four | 13.54 | 96.3 | 0.00 | 0 | 0/7 |
| self-hot-group | queue-8 | 15.54 | 110.5 | 0.00 | 0 | 0/7 |
| self-hot-group | queue-32 | 13.90 | 95.2 | 0.00 | 0 | 0/7 |
| self-hot-group | v45 | 13.27 | 95.2 | 0.00 | 0 | 0/7 |
| self-dict-group | DuckDB | 6.29 | 33.5 | 0.00 | 0 | 0/7 |
| self-dict-group | probe-two | 4.06 | 26.8 | 0.00 | 0 | 0/7 |
| self-dict-group | probe-three | 4.24 | 27.5 | 0.00 | 0 | 0/7 |
| self-dict-group | probe-four | 4.17 | 25.9 | 0.00 | 0 | 0/7 |
| self-dict-group | queue-8 | 4.09 | 25.6 | 0.00 | 0 | 0/7 |
| self-dict-group | queue-32 | 4.06 | 27.0 | 0.00 | 0 | 0/7 |
| self-dict-group | v45 | 4.06 | 25.3 | 0.00 | 0 | 0/7 |
| self-many-group | DuckDB | 43.34 | 290.4 | 0.00 | 0 | 0/7 |
| self-many-group | probe-two | 47.37 | 287.7 | 0.00 | 0 | 0/7 |
| self-many-group | probe-three | 44.49 | 304.9 | 0.00 | 0 | 0/7 |
| self-many-group | probe-four | 46.60 | 305.7 | 0.00 | 0 | 0/7 |
| self-many-group | queue-8 | 47.25 | 318.4 | 0.00 | 0 | 0/7 |
| self-many-group | queue-32 | 42.11 | 288.8 | 0.00 | 0 | 0/7 |
| self-many-group | v45 | 45.70 | 293.9 | 0.00 | 0 | 0/7 |
| self-many-exact | DuckDB | 35.62 | 240.6 | 0.00 | 0 | 0/7 |
| self-many-exact | probe-two | 30.88 | 208.6 | 0.00 | 0 | 0/7 |
| self-many-exact | probe-three | 34.28 | 228.5 | 0.00 | 0 | 0/7 |
| self-many-exact | probe-four | 35.56 | 232.0 | 0.00 | 0 | 0/7 |
| self-many-exact | queue-8 | 36.10 | 247.2 | 0.00 | 0 | 0/7 |
| self-many-exact | queue-32 | 33.80 | 230.7 | 0.00 | 0 | 0/7 |
| self-many-exact | v45 | 30.68 | 210.2 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | DuckDB | 49.04 | 336.3 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | probe-two | 71.21 | 474.5 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | probe-three | 78.72 | 503.1 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | probe-four | 84.06 | 567.6 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | queue-8 | 66.60 | 469.5 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | queue-32 | 79.72 | 547.5 | 0.00 | 0 | 0/7 |
| many-dense-SNAPPY-group | v45 | 74.33 | 503.1 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | DuckDB | 19.73 | 121.5 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | probe-two | 19.55 | 118.8 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | probe-three | 20.28 | 123.1 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | probe-four | 20.20 | 120.2 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | queue-8 | 20.55 | 119.0 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | queue-32 | 20.87 | 117.3 | 0.00 | 0 | 0/7 |
| many-sparse-SNAPPY-group | v45 | 23.85 | 133.2 | 0.00 | 0 | 0/7 |
| composite-wide | DuckDB | 20.79 | 125.1 | 0.00 | 0 | 0/7 |
| composite-wide | probe-two | 32.06 | 183.3 | 0.00 | 0 | 0/7 |
| composite-wide | probe-three | 33.98 | 202.4 | 0.00 | 0 | 0/7 |
| composite-wide | probe-four | 32.63 | 202.5 | 0.00 | 0 | 0/7 |
| composite-wide | queue-8 | 32.54 | 192.1 | 0.00 | 0 | 0/7 |
| composite-wide | queue-32 | 29.30 | 172.6 | 0.00 | 0 | 0/7 |
| composite-wide | v45 | 29.77 | 176.3 | 0.00 | 0 | 0/7 |
| composite-one | DuckDB | 17.37 | 107.5 | 0.00 | 0 | 0/7 |
| composite-one | probe-two | 19.88 | 131.1 | 0.00 | 0 | 0/7 |
| composite-one | probe-three | 20.33 | 130.6 | 0.00 | 0 | 0/7 |
| composite-one | probe-four | 19.80 | 131.0 | 0.00 | 0 | 0/7 |
| composite-one | queue-8 | 19.93 | 134.1 | 0.00 | 0 | 0/7 |
| composite-one | queue-32 | 19.37 | 129.1 | 0.00 | 0 | 0/7 |
| composite-one | v45 | 19.59 | 121.5 | 0.00 | 0 | 0/7 |
| composite-hot | DuckDB | 7.15 | 37.5 | 0.00 | 0 | 0/7 |
| composite-hot | probe-two | 5.88 | 38.7 | 0.00 | 0 | 0/7 |
| composite-hot | probe-three | 5.57 | 37.2 | 0.00 | 0 | 0/7 |
| composite-hot | probe-four | 5.62 | 38.0 | 0.00 | 0 | 0/7 |
| composite-hot | queue-8 | 5.57 | 37.2 | 0.00 | 0 | 0/7 |
| composite-hot | queue-32 | 5.83 | 38.5 | 0.00 | 0 | 0/7 |
| composite-hot | v45 | 5.75 | 36.2 | 0.00 | 0 | 0/7 |
| report-Q15-8 | DuckDB | 58.44 | 386.4 | 0.00 | 0 | 0/7 |
| report-Q15-8 | probe-two | 62.74 | 307.6 | 0.00 | 0 | 0/7 |
| report-Q15-8 | probe-three | 57.04 | 291.7 | 0.00 | 0 | 0/7 |
| report-Q15-8 | probe-four | 54.76 | 274.2 | 0.00 | 0 | 0/7 |
| report-Q15-8 | queue-8 | 55.51 | 292.5 | 0.00 | 0 | 0/7 |
| report-Q15-8 | queue-32 | 55.12 | 272.3 | 0.00 | 0 | 0/7 |
| report-Q15-8 | v45 | 54.90 | 272.6 | 0.00 | 0 | 0/7 |
| report-Q14-8 | DuckDB | 76.65 | 518.6 | 0.00 | 0 | 0/7 |
| report-Q14-8 | probe-two | 60.38 | 291.0 | 0.00 | 0 | 0/7 |
| report-Q14-8 | probe-three | 56.75 | 289.2 | 0.00 | 0 | 0/7 |
| report-Q14-8 | probe-four | 53.51 | 274.2 | 0.00 | 0 | 0/7 |
| report-Q14-8 | queue-8 | 52.43 | 278.2 | 0.00 | 0 | 0/7 |
| report-Q14-8 | queue-32 | 53.28 | 266.5 | 0.00 | 0 | 0/7 |
| report-Q14-8 | v45 | 54.60 | 297.1 | 0.00 | 0 | 0/7 |
| phrases8 | DuckDB | 38.17 | 237.8 | 0.00 | 0 | 0/7 |
| phrases8 | probe-two | 35.95 | 180.0 | 0.00 | 0 | 0/7 |
| phrases8 | probe-three | 33.50 | 166.7 | 0.00 | 0 | 0/7 |
| phrases8 | probe-four | 32.91 | 193.0 | 0.00 | 0 | 0/7 |
| phrases8 | queue-8 | 31.94 | 163.0 | 0.00 | 0 | 0/7 |
| phrases8 | queue-32 | 31.21 | 160.2 | 0.00 | 0 | 0/7 |
| phrases8 | v45 | 31.38 | 162.7 | 0.00 | 0 | 0/7 |
| top8 | DuckDB | 41.17 | 257.6 | 0.00 | 0 | 0/7 |
| top8 | probe-two | 41.55 | 190.8 | 0.00 | 0 | 0/7 |
| top8 | probe-three | 35.76 | 173.6 | 0.00 | 0 | 0/7 |
| top8 | probe-four | 34.45 | 164.5 | 0.00 | 0 | 0/7 |
| top8 | queue-8 | 35.48 | 170.1 | 0.00 | 0 | 0/7 |
| top8 | queue-32 | 36.09 | 178.8 | 0.00 | 0 | 0/7 |
| top8 | v45 | 34.52 | 168.7 | 0.00 | 0 | 0/7 |
| report-Q15-100 | DuckDB | 617.11 | 4756.6 | 0.00 | 0 | 0/7 |
| report-Q15-100 | probe-two | 465.34 | 3243.0 | 0.00 | 0 | 0/7 |
| report-Q15-100 | probe-three | 431.10 | 2976.8 | 0.00 | 0 | 0/7 |
| report-Q15-100 | probe-four | 456.07 | 3147.7 | 0.00 | 0 | 0/7 |
| report-Q15-100 | queue-8 | 462.72 | 3230.7 | 0.00 | 0 | 0/7 |
| report-Q15-100 | queue-32 | 446.21 | 2959.5 | 0.00 | 0 | 0/7 |
| report-Q15-100 | v45 | 443.88 | 3065.9 | 0.00 | 0 | 0/7 |
| report-Q14-100 | DuckDB | 804.21 | 6232.5 | 0.00 | 0 | 3/7 |
| report-Q14-100 | probe-two | 468.77 | 3260.3 | 0.00 | 0 | 1/7 |
| report-Q14-100 | probe-three | 537.61 | 3754.2 | 0.00 | 0 | 1/7 |
| report-Q14-100 | probe-four | 433.27 | 2927.9 | 0.00 | 0 | 0/7 |
| report-Q14-100 | queue-8 | 462.35 | 3111.4 | 0.00 | 0 | 0/7 |
| report-Q14-100 | queue-32 | 470.55 | 3212.3 | 0.00 | 0 | 0/7 |
| report-Q14-100 | v45 | 464.25 | 3141.9 | 0.00 | 0 | 0/7 |

[front46](front46-stats.csv)
