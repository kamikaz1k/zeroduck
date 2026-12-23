### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.93 | 416.77 | 197.77 | 1.16× | 2.10× | 16/20 | 19/20 |
| report-Q11-100 | 54.26 | 128.83 | 53.06 | 1.01× | 2.44× | 13/20 | 20/20 |
| report-Q14-100 | 412.36 | 882.96 | 346.62 | 1.18× | 2.48× | 19/20 | 20/20 |
| report-Q15-100 | 366.48 | 573.16 | 405.63 | 0.99× | 1.40× | 9/20 | 19/20 |
| report-Q9-8 | 27.44 | 35.13 | 27.18 | 1.02× | 1.28× | 13/20 | 19/20 |
| report-Q11-8 | 11.02 | 15.72 | 10.10 | 1.09× | 1.52× | 13/20 | 19/20 |
| report-Q14-8 | 46.47 | 78.37 | 46.09 | 1.02× | 1.67× | 13/20 | 20/20 |
| report-Q15-8 | 49.07 | 59.96 | 47.91 | 1.03× | 1.21× | 15/20 | 20/20 |
| mix-high | 15.83 | 11.64 | 15.47 | 1.01× | 0.72× | 11/20 | 1/20 |
| mix-low | 15.70 | 12.32 | 15.65 | 1.01× | 0.73× | 11/20 | 3/20 |
| mix-dense | 10.84 | 5.97 | 11.27 | 0.98× | 0.53× | 9/20 | 0/20 |
| mix-long | 20.84 | 22.04 | 23.22 | 0.96× | 0.92× | 10/20 | 10/20 |
| mix-many | 19.54 | 14.29 | 20.52 | 0.93× | 0.68× | 8/20 | 0/20 |
| mix-both | 15.21 | 10.76 | 15.80 | 0.98× | 0.66× | 8/20 | 0/20 |
| composite-one | 20.72 | 20.36 | 20.45 | 0.96× | 1.00× | 8/20 | 10/20 |
| composite-sparse | 5.53 | 6.79 | 5.64 | 1.01× | 1.14× | 11/20 | 17/20 |
| composite-hot | 5.88 | 7.27 | 5.81 | 0.98× | 1.24× | 8/20 | 20/20 |
| composite-wide | 25.50 | 19.12 | 25.57 | 1.00× | 0.71× | 10/20 | 0/20 |
| distinct-one | 24.30 | 30.89 | 24.32 | 0.98× | 1.26× | 9/20 | 20/20 |
| distinct-wide | 8.91 | 16.71 | 8.08 | 1.06× | 2.06× | 16/20 | 20/20 |
| distinct-hot | 9.20 | 17.41 | 8.73 | 1.06× | 2.03× | 18/20 | 20/20 |
| distinct-sparse | 5.73 | 6.41 | 5.72 | 1.01× | 1.12× | 11/20 | 17/20 |
| pairs-runs | 9.25 | 20.37 | 8.86 | 1.02× | 2.24× | 12/20 | 20/20 |
| pairs-shuffled | 21.73 | 30.74 | 20.21 | 1.08× | 1.47× | 15/20 | 20/20 |
| pairs-taxi | 167.10 | 101.68 | 162.83 | 1.00× | 0.59× | 10/20 | 1/20 |
| pairs-quantity | 536.58 | 532.49 | 571.57 | 0.95× | 0.89× | 7/20 | 7/20 |
| pairs-regions | 20.88 | 16.30 | 19.86 | 1.06× | 0.81× | 16/20 | 0/20 |
| pairs-engine | 19.59 | 36.45 | 18.90 | 1.04× | 1.93× | 14/20 | 20/20 |
| pairs-counter | 15.61 | 31.82 | 15.31 | 1.02× | 2.08× | 14/20 | 20/20 |
| pairs-refresh | 24.12 | 35.59 | 23.46 | 1.04× | 1.48× | 14/20 | 17/20 |
| Q6 distinct phrases | 263.14 | 427.29 | 236.09 | 1.06× | 1.84× | 17/20 | 20/20 |
| Q13 phrase ranking | 269.32 | 422.15 | 249.21 | 1.07× | 1.65× | 16/20 | 19/20 |
| Q37 URL ranking | 26.32 | 54.75 | 26.42 | 1.00× | 2.06× | 10/20 | 20/20 |
| Q38 Title ranking | 13.81 | 37.83 | 14.34 | 1.00× | 2.62× | 10/20 | 20/20 |
| self-many-group | 54.12 | 49.48 | 54.75 | 0.95× | 0.92× | 7/20 | 6/20 |
| self-spread-group | 15.32 | 23.02 | 16.87 | 0.96× | 1.41× | 7/20 | 19/20 |
| short-collisions-exact | 2.68 | 3.32 | 2.64 | 1.00× | 1.14× | 10/20 | 16/20 |

[combined48-a](combined48-a.csv)

