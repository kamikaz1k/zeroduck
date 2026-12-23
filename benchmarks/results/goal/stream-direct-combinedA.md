### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q9-100 | 241.93 | 416.77 | 227.83 | 1.04× | 1.92× | 14/20 | 19/20 |
| report-Q11-100 | 54.26 | 128.83 | 51.54 | 1.01× | 2.44× | 13/20 | 20/20 |
| report-Q14-100 | 412.36 | 882.96 | 391.91 | 1.07× | 2.30× | 13/20 | 20/20 |
| report-Q15-100 | 366.48 | 573.16 | 360.20 | 0.97× | 1.61× | 9/20 | 20/20 |
| report-Q9-8 | 27.44 | 35.13 | 30.11 | 0.97× | 1.19× | 7/20 | 15/20 |
| report-Q11-8 | 11.02 | 15.72 | 10.75 | 1.04× | 1.50× | 11/20 | 20/20 |
| report-Q14-8 | 46.47 | 78.37 | 44.36 | 1.04× | 1.72× | 16/20 | 19/20 |
| report-Q15-8 | 49.07 | 59.96 | 47.00 | 1.05× | 1.26× | 18/20 | 20/20 |
| mix-high | 15.83 | 11.64 | 15.26 | 1.04× | 0.75× | 12/20 | 1/20 |
| mix-low | 15.70 | 12.32 | 15.24 | 1.03× | 0.76× | 13/20 | 0/20 |
| mix-dense | 10.84 | 5.97 | 10.86 | 0.99× | 0.53× | 8/20 | 0/20 |
| mix-long | 20.84 | 22.04 | 19.87 | 0.99× | 0.96× | 9/20 | 9/20 |
| mix-many | 19.54 | 14.29 | 19.81 | 0.98× | 0.69× | 9/20 | 1/20 |
| mix-both | 15.21 | 10.76 | 15.35 | 1.00× | 0.71× | 10/20 | 1/20 |
| composite-one | 20.72 | 20.36 | 19.38 | 1.01× | 1.05× | 12/20 | 13/20 |
| composite-sparse | 5.53 | 6.79 | 5.48 | 1.00× | 1.17× | 10/20 | 18/20 |
| composite-hot | 5.88 | 7.27 | 5.79 | 1.02× | 1.26× | 11/20 | 20/20 |
| composite-wide | 25.50 | 19.12 | 26.38 | 1.01× | 0.69× | 12/20 | 0/20 |
| distinct-one | 24.30 | 30.89 | 23.71 | 0.99× | 1.26× | 9/20 | 19/20 |
| distinct-wide | 8.91 | 16.71 | 9.19 | 1.03× | 1.81× | 13/20 | 20/20 |
| distinct-hot | 9.20 | 17.41 | 9.10 | 1.06× | 1.99× | 13/20 | 20/20 |
| distinct-sparse | 5.73 | 6.41 | 5.75 | 1.02× | 1.09× | 11/20 | 15/20 |
| pairs-runs | 9.25 | 20.37 | 9.31 | 0.97× | 2.15× | 9/20 | 20/20 |
| pairs-shuffled | 21.73 | 30.74 | 21.99 | 0.99× | 1.38× | 9/20 | 18/20 |
| pairs-taxi | 167.10 | 101.68 | 171.27 | 1.01× | 0.57× | 12/20 | 2/20 |
| pairs-quantity | 536.58 | 532.49 | 594.50 | 0.90× | 0.89× | 5/20 | 8/20 |
| pairs-regions | 20.88 | 16.30 | 20.99 | 0.99× | 0.77× | 8/20 | 0/20 |
| pairs-engine | 19.59 | 36.45 | 20.79 | 0.97× | 1.74× | 7/20 | 20/20 |
| pairs-counter | 15.61 | 31.82 | 15.54 | 1.00× | 2.03× | 10/20 | 20/20 |
| pairs-refresh | 24.12 | 35.59 | 24.07 | 1.01× | 1.43× | 14/20 | 20/20 |
| Q6 distinct phrases | 263.14 | 427.29 | 266.84 | 1.00× | 1.56× | 10/20 | 18/20 |
| Q13 phrase ranking | 269.32 | 422.15 | 288.47 | 0.95× | 1.54× | 8/20 | 20/20 |
| Q37 URL ranking | 26.32 | 54.75 | 26.18 | 1.01× | 2.04× | 11/20 | 20/20 |
| Q38 Title ranking | 13.81 | 37.83 | 13.79 | 1.00× | 2.67× | 10/20 | 20/20 |
| self-many-group | 54.12 | 49.48 | 50.49 | 0.99× | 0.98× | 8/20 | 6/20 |
| self-spread-group | 15.32 | 23.02 | 16.93 | 0.95× | 1.40× | 7/20 | 20/20 |
| short-collisions-exact | 2.68 | 3.32 | 2.61 | 1.01× | 1.19× | 13/20 | 17/20 |

[combined48-a](combined48-a.csv)

