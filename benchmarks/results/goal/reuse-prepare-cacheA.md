### reuse-prepare versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 202.97 | 401.95 | 206.24 | 0.99× | 1.96× | 2/6 | 6/6 |
| report-Q11-100 | 64.52 | 142.60 | 66.56 | 0.92× | 2.06× | 2/6 | 6/6 |
| report-Q14-100 | 396.93 | 880.45 | 390.40 | 1.08× | 2.11× | 4/6 | 6/6 |
| report-Q9-8 | 25.92 | 33.12 | 25.47 | 1.00× | 1.26× | 3/6 | 6/6 |
| report-Q11-8 | 11.05 | 15.69 | 12.07 | 0.99× | 1.33× | 3/6 | 6/6 |
| report-Q14-8 | 52.13 | 93.50 | 51.82 | 1.00× | 1.85× | 4/6 | 6/6 |
| pairs-runs | 10.42 | 24.76 | 9.45 | 1.05× | 2.36× | 3/6 | 6/6 |
| pairs-shuffled | 23.94 | 32.02 | 23.45 | 0.99× | 1.39× | 3/6 | 6/6 |
| pairs-taxi | 173.62 | 102.62 | 169.73 | 1.05× | 0.59× | 4/6 | 0/6 |
| pairs-quantity | 769.97 | 621.72 | 658.50 | 1.16× | 0.88× | 3/6 | 2/6 |
| pairs-regions | 22.26 | 18.78 | 22.11 | 0.99× | 0.79× | 2/6 | 0/6 |
| pairs-engine | 21.29 | 39.01 | 21.46 | 1.02× | 1.82× | 4/6 | 6/6 |
| pairs-counter | 16.18 | 33.37 | 18.80 | 0.96× | 1.93× | 0/6 | 6/6 |
| pairs-refresh | 27.00 | 35.24 | 27.36 | 1.01× | 1.31× | 3/6 | 6/6 |
| distinct-wide | 9.17 | 17.35 | 9.28 | 1.05× | 1.81× | 3/6 | 6/6 |
| distinct-sparse | 5.86 | 8.13 | 6.15 | 0.96× | 1.21× | 3/6 | 5/6 |
| distinct-hot | 9.11 | 18.33 | 8.71 | 1.03× | 2.12× | 5/6 | 6/6 |
| users8 | 9.43 | 23.48 | 9.04 | 1.05× | 2.49× | 4/6 | 6/6 |
| distinct-one | 24.24 | 32.49 | 23.18 | 1.05× | 1.36× | 4/6 | 6/6 |
| report-Q15-8 | 51.34 | 58.45 | 53.84 | 0.95× | 1.09× | 0/6 | 5/6 |

[cache47-a](cache47-a.csv)

