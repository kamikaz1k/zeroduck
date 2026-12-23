### reuse-bit versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 52.99 | 61.07 | 57.37 | 1.00× | 1.09× | 3/6 | 5/6 |
| distinct-one | 28.20 | 36.88 | 29.38 | 0.96× | 1.28× | 2/6 | 5/6 |
| users8 | 9.66 | 22.78 | 8.87 | 1.12× | 2.62× | 4/6 | 6/6 |
| distinct-hot | 9.05 | 17.87 | 9.40 | 0.97× | 1.92× | 1/6 | 6/6 |
| distinct-sparse | 5.92 | 6.86 | 6.70 | 0.87× | 1.00× | 2/6 | 3/6 |
| distinct-wide | 9.11 | 17.91 | 12.45 | 0.85× | 1.60× | 2/6 | 6/6 |
| pairs-refresh | 24.50 | 35.41 | 18.74 | 1.28× | 1.91× | 6/6 | 6/6 |
| pairs-counter | 19.03 | 36.26 | 17.80 | 1.03× | 1.96× | 4/6 | 6/6 |
| pairs-engine | 19.60 | 34.76 | 18.90 | 1.05× | 1.82× | 4/6 | 6/6 |
| pairs-regions | 23.02 | 19.78 | 19.94 | 1.15× | 0.97× | 4/6 | 3/6 |
| pairs-quantity | 577.93 | 509.98 | 636.57 | 0.89× | 0.84× | 1/6 | 0/6 |
| pairs-taxi | 191.02 | 117.26 | 107.56 | 1.79× | 1.17× | 5/6 | 5/6 |
| pairs-shuffled | 21.62 | 27.70 | 20.31 | 1.06× | 1.36× | 6/6 | 6/6 |
| pairs-runs | 7.81 | 18.57 | 7.96 | 1.01× | 2.11× | 3/6 | 6/6 |
| report-Q14-8 | 47.62 | 74.88 | 48.30 | 0.98× | 1.50× | 2/6 | 6/6 |
| report-Q11-8 | 9.32 | 13.23 | 9.25 | 0.99× | 1.45× | 2/6 | 6/6 |
| report-Q9-8 | 25.54 | 33.19 | 25.55 | 0.96× | 1.26× | 2/6 | 6/6 |
| report-Q14-100 | 430.20 | 1134.34 | 486.02 | 0.86× | 2.24× | 2/6 | 6/6 |
| report-Q11-100 | 65.80 | 156.44 | 63.46 | 1.04× | 2.25× | 3/6 | 6/6 |
| report-Q9-100 | 249.14 | 558.45 | 260.75 | 0.93× | 1.83× | 2/6 | 6/6 |

[cache47-b](cache47-b.csv)

