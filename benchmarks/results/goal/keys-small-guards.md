### keys-small versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 14.21 | 22.16 | 14.00 | 1.00× | 1.61× | 6/12 | 12/12 |
| self-hot-group | 14.42 | 20.70 | 14.44 | 1.00× | 1.48× | 7/12 | 12/12 |
| self-dict-group | 3.76 | 6.11 | 3.63 | 1.02× | 1.63× | 9/12 | 12/12 |
| self-many-exact | 29.53 | 36.31 | 31.05 | 1.01× | 1.21× | 7/12 | 12/12 |
| self-many-group | 44.63 | 41.65 | 44.45 | 1.00× | 0.89× | 7/12 | 2/12 |
| spread-dense-NONE-group | 17.82 | 23.23 | 17.65 | 1.00× | 1.28× | 6/12 | 11/12 |
| spread-sparse-SNAPPY-group | 9.46 | 15.81 | 9.08 | 1.02× | 1.59× | 9/12 | 12/12 |
| many-dense-NONE-group | 72.80 | 46.47 | 73.16 | 1.01× | 0.62× | 7/12 | 0/12 |
| many-sparse-SNAPPY-group | 20.49 | 18.18 | 19.49 | 1.03× | 0.92× | 9/12 | 3/12 |
| composite-hot | 6.23 | 7.58 | 6.07 | 1.05× | 1.29× | 7/12 | 11/12 |
| composite-wide | 29.01 | 17.55 | 30.74 | 0.94× | 0.58× | 2/12 | 0/12 |
| composite-one | 20.04 | 17.73 | 20.03 | 1.00× | 0.87× | 6/12 | 0/12 |
| composite-sparse | 5.83 | 5.87 | 5.81 | 0.99× | 1.01× | 5/12 | 7/12 |
| distinct-hot | 9.56 | 18.12 | 9.36 | 1.04× | 1.96× | 7/12 | 12/12 |
| distinct-wide | 14.07 | 18.58 | 13.47 | 1.02× | 1.34× | 7/12 | 10/12 |
| Q37 URL ranking | 26.12 | 55.50 | 26.17 | 0.97× | 2.15× | 5/12 | 12/12 |
| Q38 Title ranking | 12.84 | 34.33 | 13.63 | 1.00× | 2.60× | 5/12 | 12/12 |
| top8 | 35.78 | 42.73 | 34.91 | 1.03× | 1.18× | 7/12 | 12/12 |
| phrases8 | 31.43 | 38.32 | 30.81 | 1.01× | 1.19× | 9/12 | 11/12 |
| exact-URL-8 | 136.99 | 155.58 | 126.07 | 1.04× | 1.19× | 9/12 | 9/12 |
| exact-Title-8 | 146.98 | 197.19 | 148.38 | 1.04× | 1.19× | 7/12 | 7/12 |
| report-Q15-100 | 493.18 | 676.69 | 470.74 | 1.02× | 1.33× | 7/12 | 12/12 |
| report-Q14-100 | 517.49 | 1034.73 | 567.36 | 0.94× | 1.75× | 5/12 | 11/12 |
| Q13 phrase ranking | 335.24 | 412.13 | 309.92 | 1.00× | 1.34× | 6/12 | 11/12 |
| Q6 distinct phrases | 296.40 | 492.95 | 294.92 | 0.99× | 1.62× | 6/12 | 10/12 |

[cache46](cache46.csv)

