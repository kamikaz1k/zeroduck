### group-pass versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| taxi-id-group | 7.27 | 23.70 | 7.42 | 0.97× | 3.19× | 2/12 | 12/12 |
| quantity-id-group | 10.39 | 54.94 | 10.67 | 0.99× | 5.17× | 3/12 | 12/12 |
| refresh-id-group | 8.76 | 93.45 | 9.52 | 0.93× | 9.99× | 2/12 | 12/12 |
| region-id-group | 3.97 | 8.12 | 4.06 | 0.97× | 1.90× | 3/12 | 12/12 |
| day-id-group | 2.28 | 53.62 | 2.58 | 0.93× | 21.46× | 3/12 | 12/12 |
| Q8 grouped count | 2.87 | 26.56 | 2.97 | 0.97× | 9.02× | 4/12 | 12/12 |
| pairs-runs | 7.63 | 15.97 | 6.80 | 1.08× | 2.29× | 9/12 | 12/12 |
| pairs-shuffled | 20.39 | 27.18 | 21.51 | 0.96× | 1.28× | 1/12 | 12/12 |
| report-Q9-8 | 26.92 | 35.13 | 26.33 | 1.02× | 1.31× | 9/12 | 12/12 |
| report-Q9-100 | 234.35 | 416.16 | 225.95 | 1.04× | 1.78× | 10/12 | 12/12 |

[group46a](group46a.csv)

