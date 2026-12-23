### reuse-reg versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 202.97 | 401.95 | 199.59 | 1.03× | 2.02× | 5/6 | 6/6 |
| report-Q11-100 | 64.52 | 142.60 | 63.70 | 0.97× | 2.35× | 3/6 | 5/6 |
| report-Q14-100 | 396.93 | 880.45 | 413.14 | 0.93× | 2.15× | 2/6 | 6/6 |
| report-Q9-8 | 25.92 | 33.12 | 24.97 | 1.02× | 1.29× | 5/6 | 6/6 |
| report-Q11-8 | 11.05 | 15.69 | 10.51 | 1.05× | 1.37× | 4/6 | 5/6 |
| report-Q14-8 | 52.13 | 93.50 | 60.72 | 0.84× | 1.42× | 1/6 | 6/6 |
| pairs-runs | 10.42 | 24.76 | 10.56 | 0.95× | 2.03× | 3/6 | 6/6 |
| pairs-shuffled | 23.94 | 32.02 | 24.97 | 1.00× | 1.36× | 2/6 | 6/6 |
| pairs-taxi | 173.62 | 102.62 | 163.79 | 1.02× | 0.59× | 3/6 | 0/6 |
| pairs-quantity | 769.97 | 621.72 | 596.11 | 1.32× | 1.05× | 4/6 | 4/6 |
| pairs-regions | 22.26 | 18.78 | 22.21 | 1.03× | 0.82× | 4/6 | 1/6 |
| pairs-engine | 21.29 | 39.01 | 21.66 | 0.98× | 1.88× | 3/6 | 6/6 |
| pairs-counter | 16.18 | 33.37 | 19.19 | 0.95× | 1.98× | 2/6 | 6/6 |
| pairs-refresh | 27.00 | 35.24 | 26.97 | 1.04× | 1.37× | 4/6 | 6/6 |
| distinct-wide | 9.17 | 17.35 | 8.19 | 1.12× | 2.10× | 5/6 | 6/6 |
| distinct-sparse | 5.86 | 8.13 | 5.93 | 1.01× | 1.32× | 3/6 | 6/6 |
| distinct-hot | 9.11 | 18.33 | 9.77 | 0.93× | 1.81× | 0/6 | 6/6 |
| users8 | 9.43 | 23.48 | 9.47 | 0.98× | 2.40× | 1/6 | 6/6 |
| distinct-one | 24.24 | 32.49 | 25.08 | 0.97× | 1.20× | 2/6 | 5/6 |
| report-Q15-8 | 51.34 | 58.45 | 50.89 | 1.00× | 1.13× | 3/6 | 5/6 |

[cache47-a](cache47-a.csv)

