### cycle-page versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 310.50 | 580.75 | 291.50 | 1.00× | 2.04× | 10/20 | 19/20 |
| report-Q11-100 | 60.40 | 148.98 | 64.46 | 0.97× | 2.32× | 9/20 | 20/20 |
| report-Q14-100 | 487.36 | 1069.45 | 526.82 | 0.95× | 2.13× | 8/20 | 19/20 |
| report-Q9-8 | 32.69 | 42.97 | 33.77 | 1.00× | 1.33× | 10/20 | 18/20 |
| report-Q11-8 | 10.51 | 15.19 | 10.62 | 0.99× | 1.43× | 10/20 | 20/20 |
| report-Q14-8 | 54.38 | 98.96 | 53.61 | 1.06× | 1.80× | 14/20 | 20/20 |
| pairs-runs | 8.27 | 19.07 | 8.00 | 1.00× | 2.33× | 10/20 | 20/20 |
| pairs-shuffled | 26.93 | 34.31 | 22.58 | 1.20× | 1.59× | 16/20 | 18/20 |
| pairs-taxi | 208.04 | 114.17 | 96.40 | 2.12× | 1.13× | 18/20 | 16/20 |
| pairs-quantity | 674.66 | 706.72 | 724.12 | 0.92× | 0.93× | 8/20 | 9/20 |
| pairs-regions | 23.89 | 19.74 | 19.73 | 1.21× | 0.98× | 19/20 | 9/20 |
| pairs-engine | 27.16 | 45.50 | 24.62 | 1.10× | 1.86× | 12/20 | 19/20 |
| pairs-counter | 19.88 | 42.15 | 18.75 | 1.04× | 2.23× | 11/20 | 20/20 |
| pairs-refresh | 28.19 | 38.10 | 22.91 | 1.31× | 1.70× | 18/20 | 19/20 |
| distinct-wide | 11.27 | 24.90 | 12.64 | 0.92× | 2.01× | 8/20 | 20/20 |
| distinct-sparse | 8.37 | 8.79 | 9.42 | 1.00× | 1.08× | 10/20 | 13/20 |
| distinct-hot | 11.48 | 24.41 | 11.39 | 1.02× | 1.95× | 12/20 | 19/20 |
| users8 | 9.73 | 25.87 | 10.64 | 0.96× | 2.54× | 5/20 | 20/20 |
| distinct-one | 24.27 | 29.07 | 23.83 | 1.03× | 1.24× | 13/20 | 20/20 |
| report-Q15-8 | 55.87 | 75.06 | 58.92 | 0.96× | 1.29× | 7/20 | 18/20 |
| degree-single | 18.20 | 18.71 | 18.38 | 1.00× | 1.04× | 10/20 | 15/20 |
| degree-common | 14.02 | 19.01 | 15.16 | 0.92× | 1.30× | 6/20 | 19/20 |
| degree-unique | 23.10 | 28.40 | 23.35 | 1.00× | 1.26× | 10/20 | 20/20 |

[cycle48-a](cycle48-a.csv)

