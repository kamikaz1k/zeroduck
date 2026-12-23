### counter-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 244.08 | 118.76 | 248.00 | 0.97× | 0.55× | 9/20 | 1/20 |
| pairs-runs | 8.72 | 18.14 | 8.06 | 1.06× | 2.33× | 15/20 | 20/20 |
| distinct-hot | 10.11 | 19.58 | 9.77 | 1.08× | 2.02× | 12/20 | 19/20 |
| exact-URL-8 | 115.45 | 164.79 | 120.75 | 0.94× | 1.41× | 6/20 | 20/20 |
| self-many-group | 52.35 | 53.65 | 51.43 | 1.05× | 1.00× | 15/20 | 10/20 |
| Q38 Title ranking | 16.15 | 40.78 | 14.82 | 1.01× | 2.70× | 11/20 | 20/20 |
| Q37 URL ranking | 31.61 | 62.70 | 30.10 | 0.99× | 2.12× | 9/20 | 17/20 |
| report-Q9-100 | 285.95 | 490.68 | 235.84 | 1.15× | 2.05× | 15/20 | 19/20 |
| report-Q11-100 | 57.18 | 137.92 | 60.81 | 0.98× | 2.37× | 9/20 | 20/20 |
| report-Q14-100 | 594.42 | 1252.30 | 553.49 | 1.05× | 2.16× | 11/20 | 18/20 |
| Q13 phrase ranking | 323.36 | 562.86 | 317.57 | 0.98× | 1.62× | 9/20 | 16/20 |
| Q6 distinct phrases | 341.11 | 487.74 | 310.38 | 0.99× | 1.56× | 9/20 | 18/20 |
| composite-hot | 7.02 | 8.22 | 6.49 | 1.13× | 1.30× | 15/20 | 19/20 |
| composite-wide | 33.87 | 22.99 | 32.13 | 1.03× | 0.69× | 12/20 | 2/20 |
| composite-sparse | 5.56 | 6.52 | 5.58 | 0.98× | 1.14× | 6/20 | 17/20 |
| composite-one | 20.34 | 20.46 | 20.90 | 0.94× | 0.97× | 5/20 | 7/20 |
| mix-both | 29.10 | 16.63 | 25.56 | 1.13× | 0.71× | 13/20 | 2/20 |
| mix-many | 21.05 | 14.38 | 19.82 | 1.09× | 0.73× | 13/20 | 0/20 |
| mix-long | 17.97 | 18.71 | 17.74 | 1.02× | 1.06× | 11/20 | 14/20 |
| mix-low | 28.37 | 18.81 | 31.89 | 0.88× | 0.54× | 8/20 | 1/20 |
| mix-dense | 11.70 | 6.55 | 10.96 | 1.05× | 0.58× | 16/20 | 0/20 |
| mix-high | 17.28 | 13.27 | 18.17 | 0.94× | 0.72× | 9/20 | 1/20 |
| report-Q15-8 | 49.37 | 63.29 | 49.87 | 1.00× | 1.25× | 10/20 | 20/20 |
| report-Q15-100 | 485.87 | 715.21 | 472.53 | 1.05× | 1.61× | 11/20 | 19/20 |

[counter48-b](counter48-b.csv)

