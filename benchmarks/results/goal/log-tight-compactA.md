### log-tight versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 225.70 | 495.02 | 213.26 | 1.02× | 2.13× | 7/12 | 12/12 |
| report-Q11-100 | 61.38 | 134.29 | 72.53 | 1.00× | 2.03× | 6/12 | 12/12 |
| report-Q14-100 | 456.19 | 920.58 | 448.93 | 1.01× | 2.10× | 7/12 | 12/12 |
| report-Q9-8 | 25.86 | 32.57 | 26.01 | 0.99× | 1.23× | 3/12 | 12/12 |
| report-Q11-8 | 9.66 | 13.40 | 9.84 | 0.98× | 1.40× | 5/12 | 12/12 |
| report-Q14-8 | 49.81 | 76.22 | 49.16 | 1.00× | 1.51× | 6/12 | 11/12 |
| pairs-runs | 7.50 | 16.28 | 7.46 | 0.99× | 2.14× | 5/12 | 12/12 |
| pairs-shuffled | 20.85 | 29.06 | 20.02 | 1.04× | 1.43× | 11/12 | 12/12 |
| pairs-taxi | 174.30 | 93.31 | 152.57 | 1.12× | 0.61× | 10/12 | 0/12 |
| pairs-quantity | 557.12 | 535.13 | 588.93 | 0.94× | 0.87× | 4/12 | 3/12 |
| pairs-regions | 21.29 | 17.12 | 21.02 | 1.01× | 0.80× | 7/12 | 1/12 |
| pairs-engine | 20.02 | 36.48 | 19.32 | 1.01× | 1.81× | 7/12 | 12/12 |
| pairs-counter | 15.52 | 29.32 | 15.22 | 1.02× | 1.94× | 8/12 | 12/12 |
| pairs-refresh | 24.23 | 33.98 | 22.86 | 1.06× | 1.48× | 10/12 | 12/12 |
| distinct-wide | 8.78 | 18.26 | 9.67 | 1.03× | 1.99× | 7/12 | 12/12 |
| distinct-sparse | 5.85 | 6.24 | 5.88 | 1.00× | 1.08× | 6/12 | 10/12 |
| distinct-hot | 9.07 | 17.61 | 9.08 | 1.00× | 1.98× | 6/12 | 12/12 |
| users8 | 8.95 | 23.08 | 8.75 | 1.03× | 2.59× | 9/12 | 12/12 |
| distinct-one | 22.47 | 26.99 | 22.18 | 1.01× | 1.20× | 7/12 | 12/12 |
| report-Q15-8 | 52.01 | 57.31 | 51.59 | 1.01× | 1.10× | 7/12 | 12/12 |

[slim47-a](slim47-a.csv)

