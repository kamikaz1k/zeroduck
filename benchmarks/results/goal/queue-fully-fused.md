### group-direct versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 293.64 | 431.49 | 255.17 | 1.10× | 1.58× | 5/8 | 7/8 |
| report-Q11-100 | 94.84 | 124.81 | 68.99 | 1.37× | 1.91× | 8/8 | 7/8 |
| report-Q14-100 | 711.27 | 811.85 | 441.01 | 1.48× | 1.81× | 8/8 | 8/8 |
| report-Q15-100 | 621.75 | 644.19 | 524.13 | 1.09× | 1.13× | 5/8 | 4/8 |
| Q6 distinct phrases | 275.73 | 379.94 | 259.92 | 1.05× | 1.43× | 7/8 | 8/8 |
| Q13 phrase ranking | 474.73 | 536.27 | 346.63 | 1.11× | 1.41× | 5/8 | 7/8 |
| report-Q9-8 | 30.23 | 33.51 | 28.78 | 1.05× | 1.17× | 8/8 | 8/8 |
| report-Q11-8 | 13.64 | 13.57 | 10.15 | 1.30× | 1.33× | 7/8 | 8/8 |
| report-Q14-8 | 60.26 | 74.12 | 49.20 | 1.22× | 1.49× | 8/8 | 8/8 |
| report-Q15-8 | 69.35 | 59.04 | 56.05 | 1.24× | 1.10× | 6/8 | 7/8 |
| composite-hot | 5.83 | 7.68 | 6.31 | 0.91× | 1.20× | 2/8 | 7/8 |
| composite-one | 25.18 | 17.31 | 20.84 | 1.21× | 0.82× | 8/8 | 1/8 |
| composite-wide | 36.88 | 20.24 | 41.35 | 0.98× | 0.51× | 4/8 | 0/8 |
| composite-sparse | 5.88 | 5.75 | 5.89 | 0.97× | 0.97× | 3/8 | 3/8 |
| pairs-runs | 7.51 | 15.25 | 7.55 | 1.00× | 2.08× | 4/8 | 8/8 |
| pairs-shuffled | 21.71 | 29.18 | 21.47 | 1.05× | 1.36× | 6/8 | 8/8 |
| distinct-one | 27.56 | 27.21 | 23.27 | 1.13× | 1.17× | 7/8 | 6/8 |
| distinct-sparse | 6.56 | 6.26 | 6.39 | 1.03× | 0.96× | 6/8 | 3/8 |
| distinct-hot | 9.07 | 16.88 | 9.43 | 0.95× | 1.80× | 1/8 | 8/8 |
| distinct-wide | 14.32 | 17.73 | 14.92 | 0.91× | 1.27× | 3/8 | 6/8 |
| exact-URL-8 | 135.07 | 158.96 | 176.88 | 0.91× | 1.03× | 3/8 | 4/8 |
| exact-Title-8 | 163.32 | 202.38 | 147.64 | 1.08× | 1.39× | 6/8 | 7/8 |
| self-hot-group | 13.94 | 20.86 | 15.12 | 0.94× | 1.42× | 1/8 | 8/8 |
| self-dict-group | 4.89 | 7.85 | 4.70 | 1.05× | 1.61× | 5/8 | 8/8 |
| self-many-group | 51.90 | 48.14 | 55.22 | 0.93× | 0.91× | 2/8 | 1/8 |
| self-spread-group | 14.07 | 21.46 | 15.57 | 0.91× | 1.34× | 1/8 | 8/8 |

[queue-candidates](queue-candidates.csv)

