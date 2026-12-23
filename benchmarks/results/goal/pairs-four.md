### pair-inline-four versus pair-addr and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-addr | DuckDB | Candidate | vs pair-addr | vs DuckDB | Wins vs pair-addr | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 19.49 | 16.88 | 20.57 | 0.89× | 0.77× | 2/8 | 1/8 |
| pairs-shuffled | 34.31 | 27.00 | 33.90 | 1.00× | 0.81× | 4/8 | 0/8 |
| report-Q9-8 | 49.21 | 32.24 | 51.51 | 0.98× | 0.61× | 3/8 | 0/8 |
| report-Q11-8 | 19.55 | 12.88 | 24.19 | 0.80× | 0.53× | 0/8 | 0/8 |
| report-Q14-8 | 71.08 | 76.12 | 73.84 | 0.96× | 1.04× | 3/8 | 6/8 |
| report-Q15-8 | 73.77 | 69.63 | 70.21 | 0.99× | 0.89× | 4/8 | 2/8 |
| report-Q9-100 | 684.94 | 414.84 | 654.44 | 1.12× | 0.58× | 5/8 | 0/8 |
| report-Q11-100 | 157.66 | 144.03 | 169.95 | 0.95× | 0.86× | 3/8 | 2/8 |
| report-Q14-100 | 855.77 | 1315.44 | 1049.01 | 0.80× | 1.30× | 2/8 | 5/8 |
| report-Q15-100 | 1271.44 | 1345.74 | 1503.55 | 0.88× | 0.96× | 3/8 | 4/8 |

[pairs-direct](pairs-direct.csv)

