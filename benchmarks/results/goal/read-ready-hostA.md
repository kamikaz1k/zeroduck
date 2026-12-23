### read-ready versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 22.10 | 56.63 | 22.14 | 0.96× | 2.80× | 2/4 | 4/4 |
| Q8 grouped count | 16.08 | 45.78 | 16.51 | 0.99× | 2.83× | 2/4 | 4/4 |
| Q37 URL ranking | 39.32 | 85.26 | 51.25 | 0.77× | 1.71× | 0/4 | 4/4 |
| Q38 Title ranking | 22.16 | 46.69 | 26.97 | 0.81× | 1.75× | 0/4 | 4/4 |
| Q5 distinct users | 182.73 | 355.00 | 191.21 | 0.98× | 1.81× | 1/4 | 4/4 |
| Q6 distinct phrases | 382.19 | 703.29 | 374.10 | 1.03× | 1.81× | 2/4 | 4/4 |
| Q13 phrase ranking | 355.92 | 469.08 | 332.78 | 1.00× | 1.36× | 2/4 | 4/4 |
| Q21 URL contains | 1032.39 | 1703.87 | 1077.50 | 0.92× | 1.53× | 2/4 | 4/4 |

[host48-a](host48-a.csv)

