### queue-rows versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q13 phrase ranking | 297.21 | 377.76 | 300.86 | 1.00× | 1.24× | 3/8 | 8/8 |
| Q6 distinct phrases | 329.94 | 434.32 | 512.39 | 0.83× | 0.84× | 4/8 | 3/8 |
| report-Q15-100 | 604.66 | 671.11 | 464.79 | 1.27× | 1.39× | 8/8 | 8/8 |
| report-Q14-100 | 611.51 | 909.40 | 549.24 | 1.02× | 1.67× | 6/8 | 8/8 |
| report-Q11-100 | 83.94 | 114.77 | 83.53 | 1.01× | 1.35× | 6/8 | 8/8 |
| top8 | 36.07 | 41.28 | 35.89 | 1.02× | 1.17× | 6/8 | 8/8 |
| phrases8 | 50.77 | 47.84 | 36.99 | 1.08× | 1.32× | 4/8 | 6/8 |
| exact-Referer-8 | 137.72 | 150.15 | 137.31 | 0.99× | 1.04× | 4/8 | 5/8 |
| exact-Title-8 | 149.84 | 176.68 | 138.90 | 1.00× | 1.29× | 4/8 | 8/8 |
| exact-URL-8 | 134.54 | 138.64 | 131.43 | 1.00× | 1.05× | 4/8 | 6/8 |
| self-spread-group | 13.90 | 18.62 | 14.57 | 0.95× | 1.33× | 1/8 | 8/8 |
| self-many-group | 46.94 | 44.34 | 48.56 | 0.98× | 0.91× | 3/8 | 2/8 |
| self-many-exact | 32.78 | 37.26 | 33.58 | 0.93× | 1.06× | 3/8 | 5/8 |
| self-hot-group | 14.06 | 20.88 | 14.80 | 0.91× | 1.42× | 1/8 | 8/8 |
| self-dict-group | 4.90 | 8.93 | 5.16 | 0.93× | 1.77× | 3/8 | 8/8 |
| self-dict-exact | 2.06 | 5.08 | 2.11 | 0.98× | 2.35× | 2/8 | 8/8 |
| distinct-hot | 9.35 | 18.77 | 9.89 | 0.96× | 1.89× | 2/8 | 8/8 |
| distinct-one | 27.46 | 26.89 | 25.83 | 1.04× | 1.05× | 7/8 | 6/8 |
| composite-hot | 7.17 | 8.61 | 7.48 | 0.97× | 1.18× | 4/8 | 7/8 |
| composite-sparse | 6.43 | 6.04 | 6.58 | 1.03× | 0.92× | 5/8 | 0/8 |
| composite-wide | 31.84 | 18.17 | 30.98 | 1.07× | 0.62× | 7/8 | 1/8 |
| composite-one | 26.08 | 18.23 | 24.72 | 1.02× | 0.73× | 4/8 | 0/8 |
| report-Q15-8 | 62.46 | 61.31 | 51.86 | 1.16× | 1.19× | 8/8 | 8/8 |
| report-Q14-8 | 58.83 | 73.28 | 49.00 | 1.18× | 1.47× | 8/8 | 8/8 |

[queue-return](queue-return.csv)

