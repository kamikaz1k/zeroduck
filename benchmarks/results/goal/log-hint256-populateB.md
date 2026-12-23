### log-hint256 versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.29 | 24.34 | 9.48 | 0.99× | 2.48× | 2/5 | 5/5 |
| distinct-hot | 9.36 | 17.67 | 11.62 | 0.77× | 1.52× | 0/5 | 5/5 |
| distinct-sparse | 5.85 | 6.28 | 5.98 | 0.96× | 1.01× | 2/5 | 3/5 |
| distinct-wide | 10.99 | 20.20 | 17.19 | 0.83× | 1.61× | 1/5 | 4/5 |
| pairs-refresh | 24.09 | 35.92 | 26.72 | 0.93× | 1.34× | 1/5 | 5/5 |
| pairs-counter | 15.50 | 29.40 | 17.00 | 0.89× | 1.67× | 0/5 | 5/5 |
| pairs-engine | 19.39 | 37.14 | 22.31 | 0.87× | 1.62× | 1/5 | 5/5 |
| pairs-regions | 21.02 | 18.05 | 21.72 | 0.98× | 0.83× | 2/5 | 0/5 |
| pairs-quantity | 584.37 | 521.16 | 545.90 | 1.10× | 0.95× | 3/5 | 2/5 |
| pairs-taxi | 193.04 | 101.39 | 173.15 | 1.11× | 0.52× | 4/5 | 0/5 |
| pairs-shuffled | 23.28 | 31.53 | 26.57 | 0.88× | 1.12× | 0/5 | 5/5 |
| pairs-runs | 7.93 | 17.10 | 7.49 | 1.01× | 2.28× | 3/5 | 5/5 |
| report-Q14-8 | 47.31 | 71.76 | 47.21 | 1.00× | 1.53× | 4/5 | 5/5 |
| report-Q11-8 | 9.01 | 13.76 | 8.94 | 1.01× | 1.46× | 3/5 | 5/5 |
| report-Q9-8 | 24.76 | 32.37 | 27.19 | 0.94× | 1.19× | 1/5 | 4/5 |
| report-Q14-100 | 497.70 | 1150.88 | 502.33 | 1.04× | 1.98× | 3/5 | 5/5 |
| report-Q11-100 | 57.74 | 117.84 | 59.94 | 0.96× | 1.97× | 2/5 | 5/5 |
| report-Q9-100 | 203.30 | 403.80 | 215.23 | 0.97× | 1.82× | 1/5 | 5/5 |

[hint47-b](hint47-b.csv)

