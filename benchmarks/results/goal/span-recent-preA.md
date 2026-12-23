### span-recent versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 325.15 | 559.31 | 355.80 | 0.85× | 1.65× | 3/8 | 7/8 |
| report-Q14-100 | 570.03 | 1692.08 | 917.17 | 0.85× | 2.06× | 4/8 | 7/8 |
| report-Q11-100 | 87.08 | 157.25 | 77.30 | 1.22× | 2.06× | 5/8 | 8/8 |
| pairs-runs | 8.18 | 20.74 | 9.03 | 0.93× | 2.26× | 3/8 | 8/8 |
| pairs-shuffled | 22.92 | 32.31 | 22.40 | 1.01× | 1.44× | 5/8 | 8/8 |
| pairs-refresh | 35.83 | 46.76 | 30.70 | 1.23× | 1.82× | 7/8 | 8/8 |
| pairs-regions | 24.03 | 21.76 | 20.85 | 1.14× | 1.01× | 8/8 | 4/8 |
| pairs-engine | 22.13 | 39.06 | 21.48 | 1.11× | 1.90× | 7/8 | 8/8 |
| pairs-taxi | 216.00 | 129.98 | 97.72 | 2.08× | 1.18× | 7/8 | 7/8 |
| report-Q9-8 | 33.39 | 41.08 | 34.04 | 1.04× | 1.32× | 5/8 | 8/8 |
| report-Q14-8 | 52.13 | 87.80 | 56.58 | 0.92× | 1.59× | 1/8 | 7/8 |
| report-Q11-8 | 12.26 | 14.82 | 11.72 | 0.96× | 1.30× | 3/8 | 6/8 |
| distinct-wide | 13.36 | 21.85 | 10.92 | 0.96× | 1.84× | 3/8 | 8/8 |
| distinct-sparse | 6.97 | 7.43 | 8.28 | 0.84× | 0.93× | 3/8 | 3/8 |
| distinct-hot | 17.74 | 34.84 | 19.27 | 0.91× | 1.86× | 3/8 | 6/8 |
| distinct-one | 29.57 | 35.45 | 30.19 | 1.07× | 1.25× | 5/8 | 6/8 |

[pre46-ab-a](pre46-ab-a.csv)

