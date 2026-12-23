### pair-hash versus pair-addr and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | pair-addr | DuckDB | Candidate | vs pair-addr | vs DuckDB | Wins vs pair-addr | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-runs | 15.56 | 15.01 | 17.02 | 0.91× | 0.88× | 1/8 | 0/8 |
| pairs-shuffled | 36.30 | 29.70 | 32.77 | 1.14× | 0.90× | 6/8 | 2/8 |
| report-Q9-8 | 51.07 | 32.91 | 47.20 | 1.03× | 0.68× | 5/8 | 0/8 |
| report-Q11-8 | 19.23 | 12.28 | 19.06 | 1.00× | 0.65× | 4/8 | 0/8 |
| report-Q14-8 | 84.87 | 89.93 | 78.35 | 1.07× | 1.17× | 6/8 | 6/8 |
| report-Q15-8 | 65.52 | 58.24 | 67.00 | 0.96× | 0.87× | 1/8 | 1/8 |
| report-Q9-100 | 647.13 | 404.16 | 687.43 | 0.94× | 0.60× | 3/8 | 0/8 |
| report-Q11-100 | 150.57 | 111.97 | 146.25 | 1.01× | 0.75× | 5/8 | 0/8 |
| report-Q14-100 | 786.83 | 814.45 | 747.19 | 1.12× | 1.16× | 6/8 | 6/8 |
| report-Q15-100 | 658.10 | 596.84 | 648.15 | 1.05× | 0.96× | 5/8 | 3/8 |

[pairs-size](pairs-size.csv)

