### counter-half versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 244.08 | 118.76 | 241.31 | 0.87× | 0.52× | 6/20 | 2/20 |
| pairs-runs | 8.72 | 18.14 | 8.32 | 1.02× | 2.12× | 10/20 | 20/20 |
| distinct-hot | 10.11 | 19.58 | 9.63 | 1.04× | 2.04× | 11/20 | 20/20 |
| exact-URL-8 | 115.45 | 164.79 | 124.86 | 0.92× | 1.32× | 4/20 | 18/20 |
| self-many-group | 52.35 | 53.65 | 52.65 | 1.02× | 1.00× | 13/20 | 10/20 |
| Q38 Title ranking | 16.15 | 40.78 | 15.59 | 0.95× | 2.53× | 7/20 | 19/20 |
| Q37 URL ranking | 31.61 | 62.70 | 30.36 | 1.04× | 2.18× | 13/20 | 20/20 |
| report-Q9-100 | 285.95 | 490.68 | 255.90 | 1.16× | 1.97× | 14/20 | 18/20 |
| report-Q11-100 | 57.18 | 137.92 | 61.43 | 0.99× | 2.33× | 9/20 | 19/20 |
| report-Q14-100 | 594.42 | 1252.30 | 628.28 | 0.92× | 2.39× | 8/20 | 19/20 |
| Q13 phrase ranking | 323.36 | 562.86 | 316.11 | 0.97× | 1.56× | 8/20 | 17/20 |
| Q6 distinct phrases | 341.11 | 487.74 | 307.31 | 0.94× | 1.59× | 9/20 | 17/20 |
| composite-hot | 7.02 | 8.22 | 6.48 | 1.05× | 1.24× | 13/20 | 17/20 |
| composite-wide | 33.87 | 22.99 | 30.34 | 1.03× | 0.69× | 11/20 | 0/20 |
| composite-sparse | 5.56 | 6.52 | 5.88 | 0.99× | 1.12× | 9/20 | 17/20 |
| composite-one | 20.34 | 20.46 | 20.46 | 0.99× | 0.99× | 8/20 | 9/20 |
| mix-both | 29.10 | 16.63 | 25.12 | 1.01× | 0.66× | 10/20 | 4/20 |
| mix-many | 21.05 | 14.38 | 20.58 | 0.95× | 0.70× | 8/20 | 1/20 |
| mix-long | 17.97 | 18.71 | 18.58 | 0.99× | 1.00× | 10/20 | 10/20 |
| mix-low | 28.37 | 18.81 | 25.49 | 1.14× | 0.65× | 16/20 | 4/20 |
| mix-dense | 11.70 | 6.55 | 12.05 | 0.98× | 0.54× | 8/20 | 0/20 |
| mix-high | 17.28 | 13.27 | 18.49 | 0.92× | 0.71× | 7/20 | 0/20 |
| report-Q15-8 | 49.37 | 63.29 | 51.07 | 0.96× | 1.24× | 8/20 | 18/20 |
| report-Q15-100 | 485.87 | 715.21 | 465.02 | 1.00× | 1.60× | 10/20 | 16/20 |

[counter48-b](counter48-b.csv)

