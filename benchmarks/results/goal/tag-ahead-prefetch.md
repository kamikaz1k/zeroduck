### tag-ahead versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 127.44 | 75.84 | 128.50 | 0.96× | 0.58× | 4/10 | 0/10 |
| large-17-group | 439.29 | 225.83 | 468.08 | 0.98× | 0.49× | 5/10 | 1/10 |
| large-24-exact | 801.18 | 281.29 | 764.69 | 0.94× | 0.38× | 4/10 | 0/10 |
| Q6 distinct phrases | 251.81 | 382.17 | 234.78 | 1.05× | 1.58× | 7/10 | 10/10 |
| Q13 phrase ranking | 238.52 | 428.24 | 244.39 | 0.94× | 1.66× | 3/10 | 10/10 |
| report-Q14-100 | 401.29 | 1012.82 | 401.25 | 0.99× | 2.42× | 5/10 | 10/10 |
| report-Q15-100 | 412.98 | 596.27 | 401.23 | 0.98× | 1.49× | 4/10 | 9/10 |
| Q37 URL ranking | 26.86 | 55.80 | 26.52 | 1.01× | 2.07× | 6/10 | 10/10 |
| Q38 Title ranking | 12.74 | 35.84 | 13.27 | 0.95× | 2.60× | 4/10 | 10/10 |
| phrases8 | 30.49 | 40.43 | 28.26 | 1.00× | 1.39× | 5/10 | 10/10 |
| top8 | 32.27 | 39.90 | 32.44 | 0.99× | 1.20× | 3/10 | 10/10 |
| report-Q14-8 | 48.67 | 76.35 | 47.15 | 1.04× | 1.58× | 9/10 | 10/10 |
| report-Q15-8 | 51.87 | 60.13 | 52.98 | 0.97× | 1.09× | 1/10 | 8/10 |
| self-spread-group | 12.02 | 18.75 | 12.69 | 0.96× | 1.43× | 3/10 | 10/10 |
| self-many-group | 45.04 | 43.30 | 47.52 | 1.02× | 0.92× | 7/10 | 1/10 |
| self-hot-group | 13.26 | 18.82 | 13.42 | 0.99× | 1.41× | 2/10 | 10/10 |
| self-many-exact | 36.52 | 41.86 | 27.45 | 1.27× | 1.55× | 10/10 | 10/10 |
| many-dense-SNAPPY-group | 72.96 | 49.36 | 81.51 | 0.93× | 0.59× | 2/10 | 0/10 |
| exact-Title-8 | 137.26 | 178.46 | 123.81 | 1.08× | 1.54× | 7/10 | 9/10 |
| exact-URL-8 | 105.63 | 148.44 | 119.55 | 0.93× | 1.22× | 3/10 | 9/10 |
| exact-Referer-8 | 108.04 | 144.77 | 109.06 | 0.98× | 1.35× | 5/10 | 10/10 |
| short-be7-group | 2.65 | 4.04 | 2.58 | 0.98× | 1.45× | 4/10 | 10/10 |
| short-collisions-exact | 2.60 | 3.12 | 2.50 | 1.05× | 1.24× | 7/10 | 9/10 |
| short-be3-group | 3.08 | 4.56 | 3.06 | 1.00× | 1.61× | 5/10 | 10/10 |
| mix-high | 16.62 | 11.76 | 20.21 | 0.90× | 0.65× | 3/10 | 0/10 |
| mix-long | 15.98 | 16.80 | 16.28 | 1.00× | 0.96× | 5/10 | 3/10 |
| composite-wide | 24.29 | 17.70 | 24.84 | 0.99× | 0.69× | 5/10 | 1/10 |

[ahead47-a](ahead47-a.csv) · [ahead47-b](ahead47-b.csv)

