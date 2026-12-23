### log-hint16 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.29 | 24.34 | 9.82 | 0.99× | 2.84× | 2/5 | 5/5 |
| distinct-hot | 9.36 | 17.67 | 9.21 | 0.97× | 1.89× | 2/5 | 5/5 |
| distinct-sparse | 5.85 | 6.28 | 5.60 | 1.05× | 1.07× | 3/5 | 5/5 |
| distinct-wide | 10.99 | 20.20 | 17.35 | 0.60× | 1.16× | 0/5 | 3/5 |
| pairs-refresh | 24.09 | 35.92 | 24.70 | 0.97× | 1.45× | 2/5 | 5/5 |
| pairs-counter | 15.50 | 29.40 | 15.89 | 0.98× | 1.90× | 2/5 | 5/5 |
| pairs-engine | 19.39 | 37.14 | 20.84 | 0.93× | 1.71× | 1/5 | 5/5 |
| pairs-regions | 21.02 | 18.05 | 21.65 | 0.96× | 0.82× | 1/5 | 1/5 |
| pairs-quantity | 584.37 | 521.16 | 516.89 | 1.07× | 0.98× | 4/5 | 1/5 |
| pairs-taxi | 193.04 | 101.39 | 169.45 | 1.15× | 0.54× | 3/5 | 0/5 |
| pairs-shuffled | 23.28 | 31.53 | 24.51 | 0.94× | 1.24× | 1/5 | 5/5 |
| pairs-runs | 7.93 | 17.10 | 8.13 | 0.96× | 2.02× | 0/5 | 5/5 |
| report-Q14-8 | 47.31 | 71.76 | 50.61 | 0.94× | 1.45× | 0/5 | 5/5 |
| report-Q11-8 | 9.01 | 13.76 | 9.04 | 0.98× | 1.38× | 1/5 | 5/5 |
| report-Q9-8 | 24.76 | 32.37 | 25.73 | 0.98× | 1.26× | 1/5 | 5/5 |
| report-Q14-100 | 497.70 | 1150.88 | 436.12 | 1.14× | 2.42× | 5/5 | 5/5 |
| report-Q11-100 | 57.74 | 117.84 | 58.49 | 0.96× | 2.09× | 1/5 | 5/5 |
| report-Q9-100 | 203.30 | 403.80 | 227.81 | 0.89× | 1.98× | 1/5 | 5/5 |

[hint47-b](hint47-b.csv)

