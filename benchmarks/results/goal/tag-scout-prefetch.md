### tag-scout versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 127.44 | 75.84 | 130.27 | 0.95× | 0.58× | 4/10 | 0/10 |
| large-17-group | 439.29 | 225.83 | 480.77 | 0.92× | 0.47× | 4/10 | 1/10 |
| large-24-exact | 801.18 | 281.29 | 797.47 | 0.99× | 0.37× | 5/10 | 0/10 |
| Q6 distinct phrases | 251.81 | 382.17 | 238.65 | 1.04× | 1.61× | 5/10 | 10/10 |
| Q13 phrase ranking | 238.52 | 428.24 | 251.39 | 0.93× | 1.75× | 3/10 | 9/10 |
| report-Q14-100 | 401.29 | 1012.82 | 406.87 | 0.95× | 2.30× | 3/10 | 10/10 |
| report-Q15-100 | 412.98 | 596.27 | 417.27 | 1.03× | 1.44× | 5/10 | 9/10 |
| Q37 URL ranking | 26.86 | 55.80 | 26.51 | 0.99× | 2.04× | 5/10 | 10/10 |
| Q38 Title ranking | 12.74 | 35.84 | 12.83 | 0.98× | 2.65× | 5/10 | 10/10 |
| phrases8 | 30.49 | 40.43 | 28.78 | 1.03× | 1.38× | 6/10 | 10/10 |
| top8 | 32.27 | 39.90 | 32.16 | 1.00× | 1.25× | 5/10 | 10/10 |
| report-Q14-8 | 48.67 | 76.35 | 47.53 | 1.03× | 1.59× | 8/10 | 10/10 |
| report-Q15-8 | 51.87 | 60.13 | 53.36 | 0.99× | 1.14× | 3/10 | 8/10 |
| self-spread-group | 12.02 | 18.75 | 13.21 | 0.90× | 1.35× | 2/10 | 10/10 |
| self-many-group | 45.04 | 43.30 | 45.94 | 1.05× | 0.95× | 6/10 | 1/10 |
| self-hot-group | 13.26 | 18.82 | 13.79 | 0.96× | 1.36× | 0/10 | 10/10 |
| self-many-exact | 36.52 | 41.86 | 34.05 | 1.04× | 1.34× | 7/10 | 10/10 |
| many-dense-SNAPPY-group | 72.96 | 49.36 | 84.47 | 0.90× | 0.60× | 4/10 | 0/10 |
| exact-Title-8 | 137.26 | 178.46 | 122.47 | 1.12× | 1.54× | 7/10 | 9/10 |
| exact-URL-8 | 105.63 | 148.44 | 111.49 | 0.99× | 1.33× | 5/10 | 8/10 |
| exact-Referer-8 | 108.04 | 144.77 | 108.04 | 1.00× | 1.33× | 5/10 | 10/10 |
| short-be7-group | 2.65 | 4.04 | 2.69 | 0.98× | 1.49× | 4/10 | 10/10 |
| short-collisions-exact | 2.60 | 3.12 | 2.73 | 0.93× | 1.12× | 3/10 | 8/10 |
| short-be3-group | 3.08 | 4.56 | 3.06 | 1.01× | 1.51× | 5/10 | 10/10 |
| mix-high | 16.62 | 11.76 | 16.70 | 0.98× | 0.68× | 4/10 | 0/10 |
| mix-long | 15.98 | 16.80 | 15.76 | 1.04× | 0.99× | 7/10 | 5/10 |
| composite-wide | 24.29 | 17.70 | 25.04 | 0.99× | 0.71× | 5/10 | 1/10 |

[ahead47-a](ahead47-a.csv) · [ahead47-b](ahead47-b.csv)

