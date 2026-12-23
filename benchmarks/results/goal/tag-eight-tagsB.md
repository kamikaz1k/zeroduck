### tag-eight versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.74 | 3.66 | 3.84 | 1.04× | 0.99× | 5/6 | 3/6 |
| short-be7-group | 2.70 | 4.29 | 2.73 | 1.01× | 1.49× | 4/6 | 6/6 |
| exact-Referer-8 | 129.41 | 175.44 | 113.84 | 1.15× | 1.50× | 6/6 | 6/6 |
| exact-URL-8 | 128.87 | 159.44 | 113.29 | 1.17× | 1.36× | 5/6 | 6/6 |
| exact-Title-8 | 139.27 | 190.96 | 127.18 | 1.03× | 1.40× | 3/6 | 4/6 |
| many-dense-SNAPPY-group | 92.69 | 50.40 | 78.48 | 1.16× | 0.67× | 5/6 | 0/6 |
| self-many-exact | 37.99 | 47.07 | 38.40 | 0.97× | 1.24× | 3/6 | 5/6 |
| self-hot-group | 14.85 | 27.02 | 17.18 | 0.82× | 1.56× | 1/6 | 6/6 |
| self-many-group | 52.73 | 43.99 | 49.98 | 1.00× | 0.93× | 3/6 | 2/6 |
| self-spread-group | 13.82 | 20.69 | 14.43 | 0.98× | 1.46× | 1/6 | 6/6 |
| report-Q15-8 | 53.50 | 63.39 | 52.51 | 1.00× | 1.21× | 3/6 | 6/6 |
| report-Q14-8 | 49.90 | 77.34 | 50.51 | 0.97× | 1.50× | 2/6 | 4/6 |
| top8 | 32.55 | 42.96 | 32.76 | 0.99× | 1.19× | 1/6 | 6/6 |
| phrases8 | 28.58 | 35.84 | 28.34 | 1.01× | 1.27× | 4/6 | 6/6 |
| Q38 Title ranking | 13.39 | 36.22 | 13.88 | 0.96× | 2.67× | 2/6 | 6/6 |
| Q37 URL ranking | 26.74 | 55.81 | 27.01 | 0.97× | 2.11× | 1/6 | 6/6 |
| report-Q15-100 | 425.07 | 595.07 | 375.63 | 1.14× | 1.59× | 6/6 | 6/6 |
| report-Q14-100 | 454.68 | 1052.02 | 454.95 | 1.00× | 2.13× | 3/6 | 6/6 |
| Q13 phrase ranking | 307.19 | 468.28 | 250.10 | 1.16× | 1.89× | 6/6 | 6/6 |
| Q6 distinct phrases | 249.14 | 404.76 | 252.35 | 1.04× | 1.60× | 4/6 | 6/6 |
| large-24-exact | 1446.73 | 313.80 | 766.72 | 1.85× | 0.39× | 6/6 | 0/6 |
| large-17-group | 714.62 | 208.36 | 425.73 | 1.64× | 0.49× | 5/6 | 0/6 |
| large-8-exact | 245.03 | 80.99 | 130.62 | 1.84× | 0.61× | 5/6 | 0/6 |

[tag47-b](tag47-b.csv)

