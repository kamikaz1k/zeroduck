### log-hint64 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.29 | 24.34 | 9.00 | 1.04× | 2.47× | 3/5 | 5/5 |
| distinct-hot | 9.36 | 17.67 | 10.13 | 0.91× | 1.70× | 0/5 | 5/5 |
| distinct-sparse | 5.85 | 6.28 | 5.69 | 1.06× | 1.11× | 3/5 | 4/5 |
| distinct-wide | 10.99 | 20.20 | 17.14 | 0.81× | 1.77× | 0/5 | 4/5 |
| pairs-refresh | 24.09 | 35.92 | 24.95 | 0.97× | 1.46× | 1/5 | 5/5 |
| pairs-counter | 15.50 | 29.40 | 15.89 | 0.98× | 1.85× | 1/5 | 5/5 |
| pairs-engine | 19.39 | 37.14 | 21.22 | 0.94× | 1.78× | 1/5 | 5/5 |
| pairs-regions | 21.02 | 18.05 | 22.33 | 0.94× | 0.81× | 2/5 | 0/5 |
| pairs-quantity | 584.37 | 521.16 | 526.23 | 1.08× | 0.99× | 3/5 | 1/5 |
| pairs-taxi | 193.04 | 101.39 | 159.84 | 1.21× | 0.59× | 4/5 | 0/5 |
| pairs-shuffled | 23.28 | 31.53 | 28.36 | 0.92× | 1.14× | 2/5 | 5/5 |
| pairs-runs | 7.93 | 17.10 | 8.59 | 0.94× | 1.96× | 0/5 | 5/5 |
| report-Q14-8 | 47.31 | 71.76 | 49.38 | 0.94× | 1.48× | 2/5 | 5/5 |
| report-Q11-8 | 9.01 | 13.76 | 9.05 | 1.00× | 1.46× | 2/5 | 5/5 |
| report-Q9-8 | 24.76 | 32.37 | 25.74 | 0.99× | 1.30× | 2/5 | 5/5 |
| report-Q14-100 | 497.70 | 1150.88 | 561.34 | 1.04× | 1.92× | 3/5 | 5/5 |
| report-Q11-100 | 57.74 | 117.84 | 58.09 | 0.99× | 2.11× | 1/5 | 5/5 |
| report-Q9-100 | 203.30 | 403.80 | 212.50 | 0.99× | 1.97× | 2/5 | 5/5 |

[hint47-b](hint47-b.csv)

