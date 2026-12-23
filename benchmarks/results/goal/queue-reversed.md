### key-pipeline versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q13 phrase ranking | 297.21 | 377.76 | 296.39 | 1.00× | 1.25× | 4/8 | 7/8 |
| Q6 distinct phrases | 329.94 | 434.32 | 286.16 | 1.09× | 1.43× | 7/8 | 6/8 |
| report-Q15-100 | 604.66 | 671.11 | 553.66 | 0.98× | 1.19× | 4/8 | 6/8 |
| report-Q14-100 | 611.51 | 909.40 | 502.50 | 1.21× | 1.72× | 6/8 | 8/8 |
| report-Q11-100 | 83.94 | 114.77 | 87.39 | 1.00× | 1.32× | 4/8 | 8/8 |
| top8 | 36.07 | 41.28 | 35.39 | 1.05× | 1.20× | 8/8 | 8/8 |
| phrases8 | 50.77 | 47.84 | 41.70 | 1.11× | 1.34× | 5/8 | 6/8 |
| exact-Referer-8 | 137.72 | 150.15 | 136.11 | 1.01× | 1.09× | 4/8 | 7/8 |
| exact-Title-8 | 149.84 | 176.68 | 147.31 | 0.99× | 1.26× | 4/8 | 7/8 |
| exact-URL-8 | 134.54 | 138.64 | 124.85 | 1.03× | 1.05× | 5/8 | 6/8 |
| self-spread-group | 13.90 | 18.62 | 13.22 | 1.01× | 1.46× | 5/8 | 8/8 |
| self-many-group | 46.94 | 44.34 | 48.61 | 0.93× | 0.86× | 1/8 | 1/8 |
| self-many-exact | 32.78 | 37.26 | 33.29 | 0.99× | 1.14× | 4/8 | 8/8 |
| self-hot-group | 14.06 | 20.88 | 14.97 | 0.98× | 1.44× | 4/8 | 8/8 |
| self-dict-group | 4.90 | 8.93 | 4.70 | 1.01× | 1.86× | 4/8 | 8/8 |
| self-dict-exact | 2.06 | 5.08 | 2.15 | 0.96× | 2.29× | 2/8 | 8/8 |
| distinct-hot | 9.35 | 18.77 | 9.88 | 0.98× | 1.90× | 4/8 | 8/8 |
| distinct-one | 27.46 | 26.89 | 22.83 | 1.22× | 1.19× | 7/8 | 7/8 |
| composite-hot | 7.17 | 8.61 | 7.45 | 1.06× | 1.24× | 5/8 | 7/8 |
| composite-sparse | 6.43 | 6.04 | 6.41 | 0.98× | 0.92× | 3/8 | 0/8 |
| composite-wide | 31.84 | 18.17 | 32.00 | 0.95× | 0.56× | 2/8 | 2/8 |
| composite-one | 26.08 | 18.23 | 22.40 | 1.16× | 0.85× | 7/8 | 0/8 |
| report-Q15-8 | 62.46 | 61.31 | 54.63 | 1.13× | 1.11× | 8/8 | 7/8 |
| report-Q14-8 | 58.83 | 73.28 | 51.07 | 1.13× | 1.38× | 6/8 | 8/8 |

[queue-return](queue-return.csv)

