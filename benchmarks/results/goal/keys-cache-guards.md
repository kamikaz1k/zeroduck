### keys-cache versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 14.21 | 22.16 | 13.66 | 1.02× | 1.54× | 7/12 | 12/12 |
| self-hot-group | 14.42 | 20.70 | 13.98 | 1.02× | 1.45× | 7/12 | 12/12 |
| self-dict-group | 3.76 | 6.11 | 4.10 | 0.94× | 1.53× | 3/12 | 12/12 |
| self-many-exact | 29.53 | 36.31 | 25.85 | 1.15× | 1.39× | 10/12 | 12/12 |
| self-many-group | 44.63 | 41.65 | 43.67 | 1.00× | 0.96× | 6/12 | 2/12 |
| spread-dense-NONE-group | 17.82 | 23.23 | 16.84 | 1.07× | 1.46× | 9/12 | 11/12 |
| spread-sparse-SNAPPY-group | 9.46 | 15.81 | 10.22 | 1.02× | 1.59× | 7/12 | 12/12 |
| many-dense-NONE-group | 72.80 | 46.47 | 72.36 | 1.03× | 0.67× | 8/12 | 0/12 |
| many-sparse-SNAPPY-group | 20.49 | 18.18 | 18.54 | 1.11× | 0.98× | 10/12 | 5/12 |
| composite-hot | 6.23 | 7.58 | 5.73 | 0.99× | 1.24× | 5/12 | 12/12 |
| composite-wide | 29.01 | 17.55 | 35.95 | 0.82× | 0.48× | 0/12 | 0/12 |
| composite-one | 20.04 | 17.73 | 19.27 | 1.02× | 0.89× | 8/12 | 0/12 |
| composite-sparse | 5.83 | 5.87 | 5.73 | 1.00× | 1.03× | 6/12 | 7/12 |
| distinct-hot | 9.56 | 18.12 | 9.53 | 0.98× | 1.86× | 5/12 | 12/12 |
| distinct-wide | 14.07 | 18.58 | 14.96 | 0.99× | 1.32× | 6/12 | 11/12 |
| Q37 URL ranking | 26.12 | 55.50 | 25.88 | 0.99× | 2.14× | 6/12 | 12/12 |
| Q38 Title ranking | 12.84 | 34.33 | 12.61 | 1.01× | 2.72× | 6/12 | 12/12 |
| top8 | 35.78 | 42.73 | 35.71 | 1.01× | 1.18× | 6/12 | 11/12 |
| phrases8 | 31.43 | 38.32 | 31.00 | 1.01× | 1.24× | 9/12 | 11/12 |
| exact-URL-8 | 136.99 | 155.58 | 127.91 | 1.03× | 1.12× | 7/12 | 10/12 |
| exact-Title-8 | 146.98 | 197.19 | 142.37 | 1.03× | 1.31× | 8/12 | 10/12 |
| report-Q15-100 | 493.18 | 676.69 | 440.92 | 1.12× | 1.53× | 9/12 | 11/12 |
| report-Q14-100 | 517.49 | 1034.73 | 456.15 | 0.99× | 1.97× | 5/12 | 12/12 |
| Q13 phrase ranking | 335.24 | 412.13 | 296.74 | 1.11× | 1.40× | 8/12 | 12/12 |
| Q6 distinct phrases | 296.40 | 492.95 | 311.82 | 0.96× | 1.57× | 4/12 | 10/12 |

[cache46](cache46.csv)

