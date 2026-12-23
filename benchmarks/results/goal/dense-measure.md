### pair-dense versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 265.90 | 428.02 | 247.66 | 1.04× | 1.69× | 8/12 | 12/12 |
| pairs-runs | 7.24 | 15.49 | 7.29 | 1.00× | 2.12× | 6/12 | 12/12 |
| pairs-shuffled | 21.10 | 28.81 | 21.58 | 0.98× | 1.31× | 5/12 | 12/12 |
| report-Q9-8 | 30.55 | 32.40 | 28.63 | 1.08× | 1.13× | 10/12 | 11/12 |
| report-Q11-8 | 12.02 | 14.48 | 10.73 | 1.14× | 1.31× | 12/12 | 12/12 |
| report-Q11-100 | 86.03 | 118.93 | 68.96 | 1.29× | 1.86× | 11/12 | 12/12 |
| report-Q14-8 | 59.56 | 73.27 | 58.18 | 1.03× | 1.29× | 10/12 | 12/12 |
| report-Q15-8 | 62.69 | 57.48 | 61.84 | 1.01× | 0.93× | 8/12 | 2/12 |
| distinct-hot | 9.36 | 17.90 | 9.41 | 0.99× | 1.89× | 6/12 | 12/12 |
| distinct-one | 26.27 | 26.79 | 26.69 | 0.97× | 0.98× | 3/12 | 4/12 |
| distinct-sparse | 6.43 | 6.31 | 6.74 | 0.98× | 0.90× | 3/12 | 2/12 |
| distinct-wide | 12.51 | 15.92 | 14.24 | 0.96× | 1.27× | 4/12 | 9/12 |
| Q8 grouped count | 2.92 | 26.75 | 3.14 | 0.95× | 8.70× | 2/12 | 12/12 |
| Q2 count | 3.30 | 25.74 | 3.36 | 0.99× | 7.52× | 3/12 | 12/12 |
| day-id-count | 2.89 | 26.28 | 3.00 | 0.93× | 8.80× | 3/12 | 12/12 |
| refresh-id-count | 7.92 | 48.11 | 8.71 | 0.97× | 5.56× | 3/12 | 12/12 |
| quantity-id-count | 2.74 | 46.28 | 2.98 | 0.96× | 15.51× | 3/12 | 12/12 |
| quantity-id-group | 10.40 | 53.25 | 11.87 | 0.90× | 4.66× | 2/12 | 12/12 |
| taxi-id-count | 3.98 | 22.75 | 4.29 | 0.90× | 6.17× | 3/12 | 12/12 |
| taxi-id-group | 7.18 | 22.49 | 7.27 | 0.99× | 3.08× | 2/12 | 12/12 |
| region-id-count | 2.10 | 5.41 | 2.18 | 1.00× | 2.51× | 6/12 | 12/12 |
| region-id-group | 4.08 | 7.82 | 4.11 | 0.98× | 1.93× | 3/12 | 12/12 |
| phrases8 | 32.62 | 37.70 | 32.49 | 1.00× | 1.15× | 6/12 | 11/12 |
| top8 | 36.58 | 38.75 | 36.26 | 1.00× | 1.03× | 7/12 | 10/12 |

[compact-groups](compact-groups.csv)

