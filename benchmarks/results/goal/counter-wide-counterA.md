### counter-wide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 434.97 | 665.27 | 479.45 | 0.91× | 1.39× | 5/20 | 17/20 |
| report-Q15-8 | 50.67 | 64.62 | 51.55 | 0.98× | 1.20× | 9/20 | 18/20 |
| mix-high | 18.78 | 14.06 | 21.97 | 0.88× | 0.67× | 7/20 | 0/20 |
| mix-dense | 12.00 | 7.46 | 12.08 | 1.07× | 0.58× | 14/20 | 2/20 |
| mix-low | 17.55 | 12.43 | 18.45 | 0.96× | 0.65× | 8/20 | 0/20 |
| mix-long | 18.09 | 17.88 | 17.98 | 0.97× | 0.97× | 8/20 | 9/20 |
| mix-many | 18.65 | 13.68 | 18.81 | 1.00× | 0.71× | 10/20 | 1/20 |
| mix-both | 18.86 | 12.91 | 18.71 | 1.02× | 0.64× | 11/20 | 1/20 |
| composite-one | 21.98 | 23.90 | 23.66 | 0.95× | 0.99× | 7/20 | 7/20 |
| composite-sparse | 5.62 | 6.29 | 5.77 | 0.96× | 1.10× | 7/20 | 14/20 |
| composite-wide | 27.73 | 19.88 | 30.69 | 0.93× | 0.65× | 6/20 | 0/20 |
| composite-hot | 7.05 | 8.63 | 6.85 | 1.05× | 1.27× | 12/20 | 20/20 |
| Q6 distinct phrases | 269.93 | 433.40 | 260.70 | 1.02× | 1.61× | 11/20 | 19/20 |
| Q13 phrase ranking | 304.15 | 488.02 | 308.48 | 1.03× | 1.55× | 11/20 | 19/20 |
| report-Q14-100 | 598.59 | 1586.97 | 621.78 | 0.92× | 2.45× | 8/20 | 20/20 |
| report-Q11-100 | 63.45 | 161.32 | 61.84 | 1.00× | 2.47× | 10/20 | 19/20 |
| report-Q9-100 | 363.85 | 721.00 | 372.18 | 0.98× | 2.18× | 10/20 | 19/20 |
| Q37 URL ranking | 32.52 | 66.04 | 30.49 | 1.01× | 2.20× | 12/20 | 20/20 |
| Q38 Title ranking | 13.98 | 37.24 | 14.77 | 1.01× | 2.63× | 13/20 | 19/20 |
| self-many-group | 53.01 | 49.45 | 53.43 | 0.99× | 0.92× | 9/20 | 6/20 |
| exact-URL-8 | 144.91 | 241.29 | 176.70 | 0.87× | 1.25× | 8/20 | 16/20 |
| distinct-hot | 10.09 | 20.74 | 10.33 | 0.98× | 2.01× | 9/20 | 20/20 |
| pairs-runs | 8.43 | 19.76 | 8.95 | 0.96× | 2.24× | 8/20 | 20/20 |
| pairs-taxi | 232.65 | 133.14 | 227.95 | 0.97× | 0.62× | 8/20 | 1/20 |

[counter48-a](counter48-a.csv)

