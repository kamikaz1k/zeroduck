### keys-cache versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 326.22 | 494.72 | 285.68 | 1.13× | 1.68× | 7/8 | 8/8 |
| Q13 phrase ranking | 321.39 | 432.70 | 293.96 | 1.12× | 1.49× | 6/8 | 8/8 |
| report-Q14-100 | 459.23 | 871.79 | 526.81 | 0.90× | 1.79× | 2/8 | 7/8 |
| report-Q15-100 | 497.75 | 578.18 | 520.59 | 1.00× | 1.18× | 4/8 | 6/8 |
| top8 | 36.71 | 41.37 | 42.14 | 1.01× | 1.11× | 4/8 | 6/8 |
| phrases8 | 34.66 | 40.25 | 31.27 | 1.04× | 1.21× | 5/8 | 7/8 |
| report-Q14-8 | 51.66 | 74.48 | 54.05 | 0.99× | 1.40× | 4/8 | 8/8 |
| report-Q15-8 | 56.18 | 58.41 | 57.83 | 0.96× | 1.01× | 3/8 | 5/8 |
| composite-hot | 6.05 | 7.58 | 6.74 | 0.93× | 1.15× | 1/8 | 8/8 |
| composite-one | 23.63 | 21.10 | 21.18 | 1.18× | 0.95× | 5/8 | 4/8 |
| composite-wide | 28.95 | 16.72 | 35.85 | 0.81× | 0.49× | 0/8 | 0/8 |
| many-sparse-SNAPPY-group | 18.36 | 16.86 | 17.98 | 1.02× | 0.91× | 5/8 | 1/8 |
| many-dense-SNAPPY-group | 85.11 | 54.22 | 75.82 | 1.10× | 0.73× | 6/8 | 3/8 |
| self-many-exact | 43.35 | 43.52 | 37.32 | 1.13× | 1.29× | 5/8 | 6/8 |
| self-many-group | 45.29 | 42.33 | 47.75 | 0.96× | 0.93× | 2/8 | 1/8 |
| self-dict-group | 3.64 | 5.69 | 4.02 | 0.93× | 1.42× | 3/8 | 8/8 |
| self-hot-group | 13.85 | 22.17 | 13.63 | 0.97× | 1.69× | 3/8 | 8/8 |
| self-spread-group | 12.54 | 18.37 | 11.72 | 1.08× | 1.55× | 7/8 | 8/8 |
| exact-Referer-8 | 130.75 | 145.08 | 142.76 | 0.97× | 1.07× | 2/8 | 6/8 |
| exact-URL-8 | 121.74 | 160.22 | 120.24 | 1.00× | 1.30× | 6/8 | 7/8 |
| Q38 Title ranking | 14.94 | 41.09 | 14.18 | 1.06× | 2.70× | 6/8 | 8/8 |
| Q37 URL ranking | 31.46 | 65.46 | 30.73 | 1.03× | 2.17× | 6/8 | 6/8 |

[probes46b](probes46b.csv)

