### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 59.83 | 238.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | bank-four | 28.33 | 135.4 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | bank-peek | 29.05 | 131.9 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | bank-fold | 28.20 | 132.1 | 0.00 | 0 | 0/40 |
| Q37 URL ranking | v47 | 28.47 | 128.3 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | DuckDB | 35.37 | 147.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | bank-four | 13.45 | 60.7 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | bank-peek | 13.42 | 60.4 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | bank-fold | 13.17 | 60.3 | 0.00 | 0 | 0/40 |
| Q38 Title ranking | v47 | 13.38 | 60.8 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | DuckDB | 508.58 | 3894.5 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | bank-four | 345.40 | 2549.9 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | bank-peek | 311.56 | 2253.6 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | bank-fold | 347.80 | 2541.4 | 0.00 | 0 | 0/40 |
| Q6 distinct phrases | v47 | 315.28 | 2319.1 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | DuckDB | 580.79 | 4426.7 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | bank-four | 324.47 | 2353.9 | 0.00 | 0 | 1/40 |
| Q13 phrase ranking | bank-peek | 297.88 | 2142.2 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | bank-fold | 320.33 | 2272.6 | 0.00 | 0 | 0/40 |
| Q13 phrase ranking | v47 | 319.51 | 2334.2 | 0.00 | 0 | 0/40 |
| report-Q14-100 | DuckDB | 1265.90 | 9832.3 | 6.40 | 0 | 31/40 |
| report-Q14-100 | bank-four | 510.99 | 3723.8 | 0.00 | 0 | 1/40 |
| report-Q14-100 | bank-peek | 509.34 | 3694.8 | 0.00 | 0 | 2/40 |
| report-Q14-100 | bank-fold | 559.53 | 4110.9 | 0.00 | 0 | 3/40 |
| report-Q14-100 | v47 | 498.60 | 3610.2 | 0.00 | 0 | 2/40 |
| report-Q15-100 | DuckDB | 814.28 | 6172.8 | 0.00 | 0 | 0/40 |
| report-Q15-100 | bank-four | 445.59 | 3278.3 | 0.00 | 0 | 0/40 |
| report-Q15-100 | bank-peek | 433.31 | 3190.6 | 0.00 | 0 | 0/40 |
| report-Q15-100 | bank-fold | 473.32 | 3487.0 | 0.00 | 0 | 0/40 |
| report-Q15-100 | v47 | 475.30 | 3488.8 | 0.00 | 0 | 0/40 |
| phrases8 | DuckDB | 45.04 | 281.0 | 0.00 | 0 | 0/40 |
| phrases8 | bank-four | 32.53 | 173.4 | 0.00 | 0 | 0/40 |
| phrases8 | bank-peek | 31.86 | 177.1 | 0.00 | 0 | 0/40 |
| phrases8 | bank-fold | 33.09 | 186.1 | 0.00 | 0 | 0/40 |
| phrases8 | v47 | 32.68 | 183.2 | 0.00 | 0 | 0/40 |
| top8 | DuckDB | 49.77 | 327.1 | 0.00 | 0 | 0/40 |
| top8 | bank-four | 34.40 | 177.5 | 0.00 | 0 | 0/40 |
| top8 | bank-peek | 35.34 | 182.3 | 0.00 | 0 | 0/40 |
| top8 | bank-fold | 35.01 | 181.7 | 0.00 | 0 | 0/40 |
| top8 | v47 | 36.74 | 202.5 | 0.00 | 0 | 0/40 |
| report-Q14-8 | DuckDB | 88.76 | 590.7 | 0.00 | 0 | 0/40 |
| report-Q14-8 | bank-four | 48.61 | 256.6 | 0.00 | 0 | 0/40 |
| report-Q14-8 | bank-peek | 50.37 | 272.3 | 0.00 | 0 | 0/40 |
| report-Q14-8 | bank-fold | 51.25 | 269.7 | 0.00 | 0 | 0/40 |
| report-Q14-8 | v47 | 50.69 | 266.5 | 0.00 | 0 | 0/40 |
| report-Q15-8 | DuckDB | 71.91 | 488.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | bank-four | 54.90 | 299.3 | 0.00 | 0 | 0/40 |
| report-Q15-8 | bank-peek | 59.11 | 321.0 | 0.00 | 0 | 0/40 |
| report-Q15-8 | bank-fold | 56.66 | 304.8 | 0.00 | 0 | 0/40 |
| report-Q15-8 | v47 | 56.89 | 321.4 | 0.00 | 0 | 0/40 |
| exact-Title-8 | DuckDB | 205.97 | 1403.8 | 0.00 | 0 | 0/40 |
| exact-Title-8 | bank-four | 156.38 | 955.2 | 0.00 | 0 | 0/40 |
| exact-Title-8 | bank-peek | 148.13 | 933.7 | 0.00 | 0 | 0/40 |
| exact-Title-8 | bank-fold | 134.95 | 841.8 | 0.00 | 0 | 0/40 |
| exact-Title-8 | v47 | 141.33 | 883.2 | 0.00 | 0 | 0/40 |
| exact-URL-8 | DuckDB | 221.88 | 1550.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | bank-four | 152.06 | 964.4 | 0.00 | 0 | 0/40 |
| exact-URL-8 | bank-peek | 147.57 | 930.8 | 0.00 | 0 | 0/40 |
| exact-URL-8 | bank-fold | 142.20 | 887.0 | 0.00 | 0 | 0/40 |
| exact-URL-8 | v47 | 139.39 | 821.8 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | DuckDB | 184.23 | 1248.7 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | bank-four | 130.50 | 815.4 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | bank-peek | 143.09 | 909.4 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | bank-fold | 140.45 | 837.0 | 0.00 | 0 | 0/40 |
| exact-Referer-8 | v47 | 134.07 | 816.5 | 0.00 | 0 | 0/40 |
| self-many-exact | DuckDB | 44.91 | 318.7 | 0.00 | 0 | 0/40 |
| self-many-exact | bank-four | 32.08 | 222.8 | 0.00 | 0 | 0/40 |
| self-many-exact | bank-peek | 33.31 | 235.7 | 0.00 | 0 | 0/40 |
| self-many-exact | bank-fold | 32.90 | 227.9 | 0.00 | 0 | 0/40 |
| self-many-exact | v47 | 34.13 | 230.4 | 0.00 | 0 | 0/40 |
| self-hot-group | DuckDB | 23.76 | 146.8 | 0.00 | 0 | 0/40 |
| self-hot-group | bank-four | 14.85 | 102.3 | 0.00 | 0 | 0/40 |
| self-hot-group | bank-peek | 14.73 | 101.1 | 0.00 | 0 | 0/40 |
| self-hot-group | bank-fold | 14.84 | 101.7 | 0.00 | 0 | 0/40 |
| self-hot-group | v47 | 14.88 | 103.0 | 0.00 | 0 | 0/40 |
| self-many-group | DuckDB | 51.68 | 366.7 | 0.00 | 0 | 0/40 |
| self-many-group | bank-four | 53.78 | 367.5 | 0.00 | 0 | 0/40 |
| self-many-group | bank-peek | 55.33 | 370.3 | 0.00 | 0 | 0/40 |
| self-many-group | bank-fold | 54.06 | 379.3 | 0.00 | 0 | 0/40 |
| self-many-group | v47 | 56.67 | 382.3 | 0.00 | 0 | 0/40 |
| self-spread-group | DuckDB | 21.10 | 132.0 | 0.00 | 0 | 0/40 |
| self-spread-group | bank-four | 13.86 | 95.2 | 0.00 | 0 | 0/40 |
| self-spread-group | bank-peek | 14.12 | 96.8 | 0.00 | 0 | 0/40 |
| self-spread-group | bank-fold | 14.30 | 97.2 | 0.00 | 0 | 0/40 |
| self-spread-group | v47 | 14.59 | 99.4 | 0.00 | 0 | 0/40 |
| short-collisions-exact | DuckDB | 4.10 | 13.8 | 0.00 | 0 | 0/40 |
| short-collisions-exact | bank-four | 4.25 | 18.4 | 0.00 | 0 | 0/40 |
| short-collisions-exact | bank-peek | 4.24 | 18.6 | 0.00 | 0 | 0/40 |
| short-collisions-exact | bank-fold | 4.17 | 17.9 | 0.00 | 0 | 0/40 |
| short-collisions-exact | v47 | 4.36 | 18.5 | 0.00 | 0 | 0/40 |
| short-be7-group | DuckDB | 4.81 | 18.7 | 0.00 | 0 | 0/40 |
| short-be7-group | bank-four | 3.41 | 17.1 | 0.00 | 0 | 0/40 |
| short-be7-group | bank-peek | 3.40 | 17.2 | 0.00 | 0 | 0/40 |
| short-be7-group | bank-fold | 3.60 | 17.6 | 0.00 | 0 | 0/40 |
| short-be7-group | v47 | 3.35 | 17.0 | 0.00 | 0 | 0/40 |
| large-4-exact | DuckDB | 48.73 | 338.9 | 0.00 | 0 | 0/40 |
| large-4-exact | bank-four | 61.93 | 392.2 | 0.00 | 0 | 0/40 |
| large-4-exact | bank-peek | 61.42 | 403.8 | 0.00 | 0 | 0/40 |
| large-4-exact | bank-fold | 63.14 | 411.6 | 0.00 | 0 | 0/40 |
| large-4-exact | v47 | 63.03 | 408.8 | 0.00 | 0 | 0/40 |
| large-8-exact | DuckDB | 99.93 | 721.2 | 0.00 | 0 | 0/40 |
| large-8-exact | bank-four | 146.97 | 1008.5 | 0.00 | 0 | 0/40 |
| large-8-exact | bank-peek | 131.82 | 917.2 | 0.00 | 0 | 0/40 |
| large-8-exact | bank-fold | 151.71 | 1040.1 | 0.00 | 0 | 0/40 |
| large-8-exact | v47 | 160.67 | 1124.8 | 0.00 | 0 | 0/40 |
| large-17-group | DuckDB | 291.76 | 2234.1 | 0.00 | 0 | 0/40 |
| large-17-group | bank-four | 452.86 | 3294.6 | 0.00 | 0 | 0/40 |
| large-17-group | bank-peek | 380.16 | 2773.3 | 0.00 | 0 | 0/40 |
| large-17-group | bank-fold | 384.96 | 2791.1 | 0.00 | 0 | 0/40 |
| large-17-group | v47 | 454.82 | 3363.9 | 0.00 | 0 | 0/40 |
| large-27-exact | DuckDB | 448.90 | 3367.2 | 0.00 | 0 | 0/40 |
| large-27-exact | bank-four | 1012.22 | 7601.7 | 0.00 | 0 | 0/40 |
| large-27-exact | bank-peek | 914.32 | 6955.4 | 0.00 | 0 | 0/40 |
| large-27-exact | bank-fold | 863.02 | 6554.1 | 0.00 | 0 | 0/40 |
| large-27-exact | v47 | 1071.58 | 7954.0 | 0.00 | 0 | 0/40 |

[bank48-a](bank48-a-stats.csv) · [bank48-b](bank48-b-stats.csv)
