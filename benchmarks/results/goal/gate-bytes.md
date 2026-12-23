### private-gate versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-one | 30.60 | 25.40 | 30.53 | 0.95× | 0.73× | 2/8 | 1/8 |
| composite-wide | 34.14 | 19.58 | 32.09 | 1.03× | 0.58× | 5/8 | 0/8 |
| composite-hot | 5.53 | 8.02 | 6.07 | 0.93× | 1.35× | 2/8 | 8/8 |
| composite-sparse | 7.55 | 6.78 | 5.77 | 1.26× | 1.17× | 8/8 | 8/8 |
| report-Q11-8 | 12.30 | 13.91 | 12.16 | 1.01× | 1.14× | 5/8 | 8/8 |
| report-Q14-8 | 71.26 | 100.10 | 68.55 | 1.07× | 1.40× | 5/8 | 8/8 |
| report-Q15-8 | 74.86 | 77.26 | 61.39 | 1.04× | 1.25× | 7/8 | 5/8 |
| phrases8 | 32.33 | 38.02 | 29.63 | 1.08× | 1.23× | 7/8 | 7/8 |
| top8 | 39.23 | 42.05 | 34.13 | 1.14× | 1.23× | 8/8 | 8/8 |
| self-many-exact | 35.62 | 37.18 | 33.99 | 1.05× | 1.09× | 6/8 | 6/8 |
| self-many-group | 51.01 | 45.06 | 50.44 | 1.01× | 0.86× | 4/8 | 0/8 |
| exact-URL-8 | 130.21 | 152.08 | 112.82 | 1.18× | 1.33× | 7/8 | 8/8 |
| exact-Title-8 | 141.48 | 172.98 | 128.09 | 1.08× | 1.40× | 8/8 | 8/8 |
| exact-Referer-8 | 151.78 | 175.22 | 118.37 | 1.18× | 1.32× | 6/8 | 6/8 |
| report-Q11-100 | 89.15 | 117.85 | 88.88 | 0.99× | 1.30× | 3/8 | 8/8 |
| report-Q14-100 | 565.20 | 841.64 | 564.32 | 1.00× | 1.49× | 4/8 | 7/8 |
| report-Q15-100 | 548.36 | 672.23 | 567.33 | 1.04× | 1.20× | 5/8 | 7/8 |
| Q6 distinct phrases | 278.07 | 452.66 | 268.19 | 1.06× | 1.55× | 7/8 | 8/8 |
| Q13 phrase ranking | 330.34 | 429.78 | 316.63 | 1.04× | 1.36× | 6/8 | 8/8 |

[direct-refs](direct-refs.csv)

