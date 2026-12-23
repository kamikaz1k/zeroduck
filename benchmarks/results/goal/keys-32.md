### keys-32 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 257.59 | 355.28 | 253.46 | 1.03× | 1.40× | 6/10 | 10/10 |
| Q13 phrase ranking | 297.36 | 381.31 | 281.12 | 1.06× | 1.39× | 8/10 | 9/10 |
| report-Q14-100 | 434.84 | 782.94 | 448.71 | 1.02× | 1.73× | 6/10 | 10/10 |
| report-Q15-100 | 454.04 | 564.23 | 426.68 | 1.04× | 1.31× | 7/10 | 9/10 |
| composite-one | 20.01 | 17.57 | 19.40 | 1.03× | 0.91× | 8/10 | 0/10 |
| composite-wide | 31.58 | 18.88 | 37.63 | 0.81× | 0.51× | 2/10 | 0/10 |
| composite-sparse | 6.46 | 6.46 | 6.20 | 1.00× | 1.02× | 5/10 | 5/10 |
| composite-hot | 6.54 | 7.51 | 6.35 | 1.01× | 1.21× | 7/10 | 9/10 |
| distinct-one | 24.47 | 28.17 | 23.23 | 0.99× | 1.21× | 5/10 | 9/10 |
| distinct-hot | 9.52 | 19.61 | 9.78 | 0.99× | 1.95× | 5/10 | 10/10 |
| self-dict-exact | 2.34 | 5.18 | 2.28 | 1.03× | 2.38× | 6/10 | 10/10 |
| self-dict-group | 3.96 | 5.90 | 3.95 | 0.97× | 1.51× | 4/10 | 10/10 |
| self-hot-group | 13.16 | 19.99 | 14.44 | 0.90× | 1.37× | 1/10 | 10/10 |
| self-many-exact | 30.97 | 36.70 | 26.66 | 1.15× | 1.31× | 8/10 | 10/10 |
| self-many-group | 42.04 | 40.36 | 43.92 | 0.96× | 0.90× | 2/10 | 1/10 |
| self-spread-group | 12.64 | 18.72 | 29.51 | 0.43× | 0.64× | 0/10 | 0/10 |
| exact-URL-8 | 125.45 | 148.93 | 122.83 | 1.04× | 1.18× | 6/10 | 10/10 |
| exact-Title-8 | 141.64 | 198.47 | 147.04 | 1.01× | 1.35× | 5/10 | 8/10 |
| exact-Referer-8 | 139.85 | 156.90 | 137.06 | 1.08× | 1.16× | 7/10 | 8/10 |
| phrases8 | 33.52 | 45.40 | 32.31 | 1.03× | 1.39× | 8/10 | 9/10 |
| top8 | 36.65 | 43.96 | 35.91 | 1.01× | 1.24× | 6/10 | 9/10 |
| report-Q11-100 | 64.90 | 121.98 | 73.49 | 0.93× | 1.62× | 2/10 | 10/10 |
| report-Q14-8 | 51.67 | 76.93 | 54.48 | 0.99× | 1.41× | 5/10 | 9/10 |
| report-Q15-8 | 56.04 | 60.97 | 56.44 | 1.01× | 1.06× | 6/10 | 8/10 |

[records46](records46.csv)

