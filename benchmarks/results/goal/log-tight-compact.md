### log-tight versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 238.65 | 495.02 | 211.11 | 1.06× | 2.23× | 16/24 | 24/24 |
| report-Q11-100 | 58.73 | 126.97 | 55.91 | 1.03× | 2.18× | 16/24 | 24/24 |
| report-Q14-100 | 452.14 | 938.16 | 468.59 | 0.97× | 2.10× | 12/24 | 23/24 |
| report-Q9-8 | 25.78 | 31.87 | 25.38 | 1.00× | 1.23× | 12/24 | 24/24 |
| report-Q11-8 | 9.52 | 13.40 | 9.58 | 0.98× | 1.44× | 11/24 | 24/24 |
| report-Q14-8 | 49.01 | 74.88 | 48.74 | 1.01× | 1.50× | 13/24 | 22/24 |
| pairs-runs | 7.53 | 16.31 | 7.62 | 0.99× | 2.11× | 11/24 | 24/24 |
| pairs-shuffled | 20.85 | 28.67 | 20.23 | 1.04× | 1.40× | 20/24 | 24/24 |
| pairs-taxi | 172.85 | 94.76 | 152.26 | 1.09× | 0.61× | 20/24 | 0/24 |
| pairs-quantity | 598.08 | 549.54 | 618.88 | 0.93× | 0.90× | 9/24 | 6/24 |
| pairs-regions | 21.29 | 16.88 | 20.92 | 1.02× | 0.81× | 16/24 | 1/24 |
| pairs-engine | 20.11 | 36.24 | 19.32 | 1.03× | 1.81× | 17/24 | 24/24 |
| pairs-counter | 15.52 | 29.42 | 15.30 | 1.02× | 1.93× | 17/24 | 24/24 |
| pairs-refresh | 24.68 | 35.05 | 23.21 | 1.07× | 1.47× | 19/24 | 23/24 |
| distinct-wide | 8.96 | 18.01 | 8.54 | 1.04× | 1.98× | 14/24 | 24/24 |
| distinct-sparse | 5.84 | 6.28 | 5.87 | 0.99× | 1.08× | 11/24 | 21/24 |
| distinct-hot | 9.08 | 17.61 | 9.00 | 1.01× | 1.97× | 13/24 | 24/24 |
| users8 | 9.19 | 23.16 | 9.04 | 1.03× | 2.57× | 17/24 | 24/24 |
| distinct-one | 22.74 | 26.99 | 22.05 | 1.03× | 1.22× | 17/24 | 24/24 |
| report-Q15-8 | 52.11 | 57.55 | 51.65 | 1.01× | 1.10× | 14/24 | 23/24 |

[slim47-a](slim47-a.csv) · [slim47-b](slim47-b.csv)

