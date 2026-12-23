### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.03 | 3.86 | 3.00 | 1.01× | 1.24× | 11/20 | 16/20 |
| self-spread-group | 12.37 | 19.52 | 12.99 | 0.95× | 1.46× | 3/20 | 20/20 |
| self-many-group | 48.50 | 50.24 | 53.32 | 0.97× | 0.94× | 9/20 | 6/20 |
| Q38 Title ranking | 13.34 | 35.30 | 13.16 | 1.02× | 2.63× | 11/20 | 19/20 |
| Q37 URL ranking | 26.15 | 56.00 | 26.10 | 1.00× | 2.12× | 11/20 | 19/20 |
| Q13 phrase ranking | 281.31 | 463.18 | 262.39 | 1.04× | 1.80× | 12/20 | 20/20 |
| Q6 distinct phrases | 264.53 | 444.75 | 276.84 | 1.05× | 1.62× | 11/20 | 18/20 |
| pairs-refresh | 29.87 | 37.77 | 24.17 | 1.10× | 1.45× | 15/20 | 16/20 |
| pairs-counter | 17.89 | 35.46 | 18.38 | 0.94× | 1.91× | 6/20 | 18/20 |
| pairs-engine | 21.26 | 37.08 | 19.59 | 1.03× | 1.87× | 13/20 | 20/20 |
| pairs-regions | 22.13 | 18.81 | 21.17 | 1.07× | 0.90× | 17/20 | 6/20 |
| pairs-quantity | 674.12 | 557.21 | 616.80 | 1.05× | 0.93× | 13/20 | 6/20 |
| pairs-taxi | 178.68 | 105.42 | 165.77 | 1.05× | 0.59× | 12/20 | 0/20 |
| pairs-shuffled | 21.17 | 29.19 | 19.21 | 1.10× | 1.51× | 20/20 | 20/20 |
| pairs-runs | 7.30 | 15.89 | 7.23 | 1.03× | 2.18× | 13/20 | 20/20 |
| distinct-sparse | 5.61 | 6.25 | 5.77 | 0.97× | 1.09× | 8/20 | 17/20 |
| distinct-hot | 10.12 | 20.01 | 9.14 | 1.04× | 2.12× | 12/20 | 20/20 |
| distinct-wide | 10.84 | 18.85 | 9.21 | 1.00× | 1.94× | 9/20 | 20/20 |
| distinct-one | 24.01 | 29.68 | 22.72 | 1.04× | 1.22× | 12/20 | 19/20 |
| composite-wide | 25.84 | 17.75 | 24.77 | 1.03× | 0.71× | 14/20 | 1/20 |
| composite-hot | 6.72 | 8.13 | 6.88 | 0.98× | 1.21× | 8/20 | 20/20 |
| composite-sparse | 5.32 | 6.00 | 5.48 | 0.96× | 1.10× | 4/20 | 16/20 |
| composite-one | 19.74 | 19.27 | 21.44 | 0.92× | 0.91× | 2/20 | 6/20 |
| mix-both | 15.58 | 10.97 | 15.53 | 0.98× | 0.68× | 9/20 | 1/20 |
| mix-many | 19.51 | 13.47 | 18.78 | 1.00× | 0.74× | 10/20 | 3/20 |
| mix-long | 17.12 | 15.80 | 17.51 | 0.98× | 0.85× | 9/20 | 4/20 |
| mix-dense | 11.22 | 5.93 | 11.60 | 0.96× | 0.53× | 9/20 | 0/20 |
| mix-low | 16.59 | 12.69 | 16.96 | 1.00× | 0.74× | 10/20 | 0/20 |
| mix-high | 16.16 | 11.49 | 16.46 | 0.99× | 0.70× | 9/20 | 0/20 |
| report-Q15-8 | 48.77 | 61.37 | 46.93 | 1.04× | 1.29× | 14/20 | 19/20 |
| report-Q14-8 | 45.04 | 75.87 | 42.89 | 1.03× | 1.77× | 17/20 | 20/20 |
| report-Q11-8 | 11.53 | 15.73 | 10.77 | 1.06× | 1.47× | 15/20 | 20/20 |
| report-Q9-8 | 26.10 | 33.98 | 25.19 | 1.00× | 1.28× | 10/20 | 20/20 |
| report-Q15-100 | 395.21 | 660.90 | 334.50 | 1.08× | 1.78× | 15/20 | 18/20 |
| report-Q14-100 | 414.28 | 1070.02 | 408.94 | 1.05× | 2.58× | 11/20 | 19/20 |
| report-Q11-100 | 51.04 | 124.46 | 50.85 | 0.98× | 2.40× | 9/20 | 20/20 |
| report-Q9-100 | 218.12 | 444.46 | 221.39 | 1.03× | 2.01× | 12/20 | 19/20 |

[combined48-b](combined48-b.csv)

