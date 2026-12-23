### read-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q2 count | 22.10 | 56.63 | 23.17 | 0.92× | 2.73× | 1/4 | 4/4 |
| Q8 grouped count | 16.08 | 45.78 | 17.10 | 0.94× | 2.71× | 0/4 | 4/4 |
| Q37 URL ranking | 39.32 | 85.26 | 40.17 | 0.97× | 2.04× | 2/4 | 4/4 |
| Q38 Title ranking | 22.16 | 46.69 | 21.87 | 1.03× | 2.14× | 3/4 | 4/4 |
| Q5 distinct users | 182.73 | 355.00 | 208.11 | 0.92× | 1.77× | 1/4 | 4/4 |
| Q6 distinct phrases | 382.19 | 703.29 | 348.50 | 0.95× | 1.79× | 1/4 | 4/4 |
| Q13 phrase ranking | 355.92 | 469.08 | 334.38 | 1.05× | 1.40× | 3/4 | 4/4 |
| Q21 URL contains | 1032.39 | 1703.87 | 1000.78 | 1.03× | 1.71× | 3/4 | 4/4 |

[host48-a](host48-a.csv)

