### tag-range versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 124.24 | 82.62 | 123.47 | 1.01× | 0.62× | 6/10 | 1/10 |
| large-17-group | 516.28 | 371.79 | 488.34 | 1.11× | 0.67× | 7/10 | 3/10 |
| large-24-exact | 825.79 | 353.36 | 969.90 | 0.87× | 0.36× | 2/10 | 0/10 |
| Q6 distinct phrases | 254.00 | 427.26 | 258.25 | 0.94× | 1.66× | 4/10 | 9/10 |
| Q13 phrase ranking | 281.18 | 538.47 | 309.98 | 0.90× | 1.89× | 3/10 | 9/10 |
| report-Q14-100 | 489.34 | 1118.67 | 524.54 | 0.98× | 2.24× | 5/10 | 10/10 |
| report-Q15-100 | 449.38 | 756.13 | 470.58 | 0.91× | 1.34× | 4/10 | 9/10 |
| Q37 URL ranking | 27.39 | 60.13 | 27.97 | 0.97× | 2.20× | 4/10 | 10/10 |
| Q38 Title ranking | 12.92 | 35.10 | 12.96 | 1.02× | 2.72× | 6/10 | 10/10 |
| phrases8 | 28.78 | 36.02 | 28.44 | 1.01× | 1.26× | 6/10 | 10/10 |
| top8 | 40.65 | 48.17 | 35.68 | 1.01× | 1.26× | 6/10 | 8/10 |
| report-Q14-8 | 51.98 | 84.51 | 49.79 | 0.98× | 1.72× | 3/10 | 9/10 |
| report-Q15-8 | 54.99 | 72.83 | 70.30 | 0.97× | 1.09× | 3/10 | 7/10 |
| self-spread-group | 12.15 | 18.74 | 12.33 | 1.02× | 1.51× | 6/10 | 10/10 |
| self-many-group | 50.13 | 51.16 | 49.80 | 1.02× | 0.98× | 7/10 | 5/10 |
| self-hot-group | 14.20 | 21.48 | 13.55 | 1.01× | 1.52× | 6/10 | 10/10 |
| self-many-exact | 28.34 | 36.63 | 27.60 | 1.00× | 1.28× | 4/10 | 9/10 |
| many-dense-SNAPPY-group | 81.77 | 53.33 | 89.51 | 0.89× | 0.60× | 4/10 | 0/10 |
| exact-Title-8 | 126.41 | 190.71 | 126.30 | 1.00× | 1.51× | 5/10 | 9/10 |
| exact-URL-8 | 102.81 | 149.03 | 113.18 | 0.93× | 1.40× | 3/10 | 9/10 |
| exact-Referer-8 | 137.41 | 163.32 | 117.20 | 1.07× | 1.36× | 6/10 | 9/10 |
| short-be7-group | 3.83 | 7.23 | 3.97 | 0.91× | 1.47× | 4/10 | 9/10 |
| short-collisions-exact | 3.77 | 4.55 | 3.01 | 1.12× | 1.49× | 7/10 | 9/10 |

[range47-a](range47-a.csv) · [range47-b](range47-b.csv)

