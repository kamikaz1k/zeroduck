### keys-56 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 257.59 | 355.28 | 251.05 | 1.02× | 1.42× | 7/10 | 10/10 |
| Q13 phrase ranking | 297.36 | 381.31 | 285.75 | 1.04× | 1.36× | 7/10 | 9/10 |
| report-Q14-100 | 434.84 | 782.94 | 459.19 | 1.00× | 1.79× | 5/10 | 10/10 |
| report-Q15-100 | 454.04 | 564.23 | 451.08 | 1.02× | 1.24× | 6/10 | 10/10 |
| composite-one | 20.01 | 17.57 | 20.30 | 1.00× | 0.86× | 5/10 | 0/10 |
| composite-wide | 31.58 | 18.88 | 31.29 | 0.89× | 0.58× | 4/10 | 0/10 |
| composite-sparse | 6.46 | 6.46 | 6.38 | 0.94× | 0.98× | 3/10 | 4/10 |
| composite-hot | 6.54 | 7.51 | 6.35 | 1.02× | 1.20× | 7/10 | 9/10 |
| distinct-one | 24.47 | 28.17 | 24.79 | 1.02× | 1.19× | 6/10 | 9/10 |
| distinct-hot | 9.52 | 19.61 | 9.43 | 1.00× | 1.99× | 5/10 | 10/10 |
| self-dict-exact | 2.34 | 5.18 | 2.23 | 1.05× | 2.32× | 6/10 | 10/10 |
| self-dict-group | 3.96 | 5.90 | 3.70 | 1.01× | 1.57× | 5/10 | 10/10 |
| self-hot-group | 13.16 | 19.99 | 13.84 | 0.93× | 1.39× | 2/10 | 10/10 |
| self-many-exact | 30.97 | 36.70 | 30.19 | 1.02× | 1.19× | 8/10 | 9/10 |
| self-many-group | 42.04 | 40.36 | 42.45 | 0.99× | 0.92× | 5/10 | 1/10 |
| self-spread-group | 12.64 | 18.72 | 17.62 | 0.71× | 1.04× | 0/10 | 9/10 |
| exact-URL-8 | 125.45 | 148.93 | 124.21 | 1.03× | 1.15× | 6/10 | 10/10 |
| exact-Title-8 | 141.64 | 198.47 | 186.74 | 0.86× | 1.20× | 3/10 | 6/10 |
| exact-Referer-8 | 139.85 | 156.90 | 144.92 | 1.06× | 1.14× | 6/10 | 9/10 |
| phrases8 | 33.52 | 45.40 | 33.55 | 0.98× | 1.31× | 4/10 | 9/10 |
| top8 | 36.65 | 43.96 | 37.75 | 0.97× | 1.19× | 4/10 | 10/10 |
| report-Q11-100 | 64.90 | 121.98 | 64.93 | 1.01× | 1.81× | 7/10 | 10/10 |
| report-Q14-8 | 51.67 | 76.93 | 52.70 | 0.97× | 1.51× | 4/10 | 10/10 |
| report-Q15-8 | 56.04 | 60.97 | 55.35 | 0.99× | 1.06× | 4/10 | 8/10 |

[records46](records46.csv)

