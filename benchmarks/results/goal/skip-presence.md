### pair-unbiased versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-100 | 90.21 | 126.57 | 93.98 | 0.94× | 1.36× | 1/8 | 8/8 |
| report-Q14-100 | 661.11 | 1063.47 | 684.85 | 0.92× | 1.54× | 4/8 | 8/8 |
| report-Q15-100 | 717.06 | 713.73 | 578.82 | 1.04× | 1.23× | 4/8 | 6/8 |
| report-Q9-8 | 30.96 | 33.67 | 30.60 | 0.98× | 1.06× | 3/8 | 8/8 |
| report-Q11-8 | 12.63 | 13.38 | 13.30 | 0.99× | 1.03× | 4/8 | 4/8 |
| report-Q14-8 | 66.79 | 88.59 | 64.81 | 1.02× | 1.28× | 4/8 | 7/8 |
| report-Q15-8 | 66.93 | 66.26 | 64.94 | 1.03× | 0.95× | 5/8 | 3/8 |
| pairs-runs | 8.03 | 17.07 | 9.65 | 0.90× | 1.85× | 0/8 | 7/8 |
| pairs-shuffled | 24.31 | 38.21 | 25.76 | 0.97× | 1.32× | 3/8 | 8/8 |
| composite-hot | 6.11 | 7.99 | 5.99 | 1.04× | 1.30× | 5/8 | 8/8 |
| composite-sparse | 6.51 | 5.95 | 6.21 | 1.05× | 0.95× | 5/8 | 3/8 |
| composite-wide | 35.97 | 21.12 | 34.28 | 1.03× | 0.62× | 5/8 | 0/8 |
| composite-one | 26.79 | 19.75 | 27.78 | 1.04× | 0.68× | 4/8 | 0/8 |

[sparse44](sparse44.csv)

