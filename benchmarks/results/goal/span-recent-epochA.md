### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 228.43 | 444.02 | 235.06 | 1.00× | 1.85× | 4/8 | 8/8 |
| report-Q9-8 | 26.47 | 35.31 | 26.79 | 1.03× | 1.29× | 6/8 | 8/8 |
| report-Q14-8 | 54.73 | 104.53 | 53.39 | 1.04× | 1.71× | 6/8 | 8/8 |
| report-Q11-8 | 10.58 | 13.06 | 10.16 | 1.09× | 1.39× | 6/8 | 8/8 |
| pairs-refresh | 25.45 | 36.44 | 20.87 | 1.30× | 1.64× | 7/8 | 8/8 |
| pairs-taxi | 164.84 | 97.19 | 80.75 | 2.07× | 1.21× | 8/8 | 6/8 |
| pairs-engine | 19.92 | 37.27 | 18.44 | 1.08× | 1.85× | 8/8 | 8/8 |
| pairs-runs | 7.27 | 15.57 | 7.29 | 0.99× | 2.11× | 3/8 | 8/8 |
| pairs-shuffled | 26.35 | 29.51 | 22.26 | 1.02× | 1.44× | 5/8 | 7/8 |
| pairs-regions | 25.32 | 21.91 | 24.23 | 1.17× | 0.86× | 7/8 | 2/8 |
| pairs-counter | 15.99 | 35.29 | 16.56 | 1.01× | 2.03× | 4/8 | 8/8 |
| pairs-quantity | 591.16 | 536.10 | 615.03 | 0.99× | 0.91× | 4/8 | 2/8 |
| distinct-hot | 9.34 | 19.93 | 9.78 | 1.00× | 1.95× | 4/8 | 8/8 |
| distinct-sparse | 5.59 | 6.11 | 5.89 | 0.97× | 1.06× | 3/8 | 5/8 |
| distinct-wide | 9.50 | 19.92 | 11.01 | 0.94× | 1.83× | 2/8 | 7/8 |
| distinct-one | 24.59 | 27.95 | 24.91 | 0.96× | 1.13× | 2/8 | 7/8 |

[block46-a](block46-a.csv)

