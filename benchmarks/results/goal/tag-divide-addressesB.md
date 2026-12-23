### tag-divide versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.99 | 4.33 | 3.26 | 1.22× | 1.35× | 5/5 | 5/5 |
| short-be7-group | 3.28 | 5.29 | 3.69 | 0.89× | 1.60× | 1/5 | 5/5 |
| exact-Referer-8 | 162.91 | 155.59 | 153.22 | 1.05× | 1.25× | 3/5 | 3/5 |
| exact-URL-8 | 102.75 | 146.13 | 104.84 | 0.97× | 1.38× | 2/5 | 5/5 |
| exact-Title-8 | 128.28 | 197.69 | 137.11 | 0.96× | 1.50× | 2/5 | 4/5 |
| many-dense-SNAPPY-group | 80.60 | 54.72 | 88.51 | 0.90× | 0.59× | 2/5 | 0/5 |
| self-many-exact | 28.33 | 34.93 | 27.44 | 1.03× | 1.26× | 4/5 | 5/5 |
| self-hot-group | 14.77 | 23.15 | 13.61 | 1.05× | 1.46× | 3/5 | 5/5 |
| self-many-group | 49.17 | 49.06 | 52.37 | 0.91× | 0.94× | 0/5 | 2/5 |
| self-spread-group | 12.50 | 18.79 | 12.39 | 1.04× | 1.52× | 4/5 | 5/5 |
| report-Q15-8 | 53.36 | 71.21 | 59.70 | 0.89× | 1.21× | 2/5 | 4/5 |
| report-Q14-8 | 47.95 | 83.87 | 54.60 | 1.00× | 1.58× | 3/5 | 5/5 |
| top8 | 33.98 | 47.91 | 35.67 | 0.96× | 1.28× | 2/5 | 4/5 |
| phrases8 | 28.41 | 36.14 | 28.36 | 0.99× | 1.27× | 2/5 | 5/5 |
| Q38 Title ranking | 12.63 | 34.48 | 13.31 | 0.93× | 2.62× | 1/5 | 5/5 |
| Q37 URL ranking | 27.67 | 60.16 | 28.25 | 0.99× | 2.13× | 2/5 | 5/5 |
| report-Q15-100 | 420.37 | 695.79 | 430.62 | 0.91× | 1.62× | 2/5 | 5/5 |
| report-Q14-100 | 626.96 | 855.50 | 373.50 | 1.05× | 2.25× | 4/5 | 5/5 |
| Q13 phrase ranking | 258.50 | 511.63 | 260.45 | 1.02× | 2.09× | 3/5 | 4/5 |
| Q6 distinct phrases | 276.90 | 425.02 | 261.03 | 0.94× | 1.63× | 2/5 | 5/5 |
| large-24-exact | 831.03 | 368.78 | 917.72 | 0.91× | 0.35× | 2/5 | 0/5 |
| large-17-group | 435.73 | 270.84 | 471.78 | 0.85× | 0.62× | 2/5 | 0/5 |
| large-8-exact | 125.63 | 78.67 | 122.87 | 1.03× | 0.60× | 3/5 | 0/5 |

[range47-b](range47-b.csv)

