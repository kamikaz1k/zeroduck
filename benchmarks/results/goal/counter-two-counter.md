### counter-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 445.25 | 688.11 | 456.67 | 0.99× | 1.54× | 19/40 | 37/40 |
| report-Q15-8 | 50.14 | 63.88 | 50.81 | 0.99× | 1.24× | 18/40 | 39/40 |
| mix-high | 17.75 | 13.84 | 18.85 | 0.93× | 0.70× | 15/40 | 2/40 |
| mix-dense | 12.00 | 6.76 | 11.36 | 1.04× | 0.55× | 26/40 | 2/40 |
| mix-low | 20.11 | 14.06 | 20.35 | 1.00× | 0.62× | 19/40 | 1/40 |
| mix-long | 18.01 | 18.53 | 17.56 | 1.02× | 1.01× | 22/40 | 23/40 |
| mix-many | 20.05 | 14.23 | 19.63 | 1.00× | 0.72× | 22/40 | 2/40 |
| mix-both | 19.94 | 13.60 | 18.35 | 1.08× | 0.71× | 26/40 | 3/40 |
| composite-one | 20.93 | 21.82 | 21.71 | 0.96× | 0.98× | 14/40 | 16/40 |
| composite-sparse | 5.59 | 6.42 | 5.64 | 0.98× | 1.12× | 15/40 | 34/40 |
| composite-wide | 28.84 | 20.56 | 28.58 | 1.01× | 0.70× | 21/40 | 2/40 |
| composite-hot | 7.04 | 8.38 | 6.51 | 1.08× | 1.32× | 30/40 | 38/40 |
| Q6 distinct phrases | 289.16 | 453.34 | 295.06 | 1.00× | 1.57× | 20/40 | 38/40 |
| Q13 phrase ranking | 310.40 | 518.14 | 318.79 | 0.98× | 1.60× | 18/40 | 35/40 |
| report-Q14-100 | 594.42 | 1560.88 | 569.94 | 1.01× | 2.56× | 20/40 | 37/40 |
| report-Q11-100 | 57.85 | 141.26 | 61.28 | 0.97× | 2.37× | 17/40 | 39/40 |
| report-Q9-100 | 335.49 | 559.96 | 257.80 | 1.14× | 2.12× | 29/40 | 39/40 |
| Q37 URL ranking | 32.52 | 63.76 | 30.56 | 1.00× | 2.12× | 20/40 | 36/40 |
| Q38 Title ranking | 15.09 | 38.32 | 14.14 | 1.01× | 2.70× | 23/40 | 40/40 |
| self-many-group | 52.94 | 52.44 | 51.49 | 1.02× | 0.95× | 24/40 | 16/40 |
| exact-URL-8 | 124.43 | 181.01 | 132.42 | 0.94× | 1.41× | 14/40 | 37/40 |
| distinct-hot | 10.09 | 19.80 | 9.79 | 1.02× | 2.04× | 21/40 | 39/40 |
| pairs-runs | 8.50 | 18.31 | 8.77 | 1.03× | 2.33× | 24/40 | 40/40 |
| pairs-taxi | 242.32 | 128.67 | 264.74 | 0.94× | 0.53× | 17/40 | 1/40 |

[counter48-a](counter48-a.csv) · [counter48-b](counter48-b.csv)

