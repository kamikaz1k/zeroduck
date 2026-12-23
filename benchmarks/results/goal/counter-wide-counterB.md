### counter-wide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 244.08 | 118.76 | 226.50 | 1.04× | 0.55× | 11/20 | 3/20 |
| pairs-runs | 8.72 | 18.14 | 8.67 | 1.01× | 2.16× | 10/20 | 20/20 |
| distinct-hot | 10.11 | 19.58 | 9.76 | 1.12× | 1.96× | 12/20 | 20/20 |
| exact-URL-8 | 115.45 | 164.79 | 135.91 | 0.87× | 1.31× | 5/20 | 16/20 |
| self-many-group | 52.35 | 53.65 | 55.41 | 0.93× | 0.88× | 6/20 | 7/20 |
| Q38 Title ranking | 16.15 | 40.78 | 15.85 | 1.00× | 2.62× | 10/20 | 20/20 |
| Q37 URL ranking | 31.61 | 62.70 | 30.77 | 1.03× | 2.04× | 12/20 | 19/20 |
| report-Q9-100 | 285.95 | 490.68 | 244.75 | 1.17× | 2.00× | 13/20 | 20/20 |
| report-Q11-100 | 57.18 | 137.92 | 58.89 | 1.00× | 2.39× | 10/20 | 20/20 |
| report-Q14-100 | 594.42 | 1252.30 | 559.86 | 1.03× | 2.53× | 11/20 | 19/20 |
| Q13 phrase ranking | 323.36 | 562.86 | 314.39 | 0.98× | 1.61× | 9/20 | 19/20 |
| Q6 distinct phrases | 341.11 | 487.74 | 338.69 | 0.98× | 1.54× | 9/20 | 20/20 |
| composite-hot | 7.02 | 8.22 | 6.45 | 1.13× | 1.30× | 14/20 | 19/20 |
| composite-wide | 33.87 | 22.99 | 35.17 | 0.97× | 0.65× | 9/20 | 1/20 |
| composite-sparse | 5.56 | 6.52 | 5.75 | 0.96× | 1.11× | 7/20 | 15/20 |
| composite-one | 20.34 | 20.46 | 21.24 | 0.94× | 0.99× | 6/20 | 10/20 |
| mix-both | 29.10 | 16.63 | 20.07 | 1.01× | 0.70× | 10/20 | 5/20 |
| mix-many | 21.05 | 14.38 | 20.61 | 1.00× | 0.65× | 10/20 | 0/20 |
| mix-long | 17.97 | 18.71 | 18.92 | 0.97× | 1.00× | 8/20 | 10/20 |
| mix-low | 28.37 | 18.81 | 33.94 | 1.06× | 0.64× | 11/20 | 1/20 |
| mix-dense | 11.70 | 6.55 | 11.25 | 1.03× | 0.58× | 13/20 | 0/20 |
| mix-high | 17.28 | 13.27 | 17.51 | 0.95× | 0.66× | 8/20 | 2/20 |
| report-Q15-8 | 49.37 | 63.29 | 49.97 | 0.98× | 1.22× | 7/20 | 18/20 |
| report-Q15-100 | 485.87 | 715.21 | 525.12 | 0.98× | 1.37× | 9/20 | 17/20 |

[counter48-b](counter48-b.csv)

