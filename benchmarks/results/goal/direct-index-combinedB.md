### direct-index versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.03 | 3.86 | 3.09 | 1.04× | 1.25× | 13/20 | 18/20 |
| self-spread-group | 12.37 | 19.52 | 12.66 | 0.97× | 1.49× | 8/20 | 20/20 |
| self-many-group | 48.50 | 50.24 | 52.68 | 0.97× | 0.92× | 9/20 | 6/20 |
| Q38 Title ranking | 13.34 | 35.30 | 13.32 | 1.00× | 2.64× | 9/20 | 20/20 |
| Q37 URL ranking | 26.15 | 56.00 | 26.29 | 0.99× | 2.12× | 7/20 | 20/20 |
| Q13 phrase ranking | 281.31 | 463.18 | 290.09 | 1.05× | 1.66× | 11/20 | 20/20 |
| Q6 distinct phrases | 264.53 | 444.75 | 270.19 | 1.03× | 1.70× | 11/20 | 20/20 |
| pairs-refresh | 29.87 | 37.77 | 28.44 | 1.05× | 1.38× | 12/20 | 17/20 |
| pairs-counter | 17.89 | 35.46 | 18.46 | 1.03× | 2.02× | 13/20 | 20/20 |
| pairs-engine | 21.26 | 37.08 | 20.06 | 1.05× | 1.83× | 13/20 | 20/20 |
| pairs-regions | 22.13 | 18.81 | 21.49 | 1.06× | 0.87× | 14/20 | 4/20 |
| pairs-quantity | 674.12 | 557.21 | 629.20 | 1.03× | 0.91× | 12/20 | 8/20 |
| pairs-taxi | 178.68 | 105.42 | 168.88 | 1.04× | 0.57× | 11/20 | 0/20 |
| pairs-shuffled | 21.17 | 29.19 | 19.35 | 1.08× | 1.45× | 18/20 | 20/20 |
| pairs-runs | 7.30 | 15.89 | 7.20 | 1.02× | 2.19× | 13/20 | 20/20 |
| distinct-sparse | 5.61 | 6.25 | 5.78 | 0.97× | 1.11× | 7/20 | 19/20 |
| distinct-hot | 10.12 | 20.01 | 9.19 | 1.13× | 2.17× | 18/20 | 20/20 |
| distinct-wide | 10.84 | 18.85 | 8.35 | 1.07× | 2.13× | 13/20 | 20/20 |
| distinct-one | 24.01 | 29.68 | 23.82 | 1.03× | 1.28× | 11/20 | 20/20 |
| composite-wide | 25.84 | 17.75 | 24.94 | 1.00× | 0.68× | 10/20 | 0/20 |
| composite-hot | 6.72 | 8.13 | 6.67 | 1.02× | 1.22× | 13/20 | 18/20 |
| composite-sparse | 5.32 | 6.00 | 5.27 | 1.01× | 1.15× | 14/20 | 18/20 |
| composite-one | 19.74 | 19.27 | 20.23 | 0.95× | 0.95× | 7/20 | 8/20 |
| mix-both | 15.58 | 10.97 | 15.50 | 0.99× | 0.68× | 8/20 | 0/20 |
| mix-many | 19.51 | 13.47 | 20.08 | 1.00× | 0.71× | 10/20 | 2/20 |
| mix-long | 17.12 | 15.80 | 17.94 | 0.95× | 0.83× | 9/20 | 5/20 |
| mix-dense | 11.22 | 5.93 | 11.27 | 0.98× | 0.53× | 8/20 | 0/20 |
| mix-low | 16.59 | 12.69 | 16.82 | 0.98× | 0.74× | 7/20 | 0/20 |
| mix-high | 16.16 | 11.49 | 16.38 | 1.00× | 0.71× | 10/20 | 0/20 |
| report-Q15-8 | 48.77 | 61.37 | 47.86 | 1.03× | 1.31× | 12/20 | 19/20 |
| report-Q14-8 | 45.04 | 75.87 | 43.53 | 1.04× | 1.78× | 18/20 | 20/20 |
| report-Q11-8 | 11.53 | 15.73 | 11.68 | 0.97× | 1.41× | 8/20 | 17/20 |
| report-Q9-8 | 26.10 | 33.98 | 25.40 | 1.03× | 1.33× | 13/20 | 20/20 |
| report-Q15-100 | 395.21 | 660.90 | 354.57 | 1.09× | 1.78× | 14/20 | 20/20 |
| report-Q14-100 | 414.28 | 1070.02 | 404.49 | 1.04× | 2.54× | 14/20 | 20/20 |
| report-Q11-100 | 51.04 | 124.46 | 51.42 | 1.01× | 2.42× | 13/20 | 20/20 |
| report-Q9-100 | 218.12 | 444.46 | 209.94 | 1.09× | 2.17× | 14/20 | 19/20 |

[combined48-b](combined48-b.csv)

