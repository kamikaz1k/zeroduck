### group-pass versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.51 | 410.00 | 236.63 | 1.06× | 1.73× | 6/8 | 8/8 |
| report-Q9-8 | 27.08 | 30.92 | 26.73 | 1.02× | 1.17× | 7/8 | 8/8 |
| pairs-shuffled | 20.59 | 29.16 | 21.56 | 0.94× | 1.28× | 2/8 | 8/8 |
| pairs-runs | 7.00 | 15.07 | 6.41 | 1.09× | 2.37× | 8/8 | 8/8 |
| Q8 grouped count | 2.90 | 26.61 | 3.10 | 0.95× | 9.21× | 3/8 | 8/8 |
| day-id-group | 2.13 | 52.67 | 2.19 | 0.94× | 24.31× | 3/8 | 8/8 |
| region-id-group | 3.94 | 8.18 | 4.01 | 0.99× | 2.02× | 0/8 | 8/8 |
| refresh-id-group | 8.39 | 89.98 | 9.08 | 0.97× | 10.07× | 2/8 | 8/8 |
| quantity-id-group | 10.40 | 53.64 | 10.45 | 1.00× | 5.12× | 2/8 | 8/8 |
| taxi-id-group | 10.51 | 35.83 | 8.97 | 1.07× | 3.46× | 6/8 | 8/8 |

[group46b](group46b.csv)

