### tag-four versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 263.70 | 82.64 | 121.69 | 1.95× | 0.65× | 6/6 | 1/6 |
| large-17-group | 820.08 | 292.40 | 456.22 | 1.81× | 0.58× | 6/6 | 1/6 |
| large-24-exact | 1254.47 | 306.78 | 720.20 | 2.02× | 0.44× | 6/6 | 0/6 |
| Q6 distinct phrases | 241.43 | 394.94 | 226.54 | 1.03× | 1.71× | 5/6 | 6/6 |
| Q13 phrase ranking | 253.04 | 390.89 | 240.23 | 1.02× | 1.64× | 4/6 | 6/6 |
| report-Q14-100 | 426.37 | 940.96 | 421.78 | 1.05× | 2.29× | 4/6 | 6/6 |
| report-Q15-100 | 415.64 | 769.05 | 405.69 | 1.04× | 1.64× | 3/6 | 5/6 |
| Q37 URL ranking | 28.91 | 55.38 | 27.90 | 1.04× | 2.02× | 4/6 | 6/6 |
| Q38 Title ranking | 15.41 | 42.08 | 14.38 | 1.06× | 2.89× | 4/6 | 6/6 |
| phrases8 | 28.63 | 36.14 | 28.82 | 0.99× | 1.26× | 2/6 | 6/6 |
| top8 | 32.88 | 41.14 | 33.62 | 0.99× | 1.24× | 1/6 | 6/6 |
| report-Q14-8 | 53.57 | 105.19 | 53.56 | 1.03× | 1.69× | 3/6 | 6/6 |
| report-Q15-8 | 56.94 | 66.34 | 67.39 | 0.84× | 1.10× | 2/6 | 4/6 |
| self-spread-group | 12.57 | 19.75 | 12.51 | 1.04× | 1.56× | 4/6 | 6/6 |
| self-many-group | 47.66 | 41.91 | 43.53 | 1.10× | 0.97× | 6/6 | 0/6 |
| self-hot-group | 15.11 | 22.25 | 15.04 | 0.97× | 1.39× | 2/6 | 6/6 |
| self-many-exact | 30.85 | 36.64 | 27.79 | 1.08× | 1.32× | 6/6 | 6/6 |
| many-dense-SNAPPY-group | 82.88 | 47.27 | 74.45 | 1.10× | 0.60× | 6/6 | 0/6 |
| exact-Title-8 | 123.75 | 169.12 | 121.20 | 0.98× | 1.38× | 2/6 | 5/6 |
| exact-URL-8 | 119.81 | 150.85 | 115.18 | 1.03× | 1.25× | 3/6 | 6/6 |
| exact-Referer-8 | 139.89 | 180.91 | 136.81 | 0.99× | 1.16× | 3/6 | 4/6 |
| short-be7-group | 3.43 | 4.76 | 3.33 | 1.09× | 1.61× | 3/6 | 6/6 |
| short-collisions-exact | 3.46 | 3.70 | 3.43 | 1.01× | 1.14× | 3/6 | 5/6 |

[tag47-a](tag47-a.csv)

