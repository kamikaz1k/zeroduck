### counter-half versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-100 | 434.97 | 665.27 | 427.48 | 1.01× | 1.63× | 11/20 | 19/20 |
| report-Q15-8 | 50.67 | 64.62 | 54.09 | 1.00× | 1.22× | 7/20 | 18/20 |
| mix-high | 18.78 | 14.06 | 18.26 | 0.98× | 0.71× | 7/20 | 0/20 |
| mix-dense | 12.00 | 7.46 | 12.65 | 0.96× | 0.52× | 9/20 | 2/20 |
| mix-low | 17.55 | 12.43 | 17.33 | 1.04× | 0.69× | 12/20 | 1/20 |
| mix-long | 18.09 | 17.88 | 17.94 | 1.00× | 1.03× | 11/20 | 12/20 |
| mix-many | 18.65 | 13.68 | 19.04 | 0.99× | 0.69× | 9/20 | 1/20 |
| mix-both | 18.86 | 12.91 | 18.08 | 0.97× | 0.62× | 9/20 | 0/20 |
| composite-one | 21.98 | 23.90 | 22.84 | 0.96× | 1.01× | 6/20 | 10/20 |
| composite-sparse | 5.62 | 6.29 | 5.63 | 1.01× | 1.12× | 10/20 | 16/20 |
| composite-wide | 27.73 | 19.88 | 28.46 | 1.00× | 0.73× | 10/20 | 0/20 |
| composite-hot | 7.05 | 8.63 | 6.58 | 1.05× | 1.31× | 15/20 | 20/20 |
| Q6 distinct phrases | 269.93 | 433.40 | 272.09 | 1.00× | 1.57× | 13/20 | 18/20 |
| Q13 phrase ranking | 304.15 | 488.02 | 287.71 | 1.02× | 1.53× | 12/20 | 18/20 |
| report-Q14-100 | 598.59 | 1586.97 | 687.39 | 0.83× | 2.36× | 8/20 | 19/20 |
| report-Q11-100 | 63.45 | 161.32 | 63.50 | 0.99× | 2.45× | 10/20 | 19/20 |
| report-Q9-100 | 363.85 | 721.00 | 307.77 | 1.13× | 2.46× | 12/20 | 19/20 |
| Q37 URL ranking | 32.52 | 66.04 | 31.11 | 0.97× | 2.04× | 8/20 | 19/20 |
| Q38 Title ranking | 13.98 | 37.24 | 13.80 | 1.02× | 2.69× | 11/20 | 20/20 |
| self-many-group | 53.01 | 49.45 | 52.56 | 1.02× | 0.93× | 11/20 | 7/20 |
| exact-URL-8 | 144.91 | 241.29 | 150.63 | 0.95× | 1.40× | 10/20 | 16/20 |
| distinct-hot | 10.09 | 20.74 | 10.74 | 0.96× | 1.93× | 5/20 | 19/20 |
| pairs-runs | 8.43 | 19.76 | 8.76 | 0.99× | 2.29× | 10/20 | 20/20 |
| pairs-taxi | 232.65 | 133.14 | 225.57 | 1.03× | 0.58× | 10/20 | 0/20 |

[counter48-a](counter48-a.csv)

