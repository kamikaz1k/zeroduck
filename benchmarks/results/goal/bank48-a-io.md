### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 61.38 | 244.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | bank-four | 28.76 | 135.1 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | bank-peek | 29.08 | 130.0 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | bank-fold | 28.52 | 133.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 29.25 | 138.3 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.48 | 147.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | bank-four | 13.53 | 59.4 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | bank-peek | 13.35 | 59.7 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | bank-fold | 13.08 | 59.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.48 | 60.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 556.98 | 4254.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | bank-four | 351.77 | 2600.9 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | bank-peek | 315.05 | 2274.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | bank-fold | 421.29 | 3130.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 365.68 | 2689.3 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 562.99 | 4312.7 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | bank-four | 312.64 | 2268.0 | 0.00 | 0 | 1/20 |
| Q13 phrase ranking | bank-peek | 303.32 | 2217.0 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | bank-fold | 326.36 | 2350.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 316.26 | 2298.5 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1282.72 | 9934.5 | 11.22 | 0 | 17/20 |
| report-Q14-100 | bank-four | 503.04 | 3621.7 | 0.00 | 0 | 1/20 |
| report-Q14-100 | bank-peek | 509.85 | 3694.8 | 0.00 | 0 | 1/20 |
| report-Q14-100 | bank-fold | 545.71 | 3969.6 | 0.00 | 0 | 2/20 |
| report-Q14-100 | v47 | 522.15 | 3819.3 | 0.00 | 0 | 1/20 |
| report-Q15-100 | DuckDB | 812.91 | 6234.3 | 0.00 | 0 | 0/20 |
| report-Q15-100 | bank-four | 438.65 | 3223.9 | 0.00 | 0 | 0/20 |
| report-Q15-100 | bank-peek | 393.01 | 2862.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | bank-fold | 473.32 | 3524.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 458.67 | 3373.8 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 42.88 | 274.6 | 0.00 | 0 | 0/20 |
| phrases8 | bank-four | 32.00 | 171.3 | 0.00 | 0 | 0/20 |
| phrases8 | bank-peek | 31.00 | 175.2 | 0.00 | 0 | 0/20 |
| phrases8 | bank-fold | 32.24 | 178.0 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 31.91 | 176.9 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 50.38 | 327.1 | 0.00 | 0 | 0/20 |
| top8 | bank-four | 37.71 | 193.2 | 0.00 | 0 | 0/20 |
| top8 | bank-peek | 36.42 | 183.5 | 0.00 | 0 | 0/20 |
| top8 | bank-fold | 35.42 | 185.1 | 0.00 | 0 | 0/20 |
| top8 | v47 | 36.29 | 191.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 90.08 | 591.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | bank-four | 48.51 | 257.3 | 0.00 | 0 | 0/20 |
| report-Q14-8 | bank-peek | 49.39 | 259.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | bank-fold | 51.53 | 273.0 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 52.03 | 266.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 71.91 | 488.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | bank-four | 53.28 | 299.3 | 0.00 | 0 | 0/20 |
| report-Q15-8 | bank-peek | 58.22 | 313.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | bank-fold | 54.21 | 304.5 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 54.62 | 303.1 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 197.26 | 1335.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | bank-four | 151.20 | 945.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | bank-peek | 143.66 | 879.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | bank-fold | 132.56 | 851.6 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 134.42 | 852.8 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 252.90 | 1702.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | bank-four | 152.06 | 964.4 | 0.00 | 0 | 0/20 |
| exact-URL-8 | bank-peek | 178.54 | 1131.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | bank-fold | 149.90 | 978.2 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 159.09 | 1023.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 203.06 | 1402.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | bank-four | 137.21 | 848.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | bank-peek | 153.14 | 966.4 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | bank-fold | 140.45 | 849.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 143.37 | 917.4 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 44.30 | 312.1 | 0.00 | 0 | 0/20 |
| self-many-exact | bank-four | 31.68 | 219.5 | 0.00 | 0 | 0/20 |
| self-many-exact | bank-peek | 32.44 | 225.4 | 0.00 | 0 | 0/20 |
| self-many-exact | bank-fold | 33.78 | 233.1 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 33.25 | 228.4 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 24.54 | 149.7 | 0.00 | 0 | 0/20 |
| self-hot-group | bank-four | 15.30 | 104.6 | 0.00 | 0 | 0/20 |
| self-hot-group | bank-peek | 15.38 | 106.2 | 0.00 | 0 | 0/20 |
| self-hot-group | bank-fold | 15.56 | 102.3 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 15.23 | 104.6 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 69.35 | 473.7 | 0.00 | 0 | 0/20 |
| self-many-group | bank-four | 71.67 | 503.9 | 0.00 | 0 | 0/20 |
| self-many-group | bank-peek | 61.68 | 425.4 | 0.00 | 0 | 0/20 |
| self-many-group | bank-fold | 60.90 | 423.9 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 67.76 | 461.5 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 21.95 | 141.1 | 0.00 | 0 | 0/20 |
| self-spread-group | bank-four | 14.34 | 99.2 | 0.00 | 0 | 0/20 |
| self-spread-group | bank-peek | 14.88 | 100.8 | 0.00 | 0 | 0/20 |
| self-spread-group | bank-fold | 14.51 | 98.5 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 14.97 | 102.0 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 4.86 | 15.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | bank-four | 4.98 | 19.7 | 0.00 | 0 | 0/20 |
| short-collisions-exact | bank-peek | 4.96 | 20.3 | 0.00 | 0 | 0/20 |
| short-collisions-exact | bank-fold | 4.64 | 19.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 4.62 | 19.7 | 0.00 | 0 | 0/20 |
| short-be7-group | DuckDB | 5.59 | 20.2 | 0.00 | 0 | 0/20 |
| short-be7-group | bank-four | 3.81 | 17.9 | 0.00 | 0 | 0/20 |
| short-be7-group | bank-peek | 3.79 | 18.4 | 0.00 | 0 | 0/20 |
| short-be7-group | bank-fold | 3.90 | 18.0 | 0.00 | 0 | 0/20 |
| short-be7-group | v47 | 3.67 | 18.6 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 50.17 | 349.8 | 0.00 | 0 | 0/20 |
| large-4-exact | bank-four | 65.77 | 437.4 | 0.00 | 0 | 0/20 |
| large-4-exact | bank-peek | 63.73 | 422.1 | 0.00 | 0 | 0/20 |
| large-4-exact | bank-fold | 71.18 | 475.5 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 63.92 | 405.1 | 0.00 | 0 | 0/20 |
| large-8-exact | DuckDB | 104.54 | 761.4 | 0.00 | 0 | 0/20 |
| large-8-exact | bank-four | 148.30 | 1008.5 | 0.00 | 0 | 0/20 |
| large-8-exact | bank-peek | 140.59 | 954.0 | 0.00 | 0 | 0/20 |
| large-8-exact | bank-fold | 154.62 | 1075.1 | 0.00 | 0 | 0/20 |
| large-8-exact | v47 | 166.76 | 1175.9 | 0.00 | 0 | 0/20 |
| large-17-group | DuckDB | 299.69 | 2299.2 | 0.00 | 0 | 0/20 |
| large-17-group | bank-four | 419.65 | 3094.6 | 0.00 | 0 | 0/20 |
| large-17-group | bank-peek | 400.67 | 2958.5 | 0.00 | 0 | 0/20 |
| large-17-group | bank-fold | 384.09 | 2791.1 | 0.00 | 0 | 0/20 |
| large-17-group | v47 | 453.86 | 3336.2 | 0.00 | 0 | 0/20 |
| large-27-exact | DuckDB | 376.95 | 2889.7 | 0.00 | 0 | 0/20 |
| large-27-exact | bank-four | 1048.87 | 7933.0 | 0.00 | 0 | 0/20 |
| large-27-exact | bank-peek | 895.35 | 6871.8 | 0.00 | 0 | 0/20 |
| large-27-exact | bank-fold | 818.43 | 6136.5 | 0.00 | 0 | 0/20 |
| large-27-exact | v47 | 1071.58 | 8140.6 | 0.00 | 0 | 0/20 |

[bank48-a](bank48-a-stats.csv)
