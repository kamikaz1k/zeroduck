### log-slim versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 238.65 | 495.02 | 228.25 | 1.07× | 2.07× | 14/24 | 24/24 |
| report-Q11-100 | 58.73 | 126.97 | 61.41 | 1.00× | 2.21× | 12/24 | 23/24 |
| report-Q14-100 | 452.14 | 938.16 | 441.59 | 0.97× | 2.15× | 10/24 | 23/24 |
| report-Q9-8 | 25.78 | 31.87 | 25.82 | 0.99× | 1.24× | 11/24 | 23/24 |
| report-Q11-8 | 9.52 | 13.40 | 9.50 | 1.02× | 1.41× | 14/24 | 23/24 |
| report-Q14-8 | 49.01 | 74.88 | 48.84 | 1.01× | 1.53× | 13/24 | 23/24 |
| pairs-runs | 7.53 | 16.31 | 7.61 | 0.98× | 2.17× | 9/24 | 24/24 |
| pairs-shuffled | 20.85 | 28.67 | 20.96 | 1.01× | 1.34× | 15/24 | 24/24 |
| pairs-taxi | 172.85 | 94.76 | 155.55 | 1.06× | 0.61× | 19/24 | 0/24 |
| pairs-quantity | 598.08 | 549.54 | 624.22 | 1.00× | 0.83× | 12/24 | 6/24 |
| pairs-regions | 21.29 | 16.88 | 20.94 | 1.02× | 0.81× | 16/24 | 2/24 |
| pairs-engine | 20.11 | 36.24 | 19.79 | 1.02× | 1.77× | 16/24 | 24/24 |
| pairs-counter | 15.52 | 29.42 | 15.69 | 1.00× | 1.89× | 12/24 | 24/24 |
| pairs-refresh | 24.68 | 35.05 | 25.40 | 1.04× | 1.43× | 15/24 | 23/24 |
| distinct-wide | 8.96 | 18.01 | 10.16 | 1.01× | 1.84× | 12/24 | 24/24 |
| distinct-sparse | 5.84 | 6.28 | 5.66 | 1.02× | 1.08× | 17/24 | 22/24 |
| distinct-hot | 9.08 | 17.61 | 9.06 | 0.98× | 1.97× | 9/24 | 24/24 |
| users8 | 9.19 | 23.16 | 9.42 | 0.98× | 2.48× | 10/24 | 24/24 |
| distinct-one | 22.74 | 26.99 | 22.48 | 1.01× | 1.21× | 15/24 | 24/24 |
| report-Q15-8 | 52.11 | 57.55 | 51.90 | 1.00× | 1.08× | 13/24 | 22/24 |

[slim47-a](slim47-a.csv) · [slim47-b](slim47-b.csv)

