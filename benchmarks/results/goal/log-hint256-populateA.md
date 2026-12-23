### log-hint256 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 236.93 | 432.65 | 209.18 | 1.16× | 2.08× | 3/5 | 5/5 |
| report-Q11-100 | 52.25 | 114.97 | 53.75 | 0.98× | 2.14× | 1/5 | 5/5 |
| report-Q14-100 | 387.04 | 949.95 | 389.75 | 0.98× | 2.31× | 1/5 | 5/5 |
| report-Q9-8 | 29.92 | 35.31 | 28.79 | 0.96× | 1.26× | 2/5 | 4/5 |
| report-Q11-8 | 13.95 | 15.73 | 16.23 | 0.96× | 1.33× | 1/5 | 4/5 |
| report-Q14-8 | 51.97 | 82.13 | 52.14 | 1.03× | 1.65× | 3/5 | 5/5 |
| pairs-runs | 16.96 | 35.44 | 15.21 | 1.03× | 2.26× | 4/5 | 5/5 |
| pairs-shuffled | 31.22 | 50.89 | 28.41 | 0.98× | 1.26× | 2/5 | 5/5 |
| pairs-taxi | 192.08 | 103.43 | 162.73 | 1.07× | 0.57× | 3/5 | 0/5 |
| pairs-quantity | 599.20 | 546.45 | 515.74 | 0.98× | 0.99× | 2/5 | 2/5 |
| pairs-regions | 29.46 | 22.53 | 38.33 | 0.98× | 0.78× | 2/5 | 0/5 |
| pairs-engine | 20.71 | 38.32 | 23.81 | 0.85× | 1.62× | 0/5 | 4/5 |
| pairs-counter | 20.57 | 40.42 | 19.27 | 1.07× | 2.10× | 5/5 | 5/5 |
| pairs-refresh | 25.79 | 36.31 | 27.39 | 0.90× | 1.21× | 2/5 | 4/5 |
| distinct-wide | 8.36 | 18.43 | 12.01 | 0.75× | 1.55× | 0/5 | 5/5 |
| distinct-sparse | 5.54 | 6.41 | 5.50 | 1.00× | 1.10× | 2/5 | 5/5 |
| distinct-hot | 8.92 | 18.32 | 11.65 | 0.74× | 1.50× | 0/5 | 5/5 |
| users8 | 9.24 | 23.05 | 9.01 | 1.02× | 2.59× | 3/5 | 5/5 |

[hint47-a](hint47-a.csv)

