### probe-two versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.41 | 55.43 | 26.46 | 0.96× | 2.07× | 0/7 | 7/7 |
| Q38 Title ranking | 12.34 | 34.35 | 12.29 | 1.00× | 2.71× | 4/7 | 7/7 |
| exact-URL-8 | 141.98 | 149.36 | 138.79 | 1.03× | 1.16× | 5/7 | 5/7 |
| exact-Referer-8 | 130.82 | 148.14 | 131.73 | 0.98× | 1.13× | 2/7 | 6/7 |
| self-spread-group | 15.12 | 20.40 | 15.37 | 0.99× | 1.33× | 3/7 | 7/7 |
| self-hot-group | 13.27 | 21.33 | 13.04 | 1.00× | 1.62× | 3/7 | 7/7 |
| self-dict-group | 4.06 | 6.29 | 4.06 | 0.94× | 1.53× | 2/7 | 7/7 |
| self-many-group | 45.70 | 43.34 | 47.37 | 1.02× | 0.96× | 4/7 | 1/7 |
| self-many-exact | 30.68 | 35.62 | 30.88 | 1.01× | 1.12× | 5/7 | 7/7 |
| many-dense-SNAPPY-group | 74.33 | 49.04 | 71.21 | 1.04× | 0.78× | 5/7 | 1/7 |
| many-sparse-SNAPPY-group | 23.85 | 19.73 | 19.55 | 1.00× | 0.88× | 4/7 | 1/7 |
| composite-wide | 29.77 | 20.79 | 32.06 | 1.05× | 0.59× | 4/7 | 0/7 |
| composite-one | 19.59 | 17.37 | 19.88 | 0.98× | 0.89× | 2/7 | 0/7 |
| composite-hot | 5.75 | 7.15 | 5.88 | 0.95× | 1.13× | 2/7 | 7/7 |
| report-Q15-8 | 54.90 | 58.44 | 62.74 | 0.88× | 0.92× | 1/7 | 1/7 |
| report-Q14-8 | 54.60 | 76.65 | 60.38 | 0.89× | 1.32× | 1/7 | 7/7 |
| phrases8 | 31.38 | 38.17 | 35.95 | 0.87× | 1.05× | 0/7 | 6/7 |
| top8 | 34.52 | 41.17 | 41.55 | 0.83× | 0.96× | 0/7 | 2/7 |
| report-Q15-100 | 443.88 | 617.11 | 465.34 | 0.94× | 1.34× | 3/7 | 6/7 |
| report-Q14-100 | 464.25 | 804.21 | 468.77 | 0.91× | 1.78× | 3/7 | 7/7 |
| Q13 phrase ranking | 360.79 | 499.62 | 361.96 | 1.28× | 1.35× | 4/7 | 6/7 |
| Q6 distinct phrases | 268.16 | 435.85 | 248.86 | 1.07× | 1.71× | 4/7 | 6/7 |

[front46](front46.csv)

