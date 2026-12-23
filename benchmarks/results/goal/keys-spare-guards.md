### keys-spare versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 14.21 | 22.16 | 14.41 | 0.95× | 1.55× | 5/12 | 12/12 |
| self-hot-group | 14.42 | 20.70 | 14.38 | 0.99× | 1.57× | 5/12 | 12/12 |
| self-dict-group | 3.76 | 6.11 | 3.87 | 0.97× | 1.57× | 5/12 | 12/12 |
| self-many-exact | 29.53 | 36.31 | 26.87 | 1.11× | 1.31× | 10/12 | 12/12 |
| self-many-group | 44.63 | 41.65 | 44.41 | 0.98× | 0.94× | 5/12 | 2/12 |
| spread-dense-NONE-group | 17.82 | 23.23 | 17.21 | 1.06× | 1.36× | 9/12 | 10/12 |
| spread-sparse-SNAPPY-group | 9.46 | 15.81 | 9.58 | 1.05× | 1.60× | 9/12 | 12/12 |
| many-dense-NONE-group | 72.80 | 46.47 | 73.49 | 1.01× | 0.66× | 7/12 | 0/12 |
| many-sparse-SNAPPY-group | 20.49 | 18.18 | 19.58 | 1.07× | 0.91× | 9/12 | 2/12 |
| composite-hot | 6.23 | 7.58 | 6.02 | 0.98× | 1.22× | 5/12 | 11/12 |
| composite-wide | 29.01 | 17.55 | 36.44 | 0.82× | 0.50× | 0/12 | 0/12 |
| composite-one | 20.04 | 17.73 | 19.66 | 1.03× | 0.90× | 9/12 | 0/12 |
| composite-sparse | 5.83 | 5.87 | 5.79 | 1.01× | 1.02× | 7/12 | 8/12 |
| distinct-hot | 9.56 | 18.12 | 9.64 | 0.96× | 1.83× | 5/12 | 12/12 |
| distinct-wide | 14.07 | 18.58 | 14.81 | 1.01× | 1.28× | 7/12 | 10/12 |
| Q37 URL ranking | 26.12 | 55.50 | 25.38 | 1.01× | 2.19× | 8/12 | 12/12 |
| Q38 Title ranking | 12.84 | 34.33 | 13.07 | 0.99× | 2.66× | 6/12 | 12/12 |
| top8 | 35.78 | 42.73 | 34.97 | 1.01× | 1.17× | 7/12 | 9/12 |
| phrases8 | 31.43 | 38.32 | 30.80 | 1.00× | 1.23× | 8/12 | 12/12 |
| exact-URL-8 | 136.99 | 155.58 | 137.78 | 0.95× | 1.06× | 5/12 | 9/12 |
| exact-Title-8 | 146.98 | 197.19 | 134.22 | 1.09× | 1.46× | 9/12 | 12/12 |
| report-Q15-100 | 493.18 | 676.69 | 483.22 | 1.09× | 1.37× | 8/12 | 11/12 |
| report-Q14-100 | 517.49 | 1034.73 | 562.66 | 0.94× | 1.93× | 5/12 | 12/12 |
| Q13 phrase ranking | 335.24 | 412.13 | 346.80 | 0.92× | 1.26× | 4/12 | 10/12 |
| Q6 distinct phrases | 296.40 | 492.95 | 287.06 | 0.96× | 1.51× | 3/12 | 12/12 |

[cache46](cache46.csv)

