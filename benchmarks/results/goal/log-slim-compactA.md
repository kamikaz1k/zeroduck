### log-slim versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.70 | 495.02 | 228.25 | 1.01× | 2.06× | 6/12 | 12/12 |
| report-Q11-100 | 61.38 | 134.29 | 62.40 | 1.00× | 2.16× | 6/12 | 11/12 |
| report-Q14-100 | 456.19 | 920.58 | 436.37 | 0.99× | 2.19× | 6/12 | 11/12 |
| report-Q9-8 | 25.86 | 32.57 | 26.29 | 0.97× | 1.23× | 5/12 | 12/12 |
| report-Q11-8 | 9.66 | 13.40 | 9.64 | 1.03× | 1.39× | 7/12 | 12/12 |
| report-Q14-8 | 49.81 | 76.22 | 48.59 | 1.02× | 1.54× | 9/12 | 12/12 |
| pairs-runs | 7.50 | 16.28 | 7.55 | 0.98× | 2.13× | 4/12 | 12/12 |
| pairs-shuffled | 20.85 | 29.06 | 21.44 | 1.00× | 1.35× | 7/12 | 12/12 |
| pairs-taxi | 174.30 | 93.31 | 154.32 | 1.07× | 0.61× | 11/12 | 0/12 |
| pairs-quantity | 557.12 | 535.13 | 613.70 | 0.98× | 0.79× | 5/12 | 3/12 |
| pairs-regions | 21.29 | 17.12 | 21.05 | 1.02× | 0.81× | 8/12 | 1/12 |
| pairs-engine | 20.02 | 36.48 | 19.78 | 1.01× | 1.78× | 8/12 | 12/12 |
| pairs-counter | 15.52 | 29.32 | 15.73 | 1.00× | 1.86× | 4/12 | 12/12 |
| pairs-refresh | 24.23 | 33.98 | 24.19 | 1.04× | 1.42× | 9/12 | 11/12 |
| distinct-wide | 8.78 | 18.26 | 9.63 | 1.02× | 1.89× | 8/12 | 12/12 |
| distinct-sparse | 5.85 | 6.24 | 5.56 | 1.01× | 1.06× | 8/12 | 10/12 |
| distinct-hot | 9.07 | 17.61 | 9.06 | 0.97× | 2.03× | 4/12 | 12/12 |
| users8 | 8.95 | 23.08 | 9.20 | 0.98× | 2.48× | 5/12 | 12/12 |
| distinct-one | 22.47 | 26.99 | 22.79 | 1.00× | 1.21× | 6/12 | 12/12 |
| report-Q15-8 | 52.01 | 57.31 | 51.66 | 1.01× | 1.09× | 7/12 | 12/12 |

[slim47-a](slim47-a.csv)

