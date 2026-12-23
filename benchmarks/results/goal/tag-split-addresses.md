### tag-split versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 124.24 | 82.62 | 139.76 | 0.87× | 0.59× | 3/10 | 1/10 |
| large-17-group | 516.28 | 371.79 | 547.37 | 0.89× | 0.59× | 3/10 | 0/10 |
| large-24-exact | 825.79 | 353.36 | 865.87 | 0.88× | 0.37× | 4/10 | 0/10 |
| Q6 distinct phrases | 254.00 | 427.26 | 265.28 | 0.96× | 1.64× | 4/10 | 9/10 |
| Q13 phrase ranking | 281.18 | 538.47 | 304.27 | 1.01× | 2.05× | 6/10 | 10/10 |
| report-Q14-100 | 489.34 | 1118.67 | 536.22 | 0.96× | 1.95× | 4/10 | 9/10 |
| report-Q15-100 | 449.38 | 756.13 | 474.88 | 0.95× | 1.64× | 4/10 | 8/10 |
| Q37 URL ranking | 27.39 | 60.13 | 26.84 | 0.99× | 2.25× | 4/10 | 10/10 |
| Q38 Title ranking | 12.92 | 35.10 | 12.58 | 1.04× | 2.78× | 6/10 | 10/10 |
| phrases8 | 28.78 | 36.02 | 28.23 | 1.01× | 1.28× | 6/10 | 10/10 |
| top8 | 40.65 | 48.17 | 34.04 | 1.03× | 1.31× | 9/10 | 9/10 |
| report-Q14-8 | 51.98 | 84.51 | 51.92 | 0.98× | 1.59× | 4/10 | 10/10 |
| report-Q15-8 | 54.99 | 72.83 | 53.20 | 1.00× | 1.38× | 5/10 | 10/10 |
| self-spread-group | 12.15 | 18.74 | 12.06 | 1.01× | 1.53× | 6/10 | 10/10 |
| self-many-group | 50.13 | 51.16 | 54.93 | 0.91× | 0.95× | 2/10 | 4/10 |
| self-hot-group | 14.20 | 21.48 | 14.00 | 0.99× | 1.51× | 5/10 | 10/10 |
| self-many-exact | 28.34 | 36.63 | 28.31 | 0.98× | 1.30× | 3/10 | 10/10 |
| many-dense-SNAPPY-group | 81.77 | 53.33 | 85.49 | 0.99× | 0.58× | 4/10 | 0/10 |
| exact-Title-8 | 126.41 | 190.71 | 129.91 | 0.99× | 1.44× | 5/10 | 10/10 |
| exact-URL-8 | 102.81 | 149.03 | 122.84 | 0.86× | 1.26× | 3/10 | 10/10 |
| exact-Referer-8 | 137.41 | 163.32 | 113.92 | 1.17× | 1.40× | 6/10 | 10/10 |
| short-be7-group | 3.83 | 7.23 | 3.78 | 1.02× | 1.48× | 5/10 | 10/10 |
| short-collisions-exact | 3.77 | 4.55 | 3.84 | 0.95× | 1.20× | 4/10 | 8/10 |

[range47-a](range47-a.csv) · [range47-b](range47-b.csv)

