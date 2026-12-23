### counter-two versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 434.97 | 665.27 | 434.75 | 0.99× | 1.49× | 8/20 | 18/20 |
| report-Q15-8 | 50.67 | 64.62 | 51.72 | 0.98× | 1.24× | 8/20 | 19/20 |
| mix-high | 18.78 | 14.06 | 20.62 | 0.90× | 0.68× | 6/20 | 1/20 |
| mix-dense | 12.00 | 7.46 | 12.64 | 1.02× | 0.54× | 10/20 | 2/20 |
| mix-low | 17.55 | 12.43 | 17.80 | 1.01× | 0.66× | 11/20 | 0/20 |
| mix-long | 18.09 | 17.88 | 17.54 | 1.03× | 0.98× | 11/20 | 9/20 |
| mix-many | 18.65 | 13.68 | 19.09 | 0.99× | 0.71× | 9/20 | 2/20 |
| mix-both | 18.86 | 12.91 | 17.61 | 1.04× | 0.69× | 13/20 | 1/20 |
| composite-one | 21.98 | 23.90 | 22.81 | 0.98× | 0.99× | 9/20 | 9/20 |
| composite-sparse | 5.62 | 6.29 | 5.64 | 0.98× | 1.10× | 9/20 | 17/20 |
| composite-wide | 27.73 | 19.88 | 28.10 | 0.99× | 0.71× | 9/20 | 0/20 |
| composite-hot | 7.05 | 8.63 | 6.58 | 1.07× | 1.32× | 15/20 | 19/20 |
| Q6 distinct phrases | 269.93 | 433.40 | 265.11 | 1.02× | 1.57× | 11/20 | 20/20 |
| Q13 phrase ranking | 304.15 | 488.02 | 332.72 | 0.97× | 1.60× | 9/20 | 19/20 |
| report-Q14-100 | 598.59 | 1586.97 | 627.66 | 0.96× | 2.76× | 9/20 | 19/20 |
| report-Q11-100 | 63.45 | 161.32 | 63.08 | 0.96× | 2.37× | 8/20 | 19/20 |
| report-Q9-100 | 363.85 | 721.00 | 276.94 | 1.11× | 2.49× | 14/20 | 20/20 |
| Q37 URL ranking | 32.52 | 66.04 | 31.49 | 1.02× | 2.13× | 11/20 | 19/20 |
| Q38 Title ranking | 13.98 | 37.24 | 14.02 | 1.02× | 2.70× | 12/20 | 20/20 |
| self-many-group | 53.01 | 49.45 | 52.19 | 1.00× | 0.94× | 9/20 | 6/20 |
| exact-URL-8 | 144.91 | 241.29 | 164.83 | 0.96× | 1.41× | 8/20 | 17/20 |
| distinct-hot | 10.09 | 20.74 | 10.08 | 0.99× | 2.09× | 9/20 | 20/20 |
| pairs-runs | 8.43 | 19.76 | 9.16 | 0.96× | 2.31× | 9/20 | 20/20 |
| pairs-taxi | 232.65 | 133.14 | 288.48 | 0.93× | 0.50× | 8/20 | 0/20 |

[counter48-a](counter48-a.csv)

