### slots-four versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 24.27 | 32.31 | 22.57 | 0.99× | 1.39× | 8/20 | 19/20 |
| pairs-runs | 7.47 | 16.85 | 7.83 | 1.01× | 2.19× | 11/20 | 20/20 |
| pairs-taxi | 243.17 | 134.87 | 211.70 | 1.11× | 0.62× | 15/20 | 1/20 |
| distinct-wide | 12.46 | 20.22 | 11.73 | 0.89× | 1.80× | 8/20 | 20/20 |
| distinct-hot | 10.25 | 20.27 | 9.96 | 1.00× | 2.07× | 10/20 | 20/20 |
| distinct-sparse | 7.05 | 8.79 | 7.41 | 0.91× | 1.18× | 8/20 | 17/20 |
| composite-hot | 7.04 | 8.64 | 7.17 | 0.97× | 1.21× | 8/20 | 20/20 |
| composite-wide | 28.19 | 19.64 | 24.15 | 1.17× | 0.81× | 17/20 | 1/20 |
| composite-sparse | 5.66 | 6.57 | 5.50 | 1.02× | 1.17× | 12/20 | 18/20 |
| composite-one | 19.23 | 19.15 | 19.56 | 1.00× | 0.97× | 11/20 | 8/20 |
| mix-both | 16.71 | 10.37 | 13.60 | 1.22× | 0.78× | 16/20 | 1/20 |
| mix-many | 21.31 | 12.94 | 15.95 | 1.14× | 0.76× | 15/20 | 0/20 |
| mix-long | 19.39 | 19.07 | 15.80 | 1.24× | 1.20× | 15/20 | 14/20 |
| mix-low | 16.77 | 12.48 | 12.87 | 1.26× | 0.93× | 19/20 | 6/20 |
| mix-dense | 11.34 | 6.03 | 10.28 | 1.06× | 0.58× | 17/20 | 0/20 |
| mix-high | 16.21 | 11.02 | 12.41 | 1.31× | 0.89× | 20/20 | 4/20 |
| report-Q9-8 | 26.08 | 34.92 | 25.93 | 1.01× | 1.27× | 11/20 | 20/20 |
| report-Q14-8 | 46.03 | 87.36 | 47.01 | 0.99× | 1.65× | 10/20 | 19/20 |
| report-Q15-8 | 47.63 | 58.55 | 45.41 | 1.07× | 1.28× | 18/20 | 19/20 |
| report-Q9-100 | 218.58 | 453.12 | 212.98 | 1.05× | 2.04× | 14/20 | 20/20 |
| report-Q14-100 | 426.55 | 986.04 | 439.73 | 0.95× | 2.07× | 10/20 | 20/20 |
| report-Q15-100 | 397.19 | 619.52 | 377.58 | 1.07× | 1.62× | 15/20 | 19/20 |

[slots48-b](slots48-b.csv)

