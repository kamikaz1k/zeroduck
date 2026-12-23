### tag-wide versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.74 | 3.66 | 3.53 | 1.02× | 1.02× | 4/6 | 4/6 |
| short-be7-group | 2.70 | 4.29 | 2.69 | 1.01× | 1.60× | 3/6 | 6/6 |
| exact-Referer-8 | 129.41 | 175.44 | 127.02 | 0.98× | 1.36× | 2/6 | 6/6 |
| exact-URL-8 | 128.87 | 159.44 | 141.70 | 0.95× | 1.24× | 2/6 | 5/6 |
| exact-Title-8 | 139.27 | 190.96 | 130.19 | 1.04× | 1.51× | 4/6 | 6/6 |
| many-dense-SNAPPY-group | 92.69 | 50.40 | 84.85 | 0.90× | 0.57× | 2/6 | 0/6 |
| self-many-exact | 37.99 | 47.07 | 36.46 | 1.04× | 1.28× | 4/6 | 5/6 |
| self-hot-group | 14.85 | 27.02 | 14.12 | 0.99× | 1.87× | 1/6 | 6/6 |
| self-many-group | 52.73 | 43.99 | 47.57 | 1.10× | 0.89× | 4/6 | 2/6 |
| self-spread-group | 13.82 | 20.69 | 13.92 | 0.97× | 1.49× | 2/6 | 6/6 |
| report-Q15-8 | 53.50 | 63.39 | 52.79 | 1.01× | 1.23× | 4/6 | 6/6 |
| report-Q14-8 | 49.90 | 77.34 | 49.26 | 1.01× | 1.61× | 3/6 | 6/6 |
| top8 | 32.55 | 42.96 | 32.75 | 0.99× | 1.22× | 3/6 | 5/6 |
| phrases8 | 28.58 | 35.84 | 28.88 | 0.98× | 1.24× | 2/6 | 6/6 |
| Q38 Title ranking | 13.39 | 36.22 | 13.07 | 1.00× | 2.75× | 3/6 | 6/6 |
| Q37 URL ranking | 26.74 | 55.81 | 26.41 | 0.96× | 2.08× | 2/6 | 6/6 |
| report-Q15-100 | 425.07 | 595.07 | 511.36 | 0.83× | 1.31× | 2/6 | 5/6 |
| report-Q14-100 | 454.68 | 1052.02 | 406.02 | 1.11× | 2.65× | 4/6 | 6/6 |
| Q13 phrase ranking | 307.19 | 468.28 | 313.18 | 1.04× | 1.66× | 4/6 | 6/6 |
| Q6 distinct phrases | 249.14 | 404.76 | 249.38 | 1.00× | 1.65× | 3/6 | 5/6 |
| large-24-exact | 1446.73 | 313.80 | 586.57 | 2.48× | 0.45× | 6/6 | 0/6 |
| large-17-group | 714.62 | 208.36 | 376.68 | 1.95× | 0.56× | 6/6 | 1/6 |
| large-8-exact | 245.03 | 80.99 | 128.94 | 1.90× | 0.63× | 6/6 | 0/6 |

[tag47-b](tag47-b.csv)

