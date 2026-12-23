### stream-direct versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.03 | 3.86 | 3.40 | 1.03× | 1.26× | 12/20 | 15/20 |
| self-spread-group | 12.37 | 19.52 | 12.45 | 0.99× | 1.53× | 9/20 | 20/20 |
| self-many-group | 48.50 | 50.24 | 49.86 | 1.01× | 0.96× | 11/20 | 7/20 |
| Q38 Title ranking | 13.34 | 35.30 | 13.19 | 1.00× | 2.65× | 12/20 | 20/20 |
| Q37 URL ranking | 26.15 | 56.00 | 26.05 | 0.99× | 2.15× | 9/20 | 20/20 |
| Q13 phrase ranking | 281.31 | 463.18 | 274.22 | 1.08× | 1.65× | 12/20 | 18/20 |
| Q6 distinct phrases | 264.53 | 444.75 | 258.63 | 1.01× | 1.64× | 11/20 | 20/20 |
| pairs-refresh | 29.87 | 37.77 | 26.72 | 1.01× | 1.35× | 11/20 | 18/20 |
| pairs-counter | 17.89 | 35.46 | 18.05 | 1.00× | 1.96× | 9/20 | 20/20 |
| pairs-engine | 21.26 | 37.08 | 20.79 | 1.02× | 1.74× | 11/20 | 20/20 |
| pairs-regions | 22.13 | 18.81 | 22.15 | 1.02× | 0.86× | 12/20 | 2/20 |
| pairs-quantity | 674.12 | 557.21 | 597.40 | 1.06× | 0.95× | 12/20 | 9/20 |
| pairs-taxi | 178.68 | 105.42 | 173.36 | 1.01× | 0.57× | 11/20 | 0/20 |
| pairs-shuffled | 21.17 | 29.19 | 21.00 | 1.00× | 1.39× | 9/20 | 20/20 |
| pairs-runs | 7.30 | 15.89 | 7.39 | 0.99× | 2.14× | 8/20 | 20/20 |
| distinct-sparse | 5.61 | 6.25 | 5.47 | 1.02× | 1.15× | 12/20 | 18/20 |
| distinct-hot | 10.12 | 20.01 | 10.12 | 0.99× | 1.97× | 9/20 | 20/20 |
| distinct-wide | 10.84 | 18.85 | 9.76 | 0.94× | 1.86× | 7/20 | 20/20 |
| distinct-one | 24.01 | 29.68 | 23.58 | 1.01× | 1.24× | 11/20 | 17/20 |
| composite-wide | 25.84 | 17.75 | 24.84 | 1.01× | 0.71× | 12/20 | 0/20 |
| composite-hot | 6.72 | 8.13 | 7.09 | 0.98× | 1.16× | 7/20 | 18/20 |
| composite-sparse | 5.32 | 6.00 | 5.40 | 0.99× | 1.14× | 9/20 | 16/20 |
| composite-one | 19.74 | 19.27 | 19.74 | 1.00× | 0.99× | 10/20 | 10/20 |
| mix-both | 15.58 | 10.97 | 15.65 | 0.99× | 0.70× | 10/20 | 1/20 |
| mix-many | 19.51 | 13.47 | 19.57 | 0.97× | 0.72× | 7/20 | 0/20 |
| mix-long | 17.12 | 15.80 | 17.60 | 1.01× | 0.88× | 10/20 | 7/20 |
| mix-dense | 11.22 | 5.93 | 11.92 | 0.97× | 0.52× | 8/20 | 0/20 |
| mix-low | 16.59 | 12.69 | 16.26 | 1.01× | 0.73× | 12/20 | 0/20 |
| mix-high | 16.16 | 11.49 | 16.35 | 1.02× | 0.70× | 12/20 | 0/20 |
| report-Q15-8 | 48.77 | 61.37 | 47.66 | 1.03× | 1.28× | 16/20 | 17/20 |
| report-Q14-8 | 45.04 | 75.87 | 43.19 | 1.04× | 1.77× | 16/20 | 20/20 |
| report-Q11-8 | 11.53 | 15.73 | 10.41 | 1.08× | 1.42× | 11/20 | 18/20 |
| report-Q9-8 | 26.10 | 33.98 | 25.65 | 1.00× | 1.31× | 10/20 | 19/20 |
| report-Q15-100 | 395.21 | 660.90 | 390.41 | 0.98× | 1.72× | 10/20 | 17/20 |
| report-Q14-100 | 414.28 | 1070.02 | 441.70 | 0.98× | 2.63× | 8/20 | 19/20 |
| report-Q11-100 | 51.04 | 124.46 | 51.80 | 0.99× | 2.33× | 8/20 | 20/20 |
| report-Q9-100 | 218.12 | 444.46 | 223.80 | 0.98× | 2.04× | 7/20 | 19/20 |

[combined48-b](combined48-b.csv)

