### slots-one versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-shuffled | 24.27 | 32.31 | 24.07 | 0.99× | 1.37× | 9/20 | 19/20 |
| pairs-runs | 7.47 | 16.85 | 7.52 | 0.98× | 2.17× | 7/20 | 20/20 |
| pairs-taxi | 243.17 | 134.87 | 215.75 | 1.06× | 0.59× | 14/20 | 2/20 |
| distinct-wide | 12.46 | 20.22 | 11.32 | 1.02× | 1.87× | 11/20 | 20/20 |
| distinct-hot | 10.25 | 20.27 | 10.17 | 1.01× | 2.03× | 12/20 | 20/20 |
| distinct-sparse | 7.05 | 8.79 | 7.43 | 0.94× | 1.13× | 9/20 | 14/20 |
| composite-hot | 7.04 | 8.64 | 7.46 | 0.95× | 1.18× | 8/20 | 17/20 |
| composite-wide | 28.19 | 19.64 | 51.86 | 0.54× | 0.36× | 0/20 | 0/20 |
| composite-sparse | 5.66 | 6.57 | 6.27 | 0.96× | 1.10× | 7/20 | 16/20 |
| composite-one | 19.23 | 19.15 | 19.74 | 0.99× | 0.98× | 8/20 | 8/20 |
| mix-both | 16.71 | 10.37 | 19.02 | 0.89× | 0.53× | 4/20 | 0/20 |
| mix-many | 21.31 | 12.94 | 17.32 | 1.10× | 0.69× | 15/20 | 2/20 |
| mix-long | 19.39 | 19.07 | 23.31 | 0.84× | 0.82× | 4/20 | 2/20 |
| mix-low | 16.77 | 12.48 | 19.08 | 0.86× | 0.62× | 4/20 | 1/20 |
| mix-dense | 11.34 | 6.03 | 8.21 | 1.37× | 0.75× | 18/20 | 0/20 |
| mix-high | 16.21 | 11.02 | 18.80 | 0.89× | 0.59× | 3/20 | 0/20 |
| report-Q9-8 | 26.08 | 34.92 | 27.46 | 0.96× | 1.25× | 5/20 | 18/20 |
| report-Q14-8 | 46.03 | 87.36 | 45.54 | 1.03× | 1.75× | 15/20 | 20/20 |
| report-Q15-8 | 47.63 | 58.55 | 43.65 | 1.09× | 1.33× | 19/20 | 19/20 |
| report-Q9-100 | 218.58 | 453.12 | 215.51 | 1.01× | 2.02× | 13/20 | 19/20 |
| report-Q14-100 | 426.55 | 986.04 | 399.63 | 1.02× | 2.28× | 11/20 | 19/20 |
| report-Q15-100 | 397.19 | 619.52 | 403.48 | 1.05× | 1.62× | 13/20 | 20/20 |

[slots48-b](slots48-b.csv)

