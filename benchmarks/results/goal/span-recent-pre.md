### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 305.21 | 586.82 | 322.40 | 1.00× | 1.79× | 8/16 | 15/16 |
| report-Q14-100 | 626.24 | 1637.63 | 834.36 | 0.98× | 1.95× | 8/16 | 15/16 |
| report-Q11-100 | 66.61 | 148.21 | 68.15 | 1.08× | 2.13× | 10/16 | 16/16 |
| pairs-runs | 7.95 | 18.76 | 8.42 | 0.96× | 2.21× | 6/16 | 16/16 |
| pairs-shuffled | 23.33 | 32.64 | 23.11 | 1.02× | 1.44× | 11/16 | 15/16 |
| pairs-refresh | 34.88 | 52.18 | 24.67 | 1.29× | 1.82× | 14/16 | 16/16 |
| pairs-regions | 27.70 | 23.34 | 23.99 | 1.14× | 1.01× | 14/16 | 8/16 |
| pairs-engine | 23.22 | 41.33 | 22.17 | 1.09× | 1.90× | 12/16 | 15/16 |
| pairs-taxi | 224.09 | 130.18 | 106.48 | 2.01× | 1.15× | 15/16 | 11/16 |
| report-Q9-8 | 37.98 | 49.33 | 39.92 | 1.04× | 1.36× | 9/16 | 14/16 |
| report-Q14-8 | 74.71 | 134.63 | 83.61 | 0.96× | 1.46× | 4/16 | 13/16 |
| report-Q11-8 | 22.19 | 29.57 | 24.87 | 0.93× | 1.30× | 5/16 | 12/16 |
| distinct-wide | 19.63 | 30.13 | 21.00 | 0.95× | 1.74× | 6/16 | 16/16 |
| distinct-sparse | 13.01 | 11.82 | 15.25 | 0.86× | 0.93× | 5/16 | 6/16 |
| distinct-hot | 17.40 | 34.18 | 16.69 | 0.97× | 1.91× | 7/16 | 14/16 |
| distinct-one | 27.62 | 35.37 | 27.92 | 1.07× | 1.26× | 9/16 | 13/16 |

[pre46-ab-a](pre46-ab-a.csv) · [pre46-ab-b](pre46-ab-b.csv)

