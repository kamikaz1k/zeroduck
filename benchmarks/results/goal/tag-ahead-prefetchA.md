### tag-ahead versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 124.49 | 74.14 | 128.63 | 0.96× | 0.57× | 1/5 | 0/5 |
| large-17-group | 430.27 | 220.01 | 472.10 | 0.94× | 0.47× | 2/5 | 0/5 |
| large-24-exact | 811.90 | 280.90 | 762.53 | 0.88× | 0.37× | 2/5 | 0/5 |
| Q6 distinct phrases | 240.75 | 388.61 | 234.45 | 0.96× | 1.66× | 2/5 | 5/5 |
| Q13 phrase ranking | 237.40 | 426.60 | 242.85 | 0.93× | 1.71× | 2/5 | 5/5 |
| report-Q14-100 | 379.92 | 923.23 | 384.28 | 0.96× | 2.18× | 2/5 | 5/5 |
| report-Q15-100 | 414.80 | 616.14 | 384.86 | 1.03× | 1.58× | 3/5 | 5/5 |
| Q37 URL ranking | 28.96 | 59.31 | 26.18 | 1.02× | 2.33× | 4/5 | 5/5 |
| Q38 Title ranking | 12.21 | 33.16 | 13.28 | 0.92× | 2.56× | 0/5 | 5/5 |
| phrases8 | 32.12 | 51.97 | 32.44 | 0.97× | 1.60× | 2/5 | 5/5 |
| top8 | 32.42 | 39.11 | 32.67 | 0.99× | 1.17× | 1/5 | 5/5 |
| report-Q14-8 | 48.95 | 73.12 | 46.84 | 1.05× | 1.56× | 5/5 | 5/5 |
| report-Q15-8 | 55.62 | 62.02 | 53.11 | 1.00× | 1.17× | 1/5 | 3/5 |
| self-spread-group | 11.89 | 17.54 | 12.60 | 0.95× | 1.39× | 0/5 | 5/5 |
| self-many-group | 45.47 | 46.13 | 51.45 | 1.01× | 0.90× | 3/5 | 0/5 |
| self-hot-group | 13.53 | 18.73 | 13.36 | 0.99× | 1.42× | 2/5 | 5/5 |
| self-many-exact | 31.41 | 42.93 | 27.44 | 1.14× | 1.56× | 5/5 | 5/5 |
| many-dense-SNAPPY-group | 72.30 | 47.38 | 72.45 | 0.99× | 0.65× | 2/5 | 0/5 |
| exact-Title-8 | 114.23 | 170.43 | 118.79 | 1.04× | 1.54× | 3/5 | 4/5 |
| exact-URL-8 | 105.08 | 138.10 | 107.62 | 0.99× | 1.34× | 2/5 | 5/5 |
| exact-Referer-8 | 105.06 | 154.10 | 111.26 | 0.93× | 1.37× | 2/5 | 5/5 |
| short-be7-group | 2.96 | 4.26 | 3.30 | 0.98× | 1.33× | 2/5 | 5/5 |
| short-collisions-exact | 2.66 | 3.11 | 2.49 | 1.07× | 1.20× | 4/5 | 4/5 |
| short-be3-group | 3.16 | 4.72 | 2.98 | 1.01× | 1.59× | 3/5 | 5/5 |
| mix-high | 22.69 | 12.26 | 21.78 | 0.92× | 0.75× | 2/5 | 0/5 |
| mix-long | 16.01 | 17.21 | 18.18 | 0.97× | 0.90× | 1/5 | 1/5 |
| composite-wide | 24.13 | 18.13 | 24.95 | 0.99× | 0.70× | 2/5 | 0/5 |

[ahead47-a](ahead47-a.csv)

