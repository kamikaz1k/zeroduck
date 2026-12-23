### bank-peek versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-27-exact | 1053.92 | 487.40 | 965.29 | 1.11× | 0.45× | 11/20 | 0/20 |
| large-17-group | 457.01 | 285.15 | 378.18 | 1.16× | 0.77× | 17/20 | 2/20 |
| large-8-exact | 155.47 | 89.36 | 127.02 | 1.18× | 0.70× | 19/20 | 2/20 |
| large-4-exact | 62.09 | 48.64 | 60.65 | 1.00× | 0.78× | 10/20 | 1/20 |
| short-be7-group | 3.00 | 4.47 | 3.13 | 0.99× | 1.47× | 10/20 | 19/20 |
| short-collisions-exact | 3.83 | 3.87 | 3.69 | 1.06× | 1.02× | 13/20 | 10/20 |
| self-spread-group | 14.08 | 20.75 | 13.58 | 1.02× | 1.47× | 13/20 | 20/20 |
| self-many-group | 50.48 | 44.08 | 50.91 | 1.00× | 0.89× | 10/20 | 5/20 |
| self-hot-group | 14.70 | 23.19 | 14.59 | 1.00× | 1.50× | 10/20 | 19/20 |
| self-many-exact | 35.45 | 45.52 | 34.42 | 1.03× | 1.28× | 12/20 | 18/20 |
| exact-Referer-8 | 124.21 | 171.39 | 137.98 | 0.98× | 1.28× | 10/20 | 17/20 |
| exact-URL-8 | 133.40 | 196.33 | 129.98 | 0.96× | 1.43× | 8/20 | 18/20 |
| exact-Title-8 | 148.26 | 214.69 | 151.70 | 0.96× | 1.41× | 9/20 | 19/20 |
| Q38 Title ranking | 13.27 | 35.27 | 13.63 | 0.99× | 2.56× | 7/20 | 20/20 |
| Q37 URL ranking | 27.42 | 58.44 | 28.78 | 1.00× | 2.04× | 10/20 | 19/20 |
| report-Q15-8 | 60.83 | 73.20 | 60.04 | 0.97× | 1.24× | 8/20 | 16/20 |
| report-Q14-8 | 49.71 | 85.83 | 50.87 | 1.02× | 1.68× | 11/20 | 19/20 |
| top8 | 37.43 | 49.43 | 34.46 | 1.05× | 1.41× | 13/20 | 18/20 |
| phrases8 | 33.69 | 47.29 | 32.76 | 0.97× | 1.45× | 9/20 | 18/20 |
| report-Q15-100 | 539.61 | 814.28 | 494.91 | 1.07× | 1.62× | 13/20 | 18/20 |
| report-Q14-100 | 485.40 | 1265.90 | 502.39 | 0.95× | 2.50× | 9/20 | 19/20 |
| Q13 phrase ranking | 322.33 | 625.27 | 284.47 | 1.07× | 2.03× | 15/20 | 20/20 |
| Q6 distinct phrases | 296.35 | 476.92 | 290.86 | 1.03× | 1.66× | 11/20 | 17/20 |

[bank48-b](bank48-b.csv)

