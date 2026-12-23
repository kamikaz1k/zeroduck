### log-hint64 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 236.93 | 432.65 | 209.29 | 1.03× | 2.14× | 3/5 | 5/5 |
| report-Q11-100 | 52.25 | 114.97 | 59.81 | 0.87× | 2.15× | 0/5 | 5/5 |
| report-Q14-100 | 387.04 | 949.95 | 418.75 | 0.91× | 2.27× | 2/5 | 5/5 |
| report-Q9-8 | 29.92 | 35.31 | 27.74 | 1.06× | 1.25× | 4/5 | 5/5 |
| report-Q11-8 | 13.95 | 15.73 | 10.70 | 1.15× | 1.42× | 3/5 | 4/5 |
| report-Q14-8 | 51.97 | 82.13 | 52.96 | 0.97× | 1.57× | 2/5 | 5/5 |
| pairs-runs | 16.96 | 35.44 | 16.71 | 1.01× | 1.87× | 3/5 | 5/5 |
| pairs-shuffled | 31.22 | 50.89 | 28.43 | 1.08× | 1.57× | 3/5 | 5/5 |
| pairs-taxi | 192.08 | 103.43 | 172.18 | 1.11× | 0.56× | 3/5 | 0/5 |
| pairs-quantity | 599.20 | 546.45 | 529.35 | 1.19× | 0.98× | 3/5 | 2/5 |
| pairs-regions | 29.46 | 22.53 | 26.17 | 1.15× | 0.91× | 4/5 | 1/5 |
| pairs-engine | 20.71 | 38.32 | 21.50 | 0.97× | 1.61× | 2/5 | 5/5 |
| pairs-counter | 20.57 | 40.42 | 19.84 | 0.95× | 1.89× | 2/5 | 5/5 |
| pairs-refresh | 25.79 | 36.31 | 27.30 | 0.97× | 1.30× | 2/5 | 3/5 |
| distinct-wide | 8.36 | 18.43 | 9.69 | 0.90× | 1.85× | 1/5 | 5/5 |
| distinct-sparse | 5.54 | 6.41 | 5.63 | 0.97× | 1.10× | 2/5 | 4/5 |
| distinct-hot | 8.92 | 18.32 | 10.59 | 0.84× | 1.73× | 0/5 | 5/5 |
| users8 | 9.24 | 23.05 | 9.33 | 1.00× | 2.56× | 3/5 | 5/5 |

[hint47-a](hint47-a.csv)

