### reduce-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 264.78 | 503.28 | 230.00 | 1.20× | 2.06× | 16/20 | 20/20 |
| report-Q11-100 | 51.25 | 116.74 | 50.94 | 1.01× | 2.32× | 12/20 | 19/20 |
| report-Q14-100 | 406.80 | 1035.10 | 416.60 | 1.01× | 2.21× | 11/20 | 20/20 |
| report-Q9-8 | 39.34 | 45.38 | 34.94 | 1.01× | 1.38× | 10/20 | 17/20 |
| report-Q11-8 | 9.89 | 13.18 | 9.50 | 1.01× | 1.37× | 12/20 | 19/20 |
| report-Q14-8 | 47.20 | 82.00 | 47.42 | 1.01× | 1.63× | 11/20 | 19/20 |
| pairs-runs | 8.05 | 17.72 | 7.77 | 1.03× | 2.32× | 12/20 | 20/20 |
| pairs-shuffled | 25.51 | 36.25 | 21.10 | 1.12× | 1.61× | 17/20 | 20/20 |
| pairs-taxi | 182.13 | 100.09 | 167.08 | 1.04× | 0.59× | 13/20 | 2/20 |
| pairs-quantity | 659.84 | 543.33 | 587.28 | 1.05× | 0.95× | 13/20 | 5/20 |
| pairs-regions | 22.60 | 20.83 | 21.25 | 1.06× | 0.95× | 15/20 | 5/20 |
| pairs-engine | 20.42 | 36.31 | 19.27 | 1.05× | 1.85× | 18/20 | 20/20 |
| pairs-counter | 15.86 | 32.13 | 15.18 | 1.03× | 2.07× | 17/20 | 20/20 |
| pairs-refresh | 25.20 | 38.64 | 25.90 | 1.02× | 1.50× | 11/20 | 19/20 |
| distinct-wide | 10.26 | 16.59 | 8.51 | 1.08× | 2.00× | 15/20 | 20/20 |
| distinct-sparse | 5.96 | 6.58 | 6.19 | 0.98× | 1.07× | 9/20 | 12/20 |
| distinct-hot | 9.23 | 18.09 | 8.87 | 1.05× | 2.05× | 12/20 | 20/20 |
| users8 | 10.06 | 24.57 | 9.43 | 1.00× | 2.60× | 10/20 | 20/20 |
| distinct-one | 22.84 | 28.48 | 23.91 | 1.00× | 1.19× | 10/20 | 19/20 |
| report-Q15-8 | 48.40 | 58.32 | 48.28 | 1.00× | 1.21× | 10/20 | 20/20 |

[stamp48-a](stamp48-a.csv)

