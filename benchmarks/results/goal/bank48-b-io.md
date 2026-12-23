### Guest resource use

One warmup per engine and query. Input pages can still be evicted.

Medians across measured rounds. CPU time covers the cgroup, including child processes. Disk volume comes from the guest cgroup I/O counter, in decimal MB. The last column counts individual runs with a positive read delta. Counter reads and output comparison are outside the wall timer.

| Case | Engine | Wall ms | CPU ms | Read MB | Major faults | Runs with disk reads |
|---|---|---:|---:|---:|---:|---:|
| Q37 URL ranking | DuckDB | 58.44 | 233.9 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | bank-fold | 27.91 | 131.6 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | bank-peek | 28.78 | 133.7 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | bank-four | 28.15 | 135.8 | 0.00 | 0 | 0/20 |
| Q37 URL ranking | v47 | 27.42 | 124.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | DuckDB | 35.27 | 148.2 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | bank-fold | 13.38 | 61.0 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | bank-peek | 13.63 | 60.9 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | bank-four | 13.41 | 61.5 | 0.00 | 0 | 0/20 |
| Q38 Title ranking | v47 | 13.27 | 61.3 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | DuckDB | 476.92 | 3610.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | bank-fold | 298.80 | 2130.2 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | bank-peek | 290.86 | 2132.5 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | bank-four | 316.51 | 2331.8 | 0.00 | 0 | 0/20 |
| Q6 distinct phrases | v47 | 296.35 | 2113.1 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | DuckDB | 625.27 | 4725.5 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | bank-fold | 320.08 | 2272.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | bank-peek | 284.47 | 2068.6 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | bank-four | 331.18 | 2416.8 | 0.00 | 0 | 0/20 |
| Q13 phrase ranking | v47 | 322.33 | 2373.7 | 0.00 | 0 | 0/20 |
| large-27-exact | DuckDB | 487.40 | 3772.3 | 0.00 | 0 | 0/20 |
| large-27-exact | bank-fold | 884.95 | 6679.1 | 0.00 | 0 | 0/20 |
| large-27-exact | bank-peek | 965.29 | 7322.7 | 0.00 | 0 | 0/20 |
| large-27-exact | bank-four | 974.86 | 7393.4 | 0.00 | 0 | 0/20 |
| large-27-exact | v47 | 1053.92 | 7783.3 | 0.00 | 0 | 0/20 |
| large-17-group | DuckDB | 285.15 | 2192.8 | 0.00 | 0 | 0/20 |
| large-17-group | bank-fold | 388.04 | 2803.4 | 0.00 | 0 | 0/20 |
| large-17-group | bank-peek | 378.18 | 2690.8 | 0.00 | 0 | 0/20 |
| large-17-group | bank-four | 480.21 | 3542.3 | 0.00 | 0 | 0/20 |
| large-17-group | v47 | 457.01 | 3393.1 | 0.00 | 0 | 0/20 |
| large-8-exact | DuckDB | 89.36 | 651.0 | 0.00 | 0 | 0/20 |
| large-8-exact | bank-fold | 134.15 | 934.7 | 0.00 | 0 | 0/20 |
| large-8-exact | bank-peek | 127.02 | 867.5 | 0.00 | 0 | 0/20 |
| large-8-exact | bank-four | 146.51 | 1016.5 | 0.00 | 0 | 0/20 |
| large-8-exact | v47 | 155.47 | 1072.7 | 0.00 | 0 | 0/20 |
| large-4-exact | DuckDB | 48.64 | 337.8 | 0.00 | 0 | 0/20 |
| large-4-exact | bank-fold | 60.19 | 397.0 | 0.00 | 0 | 0/20 |
| large-4-exact | bank-peek | 60.65 | 394.9 | 0.00 | 0 | 0/20 |
| large-4-exact | bank-four | 60.11 | 386.8 | 0.00 | 0 | 0/20 |
| large-4-exact | v47 | 62.09 | 411.9 | 0.00 | 0 | 0/20 |
| short-be7-group | DuckDB | 4.47 | 17.5 | 0.00 | 0 | 0/20 |
| short-be7-group | bank-fold | 3.12 | 16.8 | 0.00 | 0 | 0/20 |
| short-be7-group | bank-peek | 3.13 | 16.5 | 0.00 | 0 | 0/20 |
| short-be7-group | bank-four | 3.12 | 16.6 | 0.00 | 0 | 0/20 |
| short-be7-group | v47 | 3.00 | 16.6 | 0.00 | 0 | 0/20 |
| short-collisions-exact | DuckDB | 3.87 | 12.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | bank-fold | 3.80 | 16.8 | 0.00 | 0 | 0/20 |
| short-collisions-exact | bank-peek | 3.69 | 16.9 | 0.00 | 0 | 0/20 |
| short-collisions-exact | bank-four | 3.77 | 17.2 | 0.00 | 0 | 0/20 |
| short-collisions-exact | v47 | 3.83 | 17.0 | 0.00 | 0 | 0/20 |
| self-spread-group | DuckDB | 20.75 | 129.4 | 0.00 | 0 | 0/20 |
| self-spread-group | bank-fold | 14.09 | 93.3 | 0.00 | 0 | 0/20 |
| self-spread-group | bank-peek | 13.58 | 93.5 | 0.00 | 0 | 0/20 |
| self-spread-group | bank-four | 13.56 | 93.5 | 0.00 | 0 | 0/20 |
| self-spread-group | v47 | 14.08 | 97.1 | 0.00 | 0 | 0/20 |
| self-many-group | DuckDB | 44.08 | 301.5 | 0.00 | 0 | 0/20 |
| self-many-group | bank-fold | 51.96 | 358.0 | 0.00 | 0 | 0/20 |
| self-many-group | bank-peek | 50.91 | 350.9 | 0.00 | 0 | 0/20 |
| self-many-group | bank-four | 50.05 | 344.7 | 0.00 | 0 | 0/20 |
| self-many-group | v47 | 50.48 | 345.8 | 0.00 | 0 | 0/20 |
| self-hot-group | DuckDB | 23.19 | 146.8 | 0.00 | 0 | 0/20 |
| self-hot-group | bank-fold | 14.74 | 101.7 | 0.00 | 0 | 0/20 |
| self-hot-group | bank-peek | 14.59 | 100.1 | 0.00 | 0 | 0/20 |
| self-hot-group | bank-four | 14.62 | 101.1 | 0.00 | 0 | 0/20 |
| self-hot-group | v47 | 14.70 | 100.8 | 0.00 | 0 | 0/20 |
| self-many-exact | DuckDB | 45.52 | 323.8 | 0.00 | 0 | 0/20 |
| self-many-exact | bank-fold | 32.08 | 218.9 | 0.00 | 0 | 0/20 |
| self-many-exact | bank-peek | 34.42 | 241.5 | 0.00 | 0 | 0/20 |
| self-many-exact | bank-four | 33.19 | 226.9 | 0.00 | 0 | 0/20 |
| self-many-exact | v47 | 35.45 | 244.7 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | DuckDB | 171.39 | 1174.9 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | bank-fold | 137.06 | 826.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | bank-peek | 137.98 | 816.6 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | bank-four | 127.89 | 808.2 | 0.00 | 0 | 0/20 |
| exact-Referer-8 | v47 | 124.21 | 779.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | DuckDB | 196.33 | 1351.7 | 0.00 | 0 | 0/20 |
| exact-URL-8 | bank-fold | 133.88 | 832.3 | 0.00 | 0 | 0/20 |
| exact-URL-8 | bank-peek | 129.98 | 828.0 | 0.00 | 0 | 0/20 |
| exact-URL-8 | bank-four | 153.38 | 936.5 | 0.00 | 0 | 0/20 |
| exact-URL-8 | v47 | 133.40 | 762.9 | 0.00 | 0 | 0/20 |
| exact-Title-8 | DuckDB | 214.69 | 1449.5 | 0.00 | 0 | 0/20 |
| exact-Title-8 | bank-fold | 138.45 | 830.7 | 0.00 | 0 | 0/20 |
| exact-Title-8 | bank-peek | 151.70 | 1008.3 | 0.00 | 0 | 0/20 |
| exact-Title-8 | bank-four | 158.97 | 955.8 | 0.00 | 0 | 0/20 |
| exact-Title-8 | v47 | 148.26 | 884.7 | 0.00 | 0 | 0/20 |
| report-Q15-8 | DuckDB | 73.20 | 505.8 | 0.00 | 0 | 0/20 |
| report-Q15-8 | bank-fold | 57.74 | 317.9 | 0.00 | 0 | 0/20 |
| report-Q15-8 | bank-peek | 60.04 | 322.6 | 0.00 | 0 | 0/20 |
| report-Q15-8 | bank-four | 55.90 | 307.0 | 0.00 | 0 | 0/20 |
| report-Q15-8 | v47 | 60.83 | 332.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | DuckDB | 85.83 | 585.8 | 0.00 | 0 | 0/20 |
| report-Q14-8 | bank-fold | 49.56 | 266.6 | 0.00 | 0 | 0/20 |
| report-Q14-8 | bank-peek | 50.87 | 275.9 | 0.00 | 0 | 0/20 |
| report-Q14-8 | bank-four | 48.90 | 254.8 | 0.00 | 0 | 0/20 |
| report-Q14-8 | v47 | 49.71 | 272.8 | 0.00 | 0 | 0/20 |
| top8 | DuckDB | 49.43 | 326.7 | 0.00 | 0 | 0/20 |
| top8 | bank-fold | 34.76 | 180.2 | 0.00 | 0 | 0/20 |
| top8 | bank-peek | 34.46 | 181.0 | 0.00 | 0 | 0/20 |
| top8 | bank-four | 33.40 | 177.0 | 0.00 | 0 | 0/20 |
| top8 | v47 | 37.43 | 204.6 | 0.00 | 0 | 0/20 |
| phrases8 | DuckDB | 47.29 | 306.9 | 0.00 | 0 | 0/20 |
| phrases8 | bank-fold | 33.95 | 195.1 | 0.00 | 0 | 0/20 |
| phrases8 | bank-peek | 32.76 | 183.0 | 0.00 | 0 | 0/20 |
| phrases8 | bank-four | 33.34 | 186.1 | 0.00 | 0 | 0/20 |
| phrases8 | v47 | 33.69 | 195.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | DuckDB | 814.28 | 6172.8 | 0.00 | 0 | 0/20 |
| report-Q15-100 | bank-fold | 471.88 | 3413.3 | 0.00 | 0 | 0/20 |
| report-Q15-100 | bank-peek | 494.91 | 3707.5 | 0.00 | 0 | 0/20 |
| report-Q15-100 | bank-four | 461.01 | 3401.1 | 0.00 | 0 | 0/20 |
| report-Q15-100 | v47 | 539.61 | 4008.0 | 0.00 | 0 | 0/20 |
| report-Q14-100 | DuckDB | 1265.90 | 9832.3 | 4.71 | 0 | 14/20 |
| report-Q14-100 | bank-fold | 574.64 | 4266.4 | 0.00 | 0 | 1/20 |
| report-Q14-100 | bank-peek | 502.39 | 3671.0 | 0.00 | 0 | 1/20 |
| report-Q14-100 | bank-four | 519.31 | 3773.1 | 0.00 | 0 | 0/20 |
| report-Q14-100 | v47 | 485.40 | 3507.1 | 0.00 | 0 | 1/20 |

[bank48-b](bank48-b-stats.csv)
