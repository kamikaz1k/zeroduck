### direct-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.93 | 416.77 | 196.08 | 1.21× | 2.13× | 19/20 | 20/20 |
| report-Q11-100 | 54.26 | 128.83 | 52.22 | 1.00× | 2.32× | 10/20 | 20/20 |
| report-Q14-100 | 412.36 | 882.96 | 374.56 | 1.07× | 2.21× | 17/20 | 20/20 |
| report-Q15-100 | 366.48 | 573.16 | 353.96 | 1.04× | 1.68× | 12/20 | 20/20 |
| report-Q9-8 | 27.44 | 35.13 | 26.76 | 1.06× | 1.28× | 13/20 | 17/20 |
| report-Q11-8 | 11.02 | 15.72 | 12.92 | 0.97× | 1.44× | 7/20 | 19/20 |
| report-Q14-8 | 46.47 | 78.37 | 45.35 | 1.04× | 1.70× | 13/20 | 20/20 |
| report-Q15-8 | 49.07 | 59.96 | 47.16 | 1.04× | 1.26× | 16/20 | 20/20 |
| mix-high | 15.83 | 11.64 | 15.17 | 1.03× | 0.74× | 14/20 | 1/20 |
| mix-low | 15.70 | 12.32 | 15.23 | 1.05× | 0.77× | 14/20 | 2/20 |
| mix-dense | 10.84 | 5.97 | 10.83 | 0.98× | 0.53× | 7/20 | 0/20 |
| mix-long | 20.84 | 22.04 | 27.89 | 0.85× | 0.82× | 6/20 | 7/20 |
| mix-many | 19.54 | 14.29 | 19.58 | 0.95× | 0.67× | 8/20 | 1/20 |
| mix-both | 15.21 | 10.76 | 15.40 | 1.03× | 0.70× | 11/20 | 1/20 |
| composite-one | 20.72 | 20.36 | 19.72 | 1.01× | 1.04× | 10/20 | 13/20 |
| composite-sparse | 5.53 | 6.79 | 5.38 | 1.04× | 1.20× | 13/20 | 17/20 |
| composite-hot | 5.88 | 7.27 | 5.92 | 0.98× | 1.26× | 8/20 | 18/20 |
| composite-wide | 25.50 | 19.12 | 27.06 | 0.96× | 0.72× | 8/20 | 0/20 |
| distinct-one | 24.30 | 30.89 | 22.66 | 1.01× | 1.32× | 13/20 | 19/20 |
| distinct-wide | 8.91 | 16.71 | 11.51 | 0.99× | 1.50× | 8/20 | 20/20 |
| distinct-hot | 9.20 | 17.41 | 8.64 | 1.08× | 2.03× | 18/20 | 20/20 |
| distinct-sparse | 5.73 | 6.41 | 5.72 | 1.07× | 1.13× | 12/20 | 20/20 |
| pairs-runs | 9.25 | 20.37 | 8.91 | 1.05× | 2.26× | 13/20 | 20/20 |
| pairs-shuffled | 21.73 | 30.74 | 20.72 | 1.06× | 1.46× | 14/20 | 18/20 |
| pairs-taxi | 167.10 | 101.68 | 165.46 | 1.00× | 0.60× | 10/20 | 1/20 |
| pairs-quantity | 536.58 | 532.49 | 534.31 | 0.99× | 0.99× | 9/20 | 10/20 |
| pairs-regions | 20.88 | 16.30 | 19.93 | 1.04× | 0.82× | 17/20 | 0/20 |
| pairs-engine | 19.59 | 36.45 | 18.98 | 1.06× | 1.94× | 16/20 | 20/20 |
| pairs-counter | 15.61 | 31.82 | 15.13 | 1.03× | 2.08× | 15/20 | 20/20 |
| pairs-refresh | 24.12 | 35.59 | 23.24 | 1.05× | 1.44× | 17/20 | 20/20 |
| Q6 distinct phrases | 263.14 | 427.29 | 254.82 | 0.99× | 1.64× | 9/20 | 19/20 |
| Q13 phrase ranking | 269.32 | 422.15 | 265.48 | 0.98× | 1.52× | 9/20 | 19/20 |
| Q37 URL ranking | 26.32 | 54.75 | 25.95 | 1.01× | 2.09× | 12/20 | 20/20 |
| Q38 Title ranking | 13.81 | 37.83 | 14.40 | 0.95× | 2.47× | 5/20 | 20/20 |
| self-many-group | 54.12 | 49.48 | 51.41 | 0.97× | 0.96× | 9/20 | 6/20 |
| self-spread-group | 15.32 | 23.02 | 15.16 | 0.99× | 1.54× | 9/20 | 18/20 |
| short-collisions-exact | 2.68 | 3.32 | 2.69 | 1.02× | 1.16× | 11/20 | 15/20 |

[combined48-a](combined48-a.csv)

