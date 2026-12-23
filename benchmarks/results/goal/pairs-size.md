### pair-half versus pair-addr and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-addr | DuckDB | Candidate | vs pair-addr | vs DuckDB | Wins vs pair-addr | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 15.56 | 15.01 | 14.76 | 1.05× | 1.02× | 7/8 | 5/8 |
| pairs-shuffled | 36.30 | 29.70 | 32.12 | 1.11× | 0.95× | 7/8 | 3/8 |
| report-Q9-8 | 51.07 | 32.91 | 47.82 | 1.04× | 0.69× | 7/8 | 0/8 |
| report-Q11-8 | 19.23 | 12.28 | 19.00 | 1.00× | 0.64× | 5/8 | 0/8 |
| report-Q14-8 | 84.87 | 89.93 | 76.97 | 1.05× | 1.19× | 5/8 | 7/8 |
| report-Q15-8 | 65.52 | 58.24 | 67.35 | 0.97× | 0.84× | 1/8 | 0/8 |
| report-Q9-100 | 647.13 | 404.16 | 627.12 | 1.07× | 0.61× | 5/8 | 0/8 |
| report-Q11-100 | 150.57 | 111.97 | 142.43 | 1.02× | 0.77× | 6/8 | 0/8 |
| report-Q14-100 | 786.83 | 814.45 | 670.03 | 1.13× | 1.18× | 8/8 | 8/8 |
| report-Q15-100 | 658.10 | 596.84 | 779.53 | 0.89× | 0.87× | 0/8 | 1/8 |

[pairs-size](pairs-size.csv)

