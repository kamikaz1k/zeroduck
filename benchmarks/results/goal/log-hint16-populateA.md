### log-hint16 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 236.93 | 432.65 | 239.72 | 0.89× | 1.94× | 2/5 | 5/5 |
| report-Q11-100 | 52.25 | 114.97 | 65.75 | 0.79× | 1.96× | 0/5 | 5/5 |
| report-Q14-100 | 387.04 | 949.95 | 395.49 | 0.97× | 2.10× | 1/5 | 5/5 |
| report-Q9-8 | 29.92 | 35.31 | 30.35 | 1.00× | 1.23× | 2/5 | 4/5 |
| report-Q11-8 | 13.95 | 15.73 | 11.26 | 1.31× | 1.51× | 4/5 | 5/5 |
| report-Q14-8 | 51.97 | 82.13 | 54.67 | 1.02× | 1.60× | 3/5 | 5/5 |
| pairs-runs | 16.96 | 35.44 | 10.70 | 0.96× | 2.16× | 2/5 | 5/5 |
| pairs-shuffled | 31.22 | 50.89 | 28.08 | 0.92× | 1.39× | 2/5 | 4/5 |
| pairs-taxi | 192.08 | 103.43 | 175.90 | 1.10× | 0.56× | 4/5 | 0/5 |
| pairs-quantity | 599.20 | 546.45 | 562.97 | 1.11× | 0.92× | 4/5 | 2/5 |
| pairs-regions | 29.46 | 22.53 | 23.93 | 1.15× | 0.86× | 4/5 | 1/5 |
| pairs-engine | 20.71 | 38.32 | 22.99 | 0.95× | 1.67× | 0/5 | 5/5 |
| pairs-counter | 20.57 | 40.42 | 24.05 | 1.02× | 1.91× | 3/5 | 5/5 |
| pairs-refresh | 25.79 | 36.31 | 30.39 | 0.94× | 1.28× | 2/5 | 5/5 |
| distinct-wide | 8.36 | 18.43 | 8.99 | 0.96× | 1.99× | 2/5 | 5/5 |
| distinct-sparse | 5.54 | 6.41 | 5.95 | 0.94× | 1.10× | 0/5 | 3/5 |
| distinct-hot | 8.92 | 18.32 | 9.16 | 0.96× | 1.95× | 2/5 | 5/5 |
| users8 | 9.24 | 23.05 | 9.31 | 1.00× | 2.42× | 2/5 | 5/5 |

[hint47-a](hint47-a.csv)

