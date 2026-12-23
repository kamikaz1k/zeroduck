### combined44 versus v43 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v43 | DuckDB | Candidate | vs v43 | vs DuckDB | Wins vs v43 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 912.96 | 444.21 | 335.49 | 2.73× | 1.35× | 6/6 | 6/6 |
| report-Q11-100 | 172.93 | 122.11 | 90.34 | 1.97× | 1.32× | 6/6 | 6/6 |
| report-Q14-100 | 1385.19 | 1127.11 | 607.79 | 2.29× | 1.73× | 5/6 | 5/6 |
| report-Q15-100 | 1146.60 | 691.68 | 668.50 | 1.73× | 1.03× | 6/6 | 4/6 |
| Q6 distinct phrases | 331.92 | 480.25 | 339.30 | 1.01× | 1.39× | 3/6 | 6/6 |
| Q13 phrase ranking | 349.06 | 462.75 | 330.25 | 1.04× | 1.28× | 4/6 | 5/6 |
| report-Q9-8 | 71.20 | 33.87 | 31.88 | 2.25× | 1.02× | 6/6 | 5/6 |
| report-Q11-8 | 27.83 | 13.62 | 12.23 | 2.24× | 1.12× | 6/6 | 6/6 |
| report-Q14-8 | 93.49 | 76.82 | 65.65 | 1.42× | 1.17× | 6/6 | 5/6 |
| report-Q15-8 | 91.62 | 66.21 | 63.96 | 1.37× | 0.96× | 6/6 | 3/6 |
| composite-hot | 28.61 | 8.07 | 7.40 | 3.85× | 1.16× | 6/6 | 6/6 |
| composite-one | 108.15 | 18.41 | 26.19 | 4.15× | 0.71× | 6/6 | 0/6 |
| composite-wide | 45.93 | 20.52 | 36.18 | 1.27× | 0.57× | 5/6 | 0/6 |
| composite-sparse | 14.72 | 6.34 | 6.52 | 2.30× | 0.99× | 6/6 | 2/6 |
| pairs-runs | 19.24 | 16.34 | 7.61 | 2.38× | 2.17× | 6/6 | 6/6 |
| pairs-shuffled | 59.82 | 39.16 | 29.04 | 1.96× | 1.39× | 6/6 | 6/6 |

[combined44-pair](combined44-pair.csv)

