### queue-8 versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 25.41 | 55.43 | 25.56 | 0.97× | 2.19× | 2/7 | 7/7 |
| Q38 Title ranking | 12.34 | 34.35 | 12.46 | 1.00× | 2.80× | 3/7 | 7/7 |
| exact-URL-8 | 141.98 | 149.36 | 149.70 | 1.01× | 1.05× | 4/7 | 4/7 |
| exact-Referer-8 | 130.82 | 148.14 | 128.52 | 1.00× | 1.11× | 3/7 | 4/7 |
| self-spread-group | 15.12 | 20.40 | 14.69 | 1.00× | 1.40× | 3/7 | 6/7 |
| self-hot-group | 13.27 | 21.33 | 15.54 | 0.90× | 1.46× | 3/7 | 7/7 |
| self-dict-group | 4.06 | 6.29 | 4.09 | 0.99× | 1.49× | 3/7 | 7/7 |
| self-many-group | 45.70 | 43.34 | 47.25 | 1.04× | 0.90× | 4/7 | 1/7 |
| self-many-exact | 30.68 | 35.62 | 36.10 | 0.94× | 0.99× | 1/7 | 3/7 |
| many-dense-SNAPPY-group | 74.33 | 49.04 | 66.60 | 0.98× | 0.69× | 3/7 | 1/7 |
| many-sparse-SNAPPY-group | 23.85 | 19.73 | 20.55 | 1.03× | 0.90× | 4/7 | 2/7 |
| composite-wide | 29.77 | 20.79 | 32.54 | 1.02× | 0.62× | 4/7 | 0/7 |
| composite-one | 19.59 | 17.37 | 19.93 | 0.96× | 0.87× | 2/7 | 0/7 |
| composite-hot | 5.75 | 7.15 | 5.57 | 0.98× | 1.23× | 3/7 | 7/7 |
| report-Q15-8 | 54.90 | 58.44 | 55.51 | 0.97× | 1.04× | 3/7 | 4/7 |
| report-Q14-8 | 54.60 | 76.65 | 52.43 | 1.03× | 1.47× | 5/7 | 7/7 |
| phrases8 | 31.38 | 38.17 | 31.94 | 0.98× | 1.19× | 2/7 | 7/7 |
| top8 | 34.52 | 41.17 | 35.48 | 0.97× | 1.15× | 2/7 | 7/7 |
| report-Q15-100 | 443.88 | 617.11 | 462.72 | 0.99× | 1.20× | 3/7 | 6/7 |
| report-Q14-100 | 464.25 | 804.21 | 462.35 | 1.01× | 1.70× | 4/7 | 7/7 |
| Q13 phrase ranking | 360.79 | 499.62 | 323.07 | 1.14× | 1.54× | 6/7 | 7/7 |
| Q6 distinct phrases | 268.16 | 435.85 | 261.99 | 0.96× | 1.50× | 2/7 | 7/7 |

[front46](front46.csv)

