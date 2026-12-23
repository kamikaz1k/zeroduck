### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.36 | 429.35 | 254.17 | 1.05× | 1.64× | 12/20 | 20/20 |
| report-Q9-100 | 250.06 | 469.92 | 225.54 | 1.07× | 2.04× | 14/20 | 20/20 |
| report-Q11-100 | 53.22 | 133.21 | 53.27 | 0.96× | 2.40× | 7/20 | 19/20 |
| report-Q14-100 | 488.18 | 1012.46 | 391.07 | 1.23× | 2.73× | 15/20 | 20/20 |
| report-Q15-100 | 367.87 | 642.00 | 367.05 | 1.02× | 1.80× | 10/20 | 18/20 |
| Q5 distinct users | 104.83 | 323.15 | 114.98 | 0.95× | 2.83× | 8/20 | 20/20 |
| Q13 phrase ranking | 292.71 | 476.17 | 268.14 | 1.07× | 1.77× | 12/20 | 18/20 |
| Q37 URL ranking | 28.09 | 63.07 | 28.69 | 1.02× | 2.16× | 12/20 | 20/20 |
| Q38 Title ranking | 12.93 | 34.55 | 12.98 | 1.00× | 2.62× | 10/20 | 20/20 |
| phrases8 | 29.06 | 38.56 | 30.06 | 0.97× | 1.26× | 9/20 | 19/20 |
| exact-URL-8 | 112.07 | 165.23 | 114.60 | 0.99× | 1.40× | 9/20 | 16/20 |
| exact-Title-8 | 128.42 | 194.63 | 134.32 | 0.96× | 1.40× | 8/20 | 19/20 |
| exact-Referer-8 | 113.03 | 165.90 | 120.18 | 0.97× | 1.34× | 7/20 | 18/20 |
| exact-MobilePhoneModel-8 | 1.29 | 5.50 | 1.33 | 1.00× | 4.07× | 10/20 | 20/20 |
| exact-SearchPhrase-8 | 28.89 | 38.58 | 31.47 | 0.99× | 1.22× | 8/20 | 18/20 |
| self-many-exact | 29.76 | 40.03 | 33.82 | 0.92× | 1.18× | 6/20 | 18/20 |
| self-hot-exact | 8.71 | 17.20 | 9.37 | 0.93× | 1.82× | 0/20 | 20/20 |
| self-spread-exact | 9.23 | 19.96 | 10.56 | 0.94× | 1.92× | 5/20 | 20/20 |
| self-dict-exact | 2.28 | 5.21 | 2.26 | 1.00× | 2.24× | 10/20 | 20/20 |
| short-variable-exact | 4.94 | 5.80 | 6.14 | 1.06× | 1.17× | 13/20 | 15/20 |
| short-collisions-exact | 3.09 | 3.34 | 2.86 | 1.00× | 1.17× | 10/20 | 13/20 |
| equal-none-border-exact | 4.05 | 5.08 | 4.61 | 0.94× | 1.12× | 5/20 | 13/20 |
| equal-snappy-longer-exact | 10.01 | 14.46 | 10.05 | 1.00× | 1.34× | 10/20 | 18/20 |
| large-4-exact | 56.52 | 42.43 | 56.86 | 1.01× | 0.76× | 11/20 | 4/20 |
| large-17-exact | 366.87 | 205.79 | 324.86 | 1.15× | 0.61× | 16/20 | 1/20 |
| pairs-shuffled | 22.55 | 31.24 | 20.31 | 1.07× | 1.43× | 13/20 | 17/20 |
| pairs-taxi | 170.75 | 95.37 | 163.75 | 1.08× | 0.59× | 13/20 | 0/20 |

[blendhelper48-a](blendhelper48-a.csv)

