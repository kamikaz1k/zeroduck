### log-hint64 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 223.66 | 429.74 | 210.89 | 1.00× | 2.10× | 5/10 | 10/10 |
| report-Q11-100 | 53.97 | 116.66 | 58.95 | 0.98× | 2.13× | 1/10 | 10/10 |
| report-Q14-100 | 408.75 | 950.50 | 446.18 | 0.98× | 2.20× | 5/10 | 10/10 |
| report-Q9-8 | 27.06 | 34.07 | 27.56 | 1.03× | 1.28× | 6/10 | 10/10 |
| report-Q11-8 | 10.39 | 14.00 | 9.43 | 1.01× | 1.44× | 5/10 | 9/10 |
| report-Q14-8 | 49.07 | 76.27 | 51.66 | 0.97× | 1.50× | 4/10 | 10/10 |
| pairs-runs | 8.84 | 19.35 | 8.85 | 0.94× | 1.95× | 3/10 | 10/10 |
| pairs-shuffled | 25.23 | 36.43 | 28.39 | 0.96× | 1.26× | 5/10 | 10/10 |
| pairs-taxi | 192.56 | 102.41 | 169.42 | 1.16× | 0.58× | 7/10 | 0/10 |
| pairs-quantity | 591.78 | 542.92 | 527.79 | 1.12× | 0.99× | 6/10 | 3/10 |
| pairs-regions | 22.84 | 19.78 | 23.24 | 1.01× | 0.85× | 6/10 | 1/10 |
| pairs-engine | 20.12 | 38.07 | 21.43 | 0.95× | 1.73× | 3/10 | 10/10 |
| pairs-counter | 16.98 | 34.73 | 18.36 | 0.96× | 1.87× | 3/10 | 10/10 |
| pairs-refresh | 24.53 | 36.12 | 25.47 | 0.97× | 1.35× | 3/10 | 8/10 |
| distinct-wide | 10.19 | 19.24 | 11.18 | 0.89× | 1.77× | 1/10 | 9/10 |
| distinct-sparse | 5.67 | 6.34 | 5.66 | 0.99× | 1.10× | 5/10 | 8/10 |
| distinct-hot | 8.96 | 17.99 | 10.19 | 0.90× | 1.72× | 0/10 | 10/10 |
| users8 | 9.27 | 23.11 | 9.20 | 1.00× | 2.51× | 6/10 | 10/10 |

[hint47-a](hint47-a.csv) · [hint47-b](hint47-b.csv)

