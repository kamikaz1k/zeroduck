### counter-wide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 445.25 | 688.11 | 513.03 | 0.94× | 1.37× | 14/40 | 34/40 |
| report-Q15-8 | 50.14 | 63.88 | 50.75 | 0.98× | 1.22× | 16/40 | 36/40 |
| mix-high | 17.75 | 13.84 | 18.82 | 0.93× | 0.66× | 15/40 | 2/40 |
| mix-dense | 12.00 | 6.76 | 11.27 | 1.04× | 0.58× | 27/40 | 2/40 |
| mix-low | 20.11 | 14.06 | 21.84 | 1.00× | 0.65× | 19/40 | 1/40 |
| mix-long | 18.01 | 18.53 | 18.06 | 0.97× | 0.99× | 16/40 | 19/40 |
| mix-many | 20.05 | 14.23 | 20.07 | 1.00× | 0.67× | 20/40 | 1/40 |
| mix-both | 19.94 | 13.60 | 19.57 | 1.02× | 0.66× | 21/40 | 6/40 |
| composite-one | 20.93 | 21.82 | 22.01 | 0.94× | 0.99× | 13/40 | 17/40 |
| composite-sparse | 5.59 | 6.42 | 5.75 | 0.96× | 1.11× | 14/40 | 29/40 |
| composite-wide | 28.84 | 20.56 | 31.58 | 0.96× | 0.65× | 15/40 | 1/40 |
| composite-hot | 7.04 | 8.38 | 6.66 | 1.08× | 1.27× | 26/40 | 39/40 |
| Q6 distinct phrases | 289.16 | 453.34 | 282.12 | 1.00× | 1.56× | 20/40 | 39/40 |
| Q13 phrase ranking | 310.40 | 518.14 | 311.15 | 1.00× | 1.56× | 20/40 | 38/40 |
| report-Q14-100 | 594.42 | 1560.88 | 576.45 | 0.98× | 2.47× | 19/40 | 39/40 |
| report-Q11-100 | 57.85 | 141.26 | 60.16 | 1.00× | 2.40× | 20/40 | 39/40 |
| report-Q9-100 | 335.49 | 559.96 | 299.53 | 1.11× | 2.03× | 23/40 | 39/40 |
| Q37 URL ranking | 32.52 | 63.76 | 30.58 | 1.02× | 2.11× | 24/40 | 39/40 |
| Q38 Title ranking | 15.09 | 38.32 | 15.13 | 1.01× | 2.62× | 23/40 | 39/40 |
| self-many-group | 52.94 | 52.44 | 54.49 | 0.98× | 0.91× | 15/40 | 13/40 |
| exact-URL-8 | 124.43 | 181.01 | 142.70 | 0.87× | 1.27× | 13/40 | 32/40 |
| distinct-hot | 10.09 | 19.80 | 9.95 | 1.01× | 2.00× | 21/40 | 40/40 |
| pairs-runs | 8.50 | 18.31 | 8.67 | 0.98× | 2.23× | 18/40 | 40/40 |
| pairs-taxi | 242.32 | 128.67 | 227.70 | 1.00× | 0.57× | 19/40 | 4/40 |

[counter48-a](counter48-a.csv) · [counter48-b](counter48-b.csv)

