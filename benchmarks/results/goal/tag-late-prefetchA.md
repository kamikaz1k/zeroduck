### tag-late versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 124.49 | 74.14 | 123.00 | 1.01× | 0.62× | 4/5 | 0/5 |
| large-17-group | 430.27 | 220.01 | 419.82 | 0.96× | 0.52× | 2/5 | 0/5 |
| large-24-exact | 811.90 | 280.90 | 708.92 | 1.14× | 0.40× | 4/5 | 0/5 |
| Q6 distinct phrases | 240.75 | 388.61 | 240.77 | 0.90× | 1.56× | 2/5 | 4/5 |
| Q13 phrase ranking | 237.40 | 426.60 | 248.88 | 0.92× | 1.76× | 1/5 | 5/5 |
| report-Q14-100 | 379.92 | 923.23 | 380.61 | 1.00× | 2.38× | 3/5 | 5/5 |
| report-Q15-100 | 414.80 | 616.14 | 391.52 | 1.06× | 1.58× | 3/5 | 5/5 |
| Q37 URL ranking | 28.96 | 59.31 | 27.14 | 0.97× | 2.23× | 2/5 | 5/5 |
| Q38 Title ranking | 12.21 | 33.16 | 13.13 | 0.93× | 2.62× | 0/5 | 5/5 |
| phrases8 | 32.12 | 51.97 | 37.86 | 0.83× | 1.36× | 1/5 | 5/5 |
| top8 | 32.42 | 39.11 | 33.13 | 0.99× | 1.21× | 2/5 | 5/5 |
| report-Q14-8 | 48.95 | 73.12 | 48.44 | 1.01× | 1.56× | 4/5 | 5/5 |
| report-Q15-8 | 55.62 | 62.02 | 56.77 | 0.99× | 1.18× | 2/5 | 3/5 |
| self-spread-group | 11.89 | 17.54 | 12.19 | 0.99× | 1.48× | 1/5 | 5/5 |
| self-many-group | 45.47 | 46.13 | 53.18 | 0.97× | 0.87× | 2/5 | 1/5 |
| self-hot-group | 13.53 | 18.73 | 13.19 | 1.00× | 1.43× | 3/5 | 5/5 |
| self-many-exact | 31.41 | 42.93 | 28.50 | 1.03× | 1.42× | 3/5 | 5/5 |
| many-dense-SNAPPY-group | 72.30 | 47.38 | 79.36 | 0.88× | 0.62× | 0/5 | 0/5 |
| exact-Title-8 | 114.23 | 170.43 | 116.14 | 1.01× | 1.47× | 3/5 | 4/5 |
| exact-URL-8 | 105.08 | 138.10 | 109.89 | 0.96× | 1.25× | 1/5 | 5/5 |
| exact-Referer-8 | 105.06 | 154.10 | 111.35 | 0.93× | 1.34× | 1/5 | 5/5 |
| short-be7-group | 2.96 | 4.26 | 2.87 | 1.11× | 1.53× | 3/5 | 5/5 |
| short-collisions-exact | 2.66 | 3.11 | 2.81 | 0.95× | 1.06× | 2/5 | 5/5 |
| short-be3-group | 3.16 | 4.72 | 3.14 | 1.05× | 1.45× | 3/5 | 5/5 |
| mix-high | 22.69 | 12.26 | 20.75 | 1.04× | 0.72× | 3/5 | 0/5 |
| mix-long | 16.01 | 17.21 | 16.79 | 0.99× | 0.93× | 1/5 | 2/5 |
| composite-wide | 24.13 | 18.13 | 24.29 | 1.03× | 0.74× | 3/5 | 0/5 |

[ahead47-a](ahead47-a.csv)

