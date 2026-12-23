### reducer-ahead versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q8 grouped count | 3.51 | 33.91 | 3.55 | 1.04× | 9.50× | 10/12 | 12/12 |
| taxi-id-group | 8.28 | 26.55 | 8.12 | 1.01× | 3.18× | 7/12 | 12/12 |
| quantity-id-group | 11.77 | 69.18 | 12.22 | 1.01× | 5.38× | 6/12 | 12/12 |
| region-id-group | 4.83 | 9.56 | 4.88 | 0.98× | 1.92× | 5/12 | 12/12 |
| day-id-group | 2.62 | 57.13 | 2.46 | 1.08× | 23.80× | 8/12 | 12/12 |
| distinct-sparse | 7.22 | 7.18 | 7.28 | 0.92× | 0.96× | 3/12 | 5/12 |
| distinct-hot | 10.17 | 19.42 | 10.21 | 0.96× | 1.89× | 4/12 | 12/12 |
| distinct-wide | 15.65 | 19.50 | 14.41 | 1.14× | 1.41× | 9/12 | 12/12 |
| distinct-one | 30.48 | 28.75 | 30.91 | 1.03× | 0.98× | 8/12 | 6/12 |
| report-Q14-8 | 60.02 | 77.04 | 61.93 | 0.99× | 1.21× | 5/12 | 12/12 |
| report-Q11-100 | 87.72 | 119.41 | 86.77 | 1.01× | 1.33× | 7/12 | 12/12 |
| report-Q9-100 | 281.89 | 452.90 | 266.53 | 1.05× | 1.63× | 8/12 | 11/12 |
| report-Q9-8 | 34.31 | 38.42 | 35.22 | 1.01× | 1.08× | 6/12 | 9/12 |
| pairs-shuffled | 24.63 | 31.18 | 22.40 | 1.03× | 1.39× | 8/12 | 10/12 |
| pairs-runs | 7.95 | 16.94 | 7.58 | 1.03× | 2.22× | 7/12 | 12/12 |

[groupbonus](groupbonus.csv)

