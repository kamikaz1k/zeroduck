### probe-four versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 326.22 | 494.72 | 289.71 | 1.15× | 1.59× | 5/8 | 8/8 |
| Q13 phrase ranking | 321.39 | 432.70 | 311.67 | 1.01× | 1.43× | 5/8 | 8/8 |
| report-Q14-100 | 459.23 | 871.79 | 506.57 | 0.95× | 1.78× | 4/8 | 8/8 |
| report-Q15-100 | 497.75 | 578.18 | 445.84 | 1.13× | 1.24× | 5/8 | 7/8 |
| top8 | 36.71 | 41.37 | 38.20 | 1.03× | 1.16× | 5/8 | 7/8 |
| phrases8 | 34.66 | 40.25 | 32.55 | 1.00× | 1.19× | 3/8 | 7/8 |
| report-Q14-8 | 51.66 | 74.48 | 55.82 | 0.94× | 1.36× | 3/8 | 8/8 |
| report-Q15-8 | 56.18 | 58.41 | 56.46 | 0.99× | 1.04× | 3/8 | 5/8 |
| composite-hot | 6.05 | 7.58 | 5.66 | 1.05× | 1.36× | 7/8 | 8/8 |
| composite-one | 23.63 | 21.10 | 22.83 | 1.01× | 0.91× | 5/8 | 2/8 |
| composite-wide | 28.95 | 16.72 | 28.93 | 1.00× | 0.58× | 5/8 | 0/8 |
| many-sparse-SNAPPY-group | 18.36 | 16.86 | 19.17 | 0.96× | 0.85× | 0/8 | 1/8 |
| many-dense-SNAPPY-group | 85.11 | 54.22 | 99.55 | 0.93× | 0.65× | 3/8 | 0/8 |
| self-many-exact | 43.35 | 43.52 | 37.91 | 1.01× | 1.08× | 4/8 | 5/8 |
| self-many-group | 45.29 | 42.33 | 44.64 | 0.95× | 0.93× | 3/8 | 1/8 |
| self-dict-group | 3.64 | 5.69 | 3.76 | 1.00× | 1.50× | 4/8 | 8/8 |
| self-hot-group | 13.85 | 22.17 | 15.53 | 0.93× | 1.51× | 2/8 | 8/8 |
| self-spread-group | 12.54 | 18.37 | 12.56 | 1.00× | 1.46× | 4/8 | 8/8 |
| exact-Referer-8 | 130.75 | 145.08 | 127.11 | 0.98× | 1.14× | 3/8 | 6/8 |
| exact-URL-8 | 121.74 | 160.22 | 127.40 | 0.99× | 1.33× | 4/8 | 8/8 |
| Q38 Title ranking | 14.94 | 41.09 | 14.47 | 1.07× | 2.71× | 5/8 | 8/8 |
| Q37 URL ranking | 31.46 | 65.46 | 30.57 | 0.98× | 2.11× | 3/8 | 8/8 |

[probes46b](probes46b.csv)

