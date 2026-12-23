### pair-cache versus v43 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v43 | DuckDB | Candidate | vs v43 | vs DuckDB | Wins vs v43 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q14-100 | 1384.14 | 1391.56 | 562.62 | 2.26× | 1.72× | 5/6 | 6/6 |
| report-Q11-100 | 227.53 | 193.69 | 136.20 | 1.81× | 1.46× | 6/6 | 5/6 |
| report-Q9-100 | 997.11 | 557.38 | 348.83 | 2.83× | 1.62× | 6/6 | 6/6 |
| report-Q14-8 | 103.32 | 89.00 | 73.26 | 1.56× | 1.27× | 5/6 | 5/6 |
| report-Q11-8 | 30.06 | 17.06 | 18.27 | 1.69× | 1.00× | 6/6 | 3/6 |
| report-Q9-8 | 85.14 | 47.37 | 46.61 | 1.63× | 0.96× | 6/6 | 2/6 |
| pairs-shuffled | 47.54 | 39.96 | 33.12 | 1.66× | 1.07× | 5/6 | 3/6 |
| pairs-runs | 18.07 | 14.70 | 6.98 | 2.68× | 2.10× | 6/6 | 6/6 |

[pair-guard](pair-guard.csv)

