### pair-inline versus pair-addr and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-addr | DuckDB | Candidate | vs pair-addr | vs DuckDB | Wins vs pair-addr | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 19.49 | 16.88 | 22.54 | 0.91× | 0.79× | 3/8 | 1/8 |
| pairs-shuffled | 34.31 | 27.00 | 36.22 | 0.92× | 0.74× | 2/8 | 0/8 |
| report-Q9-8 | 49.21 | 32.24 | 75.88 | 0.67× | 0.42× | 0/8 | 0/8 |
| report-Q11-8 | 19.55 | 12.88 | 19.29 | 1.02× | 0.67× | 6/8 | 0/8 |
| report-Q14-8 | 71.08 | 76.12 | 87.50 | 0.78× | 0.86× | 0/8 | 0/8 |
| report-Q15-8 | 73.77 | 69.63 | 77.55 | 0.93× | 0.81× | 3/8 | 2/8 |
| report-Q9-100 | 684.94 | 414.84 | 754.68 | 0.90× | 0.53× | 2/8 | 0/8 |
| report-Q11-100 | 157.66 | 144.03 | 182.17 | 0.89× | 0.72× | 2/8 | 0/8 |
| report-Q14-100 | 855.77 | 1315.44 | 849.57 | 0.96× | 1.35× | 4/8 | 7/8 |
| report-Q15-100 | 1271.44 | 1345.74 | 1502.42 | 1.13× | 0.86× | 6/8 | 3/8 |

[pairs-direct](pairs-direct.csv)

