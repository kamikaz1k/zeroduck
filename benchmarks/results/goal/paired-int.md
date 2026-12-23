### pair-repeat versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q8 grouped count | 3.51 | 33.91 | 3.76 | 1.02× | 9.15× | 7/12 | 12/12 |
| taxi-id-group | 8.28 | 26.55 | 8.62 | 0.99× | 3.06× | 6/12 | 12/12 |
| quantity-id-group | 11.77 | 69.18 | 12.66 | 0.99× | 5.63× | 4/12 | 12/12 |
| region-id-group | 4.83 | 9.56 | 4.54 | 1.06× | 2.01× | 9/12 | 12/12 |
| day-id-group | 2.62 | 57.13 | 2.50 | 0.98× | 23.58× | 5/12 | 12/12 |
| distinct-sparse | 7.22 | 7.18 | 7.50 | 0.93× | 0.91× | 4/12 | 4/12 |
| distinct-hot | 10.17 | 19.42 | 11.30 | 0.93× | 1.85× | 3/12 | 11/12 |
| distinct-wide | 15.65 | 19.50 | 16.21 | 1.00× | 1.31× | 6/12 | 12/12 |
| distinct-one | 30.48 | 28.75 | 29.64 | 1.01× | 1.00× | 6/12 | 6/12 |
| report-Q14-8 | 60.02 | 77.04 | 61.45 | 1.01× | 1.28× | 6/12 | 11/12 |
| report-Q11-100 | 87.72 | 119.41 | 77.88 | 1.13× | 1.55× | 9/12 | 12/12 |
| report-Q9-100 | 281.89 | 452.90 | 259.93 | 1.09× | 1.69× | 9/12 | 12/12 |
| report-Q9-8 | 34.31 | 38.42 | 31.10 | 1.10× | 1.17× | 10/12 | 12/12 |
| pairs-shuffled | 24.63 | 31.18 | 24.27 | 0.93× | 1.27× | 3/12 | 10/12 |
| pairs-runs | 7.95 | 16.94 | 6.95 | 1.12× | 2.43× | 12/12 | 12/12 |

[groupbonus](groupbonus.csv)

