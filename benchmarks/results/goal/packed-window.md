### id-window versus v44 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v44 | DuckDB | Candidate | vs v44 | vs DuckDB | Wins vs v44 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 265.90 | 428.02 | 292.38 | 0.90× | 1.54× | 5/12 | 10/12 |
| pairs-runs | 7.24 | 15.49 | 7.29 | 1.00× | 2.16× | 6/12 | 12/12 |
| pairs-shuffled | 21.10 | 28.81 | 21.33 | 1.00× | 1.34× | 7/12 | 12/12 |
| report-Q9-8 | 30.55 | 32.40 | 32.43 | 1.01× | 1.02× | 7/12 | 7/12 |
| report-Q11-8 | 12.02 | 14.48 | 12.84 | 0.98× | 1.14× | 5/12 | 10/12 |
| report-Q11-100 | 86.03 | 118.93 | 85.23 | 1.01× | 1.37× | 7/12 | 11/12 |
| report-Q14-8 | 59.56 | 73.27 | 59.12 | 1.00× | 1.24× | 8/12 | 12/12 |
| report-Q15-8 | 62.69 | 57.48 | 61.75 | 1.01× | 0.92× | 10/12 | 3/12 |
| distinct-hot | 9.36 | 17.90 | 9.40 | 0.98× | 1.88× | 5/12 | 12/12 |
| distinct-one | 26.27 | 26.79 | 26.46 | 1.00× | 1.00× | 3/12 | 6/12 |
| distinct-sparse | 6.43 | 6.31 | 6.45 | 1.01× | 0.96× | 7/12 | 5/12 |
| distinct-wide | 12.51 | 15.92 | 13.65 | 0.93× | 1.20× | 4/12 | 11/12 |
| Q8 grouped count | 2.92 | 26.75 | 3.08 | 0.97× | 8.90× | 3/12 | 12/12 |
| Q2 count | 3.30 | 25.74 | 3.35 | 1.00× | 7.65× | 7/12 | 12/12 |
| day-id-count | 2.89 | 26.28 | 3.19 | 0.94× | 8.56× | 3/12 | 12/12 |
| refresh-id-count | 7.92 | 48.11 | 8.13 | 1.00× | 5.73× | 5/12 | 12/12 |
| quantity-id-count | 2.74 | 46.28 | 2.85 | 0.96× | 16.06× | 3/12 | 12/12 |
| quantity-id-group | 10.40 | 53.25 | 10.44 | 1.00× | 5.07× | 4/12 | 12/12 |
| taxi-id-count | 3.98 | 22.75 | 3.60 | 0.96× | 6.39× | 3/12 | 12/12 |
| taxi-id-group | 7.18 | 22.49 | 7.23 | 0.99× | 3.15× | 3/12 | 12/12 |
| region-id-count | 2.10 | 5.41 | 2.10 | 1.00× | 2.56× | 7/12 | 12/12 |
| region-id-group | 4.08 | 7.82 | 4.09 | 1.00× | 1.93× | 6/12 | 12/12 |
| phrases8 | 32.62 | 37.70 | 32.28 | 1.00× | 1.12× | 5/12 | 10/12 |
| top8 | 36.58 | 38.75 | 35.78 | 1.02× | 1.07× | 10/12 | 12/12 |

[compact-groups](compact-groups.csv)

