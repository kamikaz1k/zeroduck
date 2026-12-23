### log-tight versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 53.03 | 57.87 | 51.92 | 1.01× | 1.12× | 7/12 | 11/12 |
| distinct-one | 22.76 | 26.97 | 21.87 | 1.05× | 1.23× | 10/12 | 12/12 |
| users8 | 9.64 | 23.60 | 9.28 | 1.03× | 2.53× | 8/12 | 12/12 |
| distinct-hot | 9.20 | 17.68 | 8.92 | 1.05× | 1.95× | 7/12 | 12/12 |
| distinct-sparse | 5.84 | 6.38 | 5.82 | 0.99× | 1.08× | 5/12 | 11/12 |
| distinct-wide | 9.88 | 17.54 | 8.54 | 1.04× | 1.98× | 7/12 | 12/12 |
| pairs-refresh | 24.92 | 35.35 | 24.19 | 1.08× | 1.46× | 9/12 | 11/12 |
| pairs-counter | 15.68 | 29.98 | 15.43 | 1.02× | 1.92× | 9/12 | 12/12 |
| pairs-engine | 20.19 | 35.11 | 19.76 | 1.06× | 1.78× | 10/12 | 12/12 |
| pairs-regions | 21.28 | 16.56 | 20.59 | 1.03× | 0.82× | 9/12 | 0/12 |
| pairs-quantity | 668.26 | 560.78 | 643.02 | 0.88× | 0.91× | 5/12 | 3/12 |
| pairs-taxi | 172.72 | 96.43 | 151.55 | 1.08× | 0.61× | 10/12 | 0/12 |
| pairs-shuffled | 20.88 | 28.29 | 20.64 | 1.04× | 1.37× | 9/12 | 12/12 |
| pairs-runs | 7.55 | 16.31 | 7.70 | 0.99× | 2.11× | 6/12 | 12/12 |
| report-Q14-8 | 48.90 | 74.63 | 48.54 | 1.01× | 1.48× | 7/12 | 11/12 |
| report-Q11-8 | 9.34 | 13.88 | 9.48 | 1.02× | 1.49× | 6/12 | 12/12 |
| report-Q9-8 | 25.73 | 31.76 | 25.14 | 1.02× | 1.23× | 9/12 | 12/12 |
| report-Q14-100 | 452.14 | 1067.47 | 489.81 | 0.86× | 2.07× | 5/12 | 11/12 |
| report-Q11-100 | 57.49 | 126.97 | 53.28 | 1.05× | 2.29× | 10/12 | 12/12 |
| report-Q9-100 | 242.20 | 501.85 | 206.83 | 1.08× | 2.25× | 9/12 | 12/12 |

[slim47-b](slim47-b.csv)

