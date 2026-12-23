### slots-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 24.27 | 32.31 | 23.34 | 1.00× | 1.40× | 10/20 | 20/20 |
| pairs-runs | 7.47 | 16.85 | 7.64 | 1.00× | 2.19× | 10/20 | 20/20 |
| pairs-taxi | 243.17 | 134.87 | 211.48 | 1.11× | 0.59× | 13/20 | 2/20 |
| distinct-wide | 12.46 | 20.22 | 12.02 | 0.98× | 1.72× | 9/20 | 20/20 |
| distinct-hot | 10.25 | 20.27 | 10.01 | 1.00× | 2.09× | 11/20 | 20/20 |
| distinct-sparse | 7.05 | 8.79 | 6.61 | 1.03× | 1.18× | 10/20 | 16/20 |
| composite-hot | 7.04 | 8.64 | 7.11 | 1.00× | 1.15× | 10/20 | 20/20 |
| composite-wide | 28.19 | 19.64 | 35.13 | 0.79× | 0.54× | 1/20 | 0/20 |
| composite-sparse | 5.66 | 6.57 | 5.69 | 1.01× | 1.12× | 11/20 | 17/20 |
| composite-one | 19.23 | 19.15 | 19.22 | 0.99× | 0.95× | 10/20 | 8/20 |
| mix-both | 16.71 | 10.37 | 12.81 | 1.27× | 0.81× | 19/20 | 3/20 |
| mix-many | 21.31 | 12.94 | 14.84 | 1.41× | 0.90× | 19/20 | 5/20 |
| mix-long | 19.39 | 19.07 | 14.79 | 1.31× | 1.24× | 20/20 | 17/20 |
| mix-low | 16.77 | 12.48 | 13.49 | 1.21× | 0.92× | 18/20 | 4/20 |
| mix-dense | 11.34 | 6.03 | 9.59 | 1.18× | 0.64× | 17/20 | 0/20 |
| mix-high | 16.21 | 11.02 | 12.54 | 1.29× | 0.88× | 18/20 | 5/20 |
| report-Q9-8 | 26.08 | 34.92 | 26.21 | 0.98× | 1.29× | 7/20 | 20/20 |
| report-Q14-8 | 46.03 | 87.36 | 45.81 | 1.03× | 1.72× | 13/20 | 20/20 |
| report-Q15-8 | 47.63 | 58.55 | 44.32 | 1.08× | 1.32× | 19/20 | 20/20 |
| report-Q9-100 | 218.58 | 453.12 | 218.22 | 1.01× | 2.08× | 13/20 | 20/20 |
| report-Q14-100 | 426.55 | 986.04 | 430.32 | 0.98× | 2.24× | 10/20 | 20/20 |
| report-Q15-100 | 397.19 | 619.52 | 392.17 | 1.03× | 1.61× | 11/20 | 19/20 |

[slots48-b](slots48-b.csv)

