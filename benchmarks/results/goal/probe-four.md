### probe-four versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.41 | 55.43 | 26.18 | 0.98× | 2.21× | 2/7 | 7/7 |
| Q38 Title ranking | 12.34 | 34.35 | 12.38 | 1.00× | 2.78× | 2/7 | 7/7 |
| exact-URL-8 | 141.98 | 149.36 | 133.57 | 1.06× | 1.06× | 4/7 | 5/7 |
| exact-Referer-8 | 130.82 | 148.14 | 128.48 | 1.01× | 1.12× | 4/7 | 5/7 |
| self-spread-group | 15.12 | 20.40 | 14.29 | 1.01× | 1.28× | 4/7 | 7/7 |
| self-hot-group | 13.27 | 21.33 | 13.54 | 1.02× | 1.61× | 4/7 | 7/7 |
| self-dict-group | 4.06 | 6.29 | 4.17 | 0.92× | 1.48× | 2/7 | 7/7 |
| self-many-group | 45.70 | 43.34 | 46.60 | 1.11× | 0.96× | 4/7 | 3/7 |
| self-many-exact | 30.68 | 35.62 | 35.56 | 0.97× | 0.99× | 2/7 | 3/7 |
| many-dense-SNAPPY-group | 74.33 | 49.04 | 84.06 | 0.92× | 0.60× | 2/7 | 1/7 |
| many-sparse-SNAPPY-group | 23.85 | 19.73 | 20.20 | 0.97× | 0.81× | 3/7 | 2/7 |
| composite-wide | 29.77 | 20.79 | 32.63 | 0.93× | 0.59× | 2/7 | 0/7 |
| composite-one | 19.59 | 17.37 | 19.80 | 0.99× | 0.87× | 2/7 | 0/7 |
| composite-hot | 5.75 | 7.15 | 5.62 | 1.01× | 1.18× | 4/7 | 7/7 |
| report-Q15-8 | 54.90 | 58.44 | 54.76 | 1.00× | 1.05× | 3/7 | 5/7 |
| report-Q14-8 | 54.60 | 76.65 | 53.51 | 1.04× | 1.48× | 4/7 | 7/7 |
| phrases8 | 31.38 | 38.17 | 32.91 | 0.91× | 1.16× | 3/7 | 5/7 |
| top8 | 34.52 | 41.17 | 34.45 | 0.99× | 1.16× | 3/7 | 7/7 |
| report-Q15-100 | 443.88 | 617.11 | 456.07 | 0.98× | 1.38× | 3/7 | 7/7 |
| report-Q14-100 | 464.25 | 804.21 | 433.27 | 1.07× | 1.81× | 5/7 | 7/7 |
| Q13 phrase ranking | 360.79 | 499.62 | 284.73 | 1.30× | 1.51× | 5/7 | 7/7 |
| Q6 distinct phrases | 268.16 | 435.85 | 251.03 | 1.11× | 1.61× | 4/7 | 7/7 |

[front46](front46.csv)

