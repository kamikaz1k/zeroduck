### group-neighbor versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.51 | 410.00 | 246.15 | 1.02× | 1.63× | 5/8 | 8/8 |
| report-Q9-8 | 27.08 | 30.92 | 26.55 | 1.02× | 1.17× | 8/8 | 8/8 |
| pairs-shuffled | 20.59 | 29.16 | 21.61 | 0.95× | 1.31× | 2/8 | 8/8 |
| pairs-runs | 7.00 | 15.07 | 6.67 | 1.05× | 2.31× | 6/8 | 8/8 |
| Q8 grouped count | 2.90 | 26.61 | 2.88 | 0.99× | 9.17× | 4/8 | 8/8 |
| day-id-group | 2.13 | 52.67 | 2.16 | 0.98× | 23.68× | 3/8 | 8/8 |
| region-id-group | 3.94 | 8.18 | 3.99 | 0.99× | 2.04× | 1/8 | 8/8 |
| refresh-id-group | 8.39 | 89.98 | 8.89 | 0.97× | 10.29× | 2/8 | 8/8 |
| quantity-id-group | 10.40 | 53.64 | 10.38 | 1.00× | 5.16× | 4/8 | 8/8 |
| taxi-id-group | 10.51 | 35.83 | 9.71 | 1.03× | 3.09× | 4/8 | 8/8 |

[group46b](group46b.csv)

