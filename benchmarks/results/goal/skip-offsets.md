### pair-skip versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q11-100 | 90.21 | 126.57 | 78.19 | 1.22× | 1.75× | 7/8 | 8/8 |
| report-Q14-100 | 661.11 | 1063.47 | 674.10 | 0.93× | 1.47× | 4/8 | 8/8 |
| report-Q15-100 | 717.06 | 713.73 | 617.32 | 0.99× | 1.15× | 4/8 | 5/8 |
| report-Q9-8 | 30.96 | 33.67 | 30.87 | 0.99× | 1.07× | 4/8 | 8/8 |
| report-Q11-8 | 12.63 | 13.38 | 11.04 | 1.20× | 1.23× | 6/8 | 7/8 |
| report-Q14-8 | 66.79 | 88.59 | 68.63 | 1.06× | 1.27× | 5/8 | 8/8 |
| report-Q15-8 | 66.93 | 66.26 | 70.52 | 0.94× | 0.93× | 3/8 | 3/8 |
| pairs-runs | 8.03 | 17.07 | 8.34 | 0.97× | 2.03× | 3/8 | 8/8 |
| pairs-shuffled | 24.31 | 38.21 | 26.30 | 0.96× | 1.41× | 3/8 | 7/8 |
| composite-hot | 6.11 | 7.99 | 6.44 | 0.95× | 1.23× | 3/8 | 8/8 |
| composite-sparse | 6.51 | 5.95 | 6.17 | 1.05× | 0.97× | 7/8 | 1/8 |
| composite-wide | 35.97 | 21.12 | 33.48 | 1.05× | 0.63× | 5/8 | 1/8 |
| composite-one | 26.79 | 19.75 | 26.12 | 1.04× | 0.77× | 6/8 | 0/8 |

[sparse44](sparse44.csv)

