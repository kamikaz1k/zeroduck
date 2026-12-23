### tag-late versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 127.44 | 75.84 | 122.25 | 1.03× | 0.62× | 7/10 | 0/10 |
| large-17-group | 439.29 | 225.83 | 432.00 | 0.98× | 0.53× | 5/10 | 1/10 |
| large-24-exact | 801.18 | 281.29 | 795.38 | 1.13× | 0.38× | 6/10 | 0/10 |
| Q6 distinct phrases | 251.81 | 382.17 | 238.44 | 1.07× | 1.64× | 6/10 | 8/10 |
| Q13 phrase ranking | 238.52 | 428.24 | 240.89 | 0.98× | 1.76× | 4/10 | 10/10 |
| report-Q14-100 | 401.29 | 1012.82 | 423.01 | 0.96× | 2.41× | 4/10 | 10/10 |
| report-Q15-100 | 412.98 | 596.27 | 402.32 | 0.96× | 1.50× | 3/10 | 9/10 |
| Q37 URL ranking | 26.86 | 55.80 | 26.88 | 1.00× | 2.10× | 5/10 | 10/10 |
| Q38 Title ranking | 12.74 | 35.84 | 13.15 | 0.96× | 2.62× | 3/10 | 10/10 |
| phrases8 | 30.49 | 40.43 | 29.73 | 0.99× | 1.33× | 3/10 | 10/10 |
| top8 | 32.27 | 39.90 | 32.79 | 0.99× | 1.21× | 4/10 | 10/10 |
| report-Q14-8 | 48.67 | 76.35 | 48.21 | 1.01× | 1.57× | 6/10 | 9/10 |
| report-Q15-8 | 51.87 | 60.13 | 51.51 | 1.01× | 1.15× | 6/10 | 7/10 |
| self-spread-group | 12.02 | 18.75 | 12.45 | 1.00× | 1.52× | 5/10 | 10/10 |
| self-many-group | 45.04 | 43.30 | 53.18 | 0.96× | 0.87× | 3/10 | 1/10 |
| self-hot-group | 13.26 | 18.82 | 13.12 | 1.01× | 1.44× | 7/10 | 10/10 |
| self-many-exact | 36.52 | 41.86 | 32.32 | 1.07× | 1.40× | 6/10 | 9/10 |
| many-dense-SNAPPY-group | 72.96 | 49.36 | 81.88 | 0.89× | 0.59× | 0/10 | 0/10 |
| exact-Title-8 | 137.26 | 178.46 | 118.81 | 1.09× | 1.54× | 6/10 | 9/10 |
| exact-URL-8 | 105.63 | 148.44 | 115.37 | 0.94× | 1.24× | 3/10 | 10/10 |
| exact-Referer-8 | 108.04 | 144.77 | 112.35 | 0.98× | 1.31× | 4/10 | 9/10 |
| short-be7-group | 2.65 | 4.04 | 2.65 | 1.02× | 1.54× | 6/10 | 10/10 |
| short-collisions-exact | 2.60 | 3.12 | 2.71 | 0.95× | 1.13× | 4/10 | 9/10 |
| short-be3-group | 3.08 | 4.56 | 3.08 | 1.06× | 1.54× | 6/10 | 10/10 |
| mix-high | 16.62 | 11.76 | 15.85 | 1.06× | 0.69× | 6/10 | 0/10 |
| mix-long | 15.98 | 16.80 | 15.96 | 1.00× | 1.00× | 5/10 | 5/10 |
| composite-wide | 24.29 | 17.70 | 24.21 | 1.03× | 0.74× | 7/10 | 1/10 |

[ahead47-a](ahead47-a.csv) · [ahead47-b](ahead47-b.csv)

