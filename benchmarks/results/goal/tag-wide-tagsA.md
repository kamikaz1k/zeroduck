### tag-wide versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 263.70 | 82.64 | 138.15 | 1.63× | 0.59× | 6/6 | 0/6 |
| large-17-group | 820.08 | 292.40 | 452.74 | 1.99× | 0.60× | 6/6 | 1/6 |
| large-24-exact | 1254.47 | 306.78 | 547.53 | 2.29× | 0.57× | 6/6 | 0/6 |
| Q6 distinct phrases | 241.43 | 394.94 | 287.64 | 0.88× | 1.40× | 2/6 | 4/6 |
| Q13 phrase ranking | 253.04 | 390.89 | 258.70 | 0.98× | 1.52× | 1/6 | 6/6 |
| report-Q14-100 | 426.37 | 940.96 | 410.41 | 0.97× | 2.30× | 2/6 | 6/6 |
| report-Q15-100 | 415.64 | 769.05 | 450.32 | 0.98× | 1.54× | 3/6 | 6/6 |
| Q37 URL ranking | 28.91 | 55.38 | 27.80 | 0.98× | 2.01× | 2/6 | 6/6 |
| Q38 Title ranking | 15.41 | 42.08 | 15.88 | 0.95× | 2.71× | 3/6 | 6/6 |
| phrases8 | 28.63 | 36.14 | 29.13 | 0.99× | 1.24× | 3/6 | 6/6 |
| top8 | 32.88 | 41.14 | 33.95 | 0.97× | 1.23× | 1/6 | 6/6 |
| report-Q14-8 | 53.57 | 105.19 | 58.77 | 1.01× | 1.69× | 3/6 | 6/6 |
| report-Q15-8 | 56.94 | 66.34 | 55.78 | 1.00× | 1.16× | 3/6 | 6/6 |
| self-spread-group | 12.57 | 19.75 | 13.25 | 1.00× | 1.56× | 3/6 | 6/6 |
| self-many-group | 47.66 | 41.91 | 45.09 | 1.06× | 0.92× | 5/6 | 0/6 |
| self-hot-group | 15.11 | 22.25 | 15.29 | 0.97× | 1.42× | 2/6 | 6/6 |
| self-many-exact | 30.85 | 36.64 | 28.28 | 1.04× | 1.28× | 6/6 | 6/6 |
| many-dense-SNAPPY-group | 82.88 | 47.27 | 82.95 | 1.15× | 0.57× | 4/6 | 0/6 |
| exact-Title-8 | 123.75 | 169.12 | 124.07 | 0.96× | 1.34× | 2/6 | 5/6 |
| exact-URL-8 | 119.81 | 150.85 | 131.56 | 0.91× | 1.16× | 0/6 | 5/6 |
| exact-Referer-8 | 139.89 | 180.91 | 134.58 | 1.03× | 1.37× | 5/6 | 6/6 |
| short-be7-group | 3.43 | 4.76 | 3.61 | 1.04× | 1.46× | 3/6 | 6/6 |
| short-collisions-exact | 3.46 | 3.70 | 3.64 | 0.93× | 1.00× | 0/6 | 3/6 |

[tag47-a](tag47-a.csv)

