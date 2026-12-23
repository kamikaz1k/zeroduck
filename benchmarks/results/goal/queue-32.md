### queue-32 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.41 | 55.43 | 25.16 | 0.99× | 2.22× | 3/7 | 7/7 |
| Q38 Title ranking | 12.34 | 34.35 | 12.39 | 1.00× | 2.74× | 3/7 | 7/7 |
| exact-URL-8 | 141.98 | 149.36 | 130.79 | 0.99× | 1.11× | 3/7 | 5/7 |
| exact-Referer-8 | 130.82 | 148.14 | 127.82 | 1.03× | 1.16× | 5/7 | 7/7 |
| self-spread-group | 15.12 | 20.40 | 14.36 | 1.01× | 1.43× | 5/7 | 7/7 |
| self-hot-group | 13.27 | 21.33 | 13.90 | 1.04× | 1.50× | 4/7 | 7/7 |
| self-dict-group | 4.06 | 6.29 | 4.06 | 0.99× | 1.50× | 3/7 | 7/7 |
| self-many-group | 45.70 | 43.34 | 42.11 | 1.03× | 0.97× | 5/7 | 2/7 |
| self-many-exact | 30.68 | 35.62 | 33.80 | 1.00× | 1.07× | 3/7 | 5/7 |
| many-dense-SNAPPY-group | 74.33 | 49.04 | 79.72 | 0.99× | 0.70× | 3/7 | 1/7 |
| many-sparse-SNAPPY-group | 23.85 | 19.73 | 20.87 | 1.07× | 0.86× | 4/7 | 1/7 |
| composite-wide | 29.77 | 20.79 | 29.30 | 0.96× | 0.62× | 2/7 | 0/7 |
| composite-one | 19.59 | 17.37 | 19.37 | 1.00× | 0.90× | 3/7 | 1/7 |
| composite-hot | 5.75 | 7.15 | 5.83 | 0.96× | 1.25× | 2/7 | 7/7 |
| report-Q15-8 | 54.90 | 58.44 | 55.12 | 0.99× | 1.06× | 2/7 | 7/7 |
| report-Q14-8 | 54.60 | 76.65 | 53.28 | 1.03× | 1.45× | 5/7 | 7/7 |
| phrases8 | 31.38 | 38.17 | 31.21 | 0.99× | 1.20× | 3/7 | 7/7 |
| top8 | 34.52 | 41.17 | 36.09 | 0.97× | 1.13× | 2/7 | 5/7 |
| report-Q15-100 | 443.88 | 617.11 | 446.21 | 0.98× | 1.38× | 2/7 | 7/7 |
| report-Q14-100 | 464.25 | 804.21 | 470.55 | 0.96× | 1.59× | 3/7 | 7/7 |
| Q13 phrase ranking | 360.79 | 499.62 | 369.71 | 1.11× | 1.48× | 4/7 | 6/7 |
| Q6 distinct phrases | 268.16 | 435.85 | 263.26 | 0.93× | 1.47× | 2/7 | 6/7 |

[front46](front46.csv)

