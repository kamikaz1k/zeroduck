### keys-32 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 14.21 | 22.16 | 33.18 | 0.41× | 0.67× | 0/12 | 1/12 |
| self-hot-group | 14.42 | 20.70 | 15.10 | 0.93× | 1.37× | 2/12 | 12/12 |
| self-dict-group | 3.76 | 6.11 | 4.11 | 0.98× | 1.45× | 5/12 | 12/12 |
| self-many-exact | 29.53 | 36.31 | 25.91 | 1.14× | 1.36× | 11/12 | 12/12 |
| self-many-group | 44.63 | 41.65 | 43.70 | 0.96× | 0.92× | 5/12 | 3/12 |
| spread-dense-NONE-group | 17.82 | 23.23 | 39.07 | 0.47× | 0.62× | 0/12 | 0/12 |
| spread-sparse-SNAPPY-group | 9.46 | 15.81 | 11.62 | 0.86× | 1.41× | 2/12 | 11/12 |
| many-dense-NONE-group | 72.80 | 46.47 | 72.29 | 1.10× | 0.66× | 7/12 | 0/12 |
| many-sparse-SNAPPY-group | 20.49 | 18.18 | 20.08 | 1.11× | 0.93× | 8/12 | 4/12 |
| composite-hot | 6.23 | 7.58 | 6.02 | 0.95× | 1.27× | 4/12 | 11/12 |
| composite-wide | 29.01 | 17.55 | 35.66 | 0.81× | 0.49× | 0/12 | 0/12 |
| composite-one | 20.04 | 17.73 | 19.43 | 1.02× | 0.91× | 8/12 | 0/12 |
| composite-sparse | 5.83 | 5.87 | 5.77 | 1.02× | 1.04× | 7/12 | 8/12 |
| distinct-hot | 9.56 | 18.12 | 9.71 | 0.98× | 1.87× | 4/12 | 12/12 |
| distinct-wide | 14.07 | 18.58 | 15.03 | 0.95× | 1.28× | 5/12 | 11/12 |
| Q37 URL ranking | 26.12 | 55.50 | 26.07 | 1.00× | 2.15× | 6/12 | 12/12 |
| Q38 Title ranking | 12.84 | 34.33 | 12.78 | 1.00× | 2.67× | 6/12 | 12/12 |
| top8 | 35.78 | 42.73 | 34.96 | 1.01× | 1.19× | 7/12 | 11/12 |
| phrases8 | 31.43 | 38.32 | 31.66 | 1.00× | 1.20× | 5/12 | 12/12 |
| exact-URL-8 | 136.99 | 155.58 | 129.53 | 1.04× | 1.16× | 8/12 | 9/12 |
| exact-Title-8 | 146.98 | 197.19 | 161.09 | 0.96× | 1.28× | 5/12 | 9/12 |
| report-Q15-100 | 493.18 | 676.69 | 485.49 | 1.13× | 1.42× | 8/12 | 11/12 |
| report-Q14-100 | 517.49 | 1034.73 | 481.29 | 1.03× | 2.03× | 7/12 | 12/12 |
| Q13 phrase ranking | 335.24 | 412.13 | 322.54 | 1.02× | 1.38× | 7/12 | 11/12 |
| Q6 distinct phrases | 296.40 | 492.95 | 300.85 | 1.01× | 1.58× | 6/12 | 12/12 |

[cache46](cache46.csv)

