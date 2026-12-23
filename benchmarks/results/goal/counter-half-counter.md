### counter-half versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 445.25 | 688.11 | 460.71 | 1.01× | 1.63× | 21/40 | 35/40 |
| report-Q15-8 | 50.14 | 63.88 | 51.99 | 0.98× | 1.23× | 15/40 | 36/40 |
| mix-high | 17.75 | 13.84 | 18.43 | 0.96× | 0.71× | 14/40 | 0/40 |
| mix-dense | 12.00 | 6.76 | 12.08 | 0.97× | 0.53× | 17/40 | 2/40 |
| mix-low | 20.11 | 14.06 | 19.43 | 1.08× | 0.67× | 28/40 | 5/40 |
| mix-long | 18.01 | 18.53 | 18.06 | 1.00× | 1.02× | 21/40 | 22/40 |
| mix-many | 20.05 | 14.23 | 20.02 | 0.97× | 0.69× | 17/40 | 2/40 |
| mix-both | 19.94 | 13.60 | 19.47 | 0.98× | 0.63× | 19/40 | 4/40 |
| composite-one | 20.93 | 21.82 | 21.98 | 0.97× | 0.99× | 14/40 | 19/40 |
| composite-sparse | 5.59 | 6.42 | 5.68 | 0.99× | 1.12× | 19/40 | 33/40 |
| composite-wide | 28.84 | 20.56 | 29.49 | 1.02× | 0.70× | 21/40 | 0/40 |
| composite-hot | 7.04 | 8.38 | 6.58 | 1.05× | 1.28× | 28/40 | 37/40 |
| Q6 distinct phrases | 289.16 | 453.34 | 282.88 | 1.00× | 1.57× | 22/40 | 35/40 |
| Q13 phrase ranking | 310.40 | 518.14 | 297.10 | 0.99× | 1.54× | 20/40 | 35/40 |
| report-Q14-100 | 594.42 | 1560.88 | 645.43 | 0.92× | 2.39× | 16/40 | 38/40 |
| report-Q11-100 | 57.85 | 141.26 | 63.03 | 0.99× | 2.43× | 19/40 | 38/40 |
| report-Q9-100 | 335.49 | 559.96 | 268.96 | 1.16× | 1.99× | 26/40 | 37/40 |
| Q37 URL ranking | 32.52 | 63.76 | 30.76 | 1.00× | 2.14× | 21/40 | 39/40 |
| Q38 Title ranking | 15.09 | 38.32 | 14.09 | 0.99× | 2.65× | 18/40 | 39/40 |
| self-many-group | 52.94 | 52.44 | 52.56 | 1.02× | 0.94× | 24/40 | 17/40 |
| exact-URL-8 | 124.43 | 181.01 | 137.72 | 0.92× | 1.36× | 14/40 | 34/40 |
| distinct-hot | 10.09 | 19.80 | 9.97 | 0.99× | 1.98× | 16/40 | 39/40 |
| pairs-runs | 8.50 | 18.31 | 8.43 | 1.00× | 2.21× | 20/40 | 40/40 |
| pairs-taxi | 242.32 | 128.67 | 225.65 | 0.95× | 0.57× | 16/40 | 2/40 |

[counter48-a](counter48-a.csv) · [counter48-b](counter48-b.csv)

