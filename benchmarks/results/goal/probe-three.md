### probe-three versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.41 | 55.43 | 25.79 | 0.99× | 2.25× | 1/7 | 7/7 |
| Q38 Title ranking | 12.34 | 34.35 | 12.16 | 1.03× | 2.80× | 4/7 | 7/7 |
| exact-URL-8 | 141.98 | 149.36 | 126.69 | 1.03× | 1.07× | 4/7 | 5/7 |
| exact-Referer-8 | 130.82 | 148.14 | 128.30 | 1.01× | 1.12× | 4/7 | 5/7 |
| self-spread-group | 15.12 | 20.40 | 15.13 | 1.01× | 1.33× | 4/7 | 6/7 |
| self-hot-group | 13.27 | 21.33 | 13.06 | 1.09× | 1.71× | 6/7 | 7/7 |
| self-dict-group | 4.06 | 6.29 | 4.24 | 0.98× | 1.45× | 3/7 | 6/7 |
| self-many-group | 45.70 | 43.34 | 44.49 | 1.00× | 0.92× | 4/7 | 2/7 |
| self-many-exact | 30.68 | 35.62 | 34.28 | 0.94× | 1.04× | 2/7 | 4/7 |
| many-dense-SNAPPY-group | 74.33 | 49.04 | 78.72 | 1.01× | 0.71× | 4/7 | 1/7 |
| many-sparse-SNAPPY-group | 23.85 | 19.73 | 20.28 | 0.98× | 0.81× | 3/7 | 2/7 |
| composite-wide | 29.77 | 20.79 | 33.98 | 0.93× | 0.61× | 2/7 | 0/7 |
| composite-one | 19.59 | 17.37 | 20.33 | 0.98× | 0.87× | 1/7 | 0/7 |
| composite-hot | 5.75 | 7.15 | 5.57 | 1.03× | 1.24× | 5/7 | 7/7 |
| report-Q15-8 | 54.90 | 58.44 | 57.04 | 0.96× | 1.02× | 1/7 | 5/7 |
| report-Q14-8 | 54.60 | 76.65 | 56.75 | 0.94× | 1.41× | 2/7 | 7/7 |
| phrases8 | 31.38 | 38.17 | 33.50 | 0.94× | 1.10× | 0/7 | 6/7 |
| top8 | 34.52 | 41.17 | 35.76 | 0.95× | 1.11× | 2/7 | 7/7 |
| report-Q15-100 | 443.88 | 617.11 | 431.10 | 1.04× | 1.41× | 5/7 | 6/7 |
| report-Q14-100 | 464.25 | 804.21 | 537.61 | 0.97× | 1.57× | 2/7 | 6/7 |
| Q13 phrase ranking | 360.79 | 499.62 | 296.39 | 1.29× | 1.65× | 5/7 | 7/7 |
| Q6 distinct phrases | 268.16 | 435.85 | 283.66 | 0.86× | 1.50× | 3/7 | 6/7 |

[front46](front46.csv)

