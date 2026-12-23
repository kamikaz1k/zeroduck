### tag-divide versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 124.24 | 82.62 | 123.36 | 1.02× | 0.63× | 6/10 | 1/10 |
| large-17-group | 516.28 | 371.79 | 565.12 | 1.03× | 0.62× | 5/10 | 1/10 |
| large-24-exact | 825.79 | 353.36 | 945.79 | 0.87× | 0.34× | 4/10 | 0/10 |
| Q6 distinct phrases | 254.00 | 427.26 | 259.72 | 0.94× | 1.65× | 4/10 | 10/10 |
| Q13 phrase ranking | 281.18 | 538.47 | 333.68 | 1.01× | 1.94× | 5/10 | 9/10 |
| report-Q14-100 | 489.34 | 1118.67 | 507.28 | 0.88× | 2.24× | 4/10 | 10/10 |
| report-Q15-100 | 449.38 | 756.13 | 451.55 | 0.95× | 1.61× | 4/10 | 10/10 |
| Q37 URL ranking | 27.39 | 60.13 | 28.02 | 0.95× | 2.06× | 4/10 | 10/10 |
| Q38 Title ranking | 12.92 | 35.10 | 13.61 | 0.96× | 2.63× | 3/10 | 10/10 |
| phrases8 | 28.78 | 36.02 | 28.50 | 1.00× | 1.27× | 5/10 | 10/10 |
| top8 | 40.65 | 48.17 | 36.46 | 1.02× | 1.29× | 6/10 | 9/10 |
| report-Q14-8 | 51.98 | 84.51 | 52.12 | 1.01× | 1.62× | 7/10 | 10/10 |
| report-Q15-8 | 54.99 | 72.83 | 60.17 | 0.96× | 1.19× | 5/10 | 9/10 |
| self-spread-group | 12.15 | 18.74 | 12.08 | 1.02× | 1.54× | 7/10 | 10/10 |
| self-many-group | 50.13 | 51.16 | 53.50 | 0.91× | 0.97× | 2/10 | 4/10 |
| self-hot-group | 14.20 | 21.48 | 14.55 | 0.97× | 1.45× | 3/10 | 10/10 |
| self-many-exact | 28.34 | 36.63 | 27.57 | 1.01× | 1.27× | 6/10 | 10/10 |
| many-dense-SNAPPY-group | 81.77 | 53.33 | 94.85 | 0.92× | 0.59× | 3/10 | 0/10 |
| exact-Title-8 | 126.41 | 190.71 | 131.17 | 0.99× | 1.52× | 5/10 | 9/10 |
| exact-URL-8 | 102.81 | 149.03 | 104.79 | 1.00× | 1.38× | 6/10 | 10/10 |
| exact-Referer-8 | 137.41 | 163.32 | 136.69 | 0.98× | 1.23× | 5/10 | 8/10 |
| short-be7-group | 3.83 | 7.23 | 3.90 | 1.09× | 1.87× | 6/10 | 10/10 |
| short-collisions-exact | 3.77 | 4.55 | 3.23 | 1.17× | 1.49× | 9/10 | 10/10 |

[range47-a](range47-a.csv) · [range47-b](range47-b.csv)

