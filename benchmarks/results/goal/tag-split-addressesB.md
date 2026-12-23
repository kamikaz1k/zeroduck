### tag-split versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.99 | 4.33 | 4.01 | 0.97× | 1.18× | 2/5 | 4/5 |
| short-be7-group | 3.28 | 5.29 | 3.59 | 0.96× | 1.47× | 1/5 | 5/5 |
| exact-Referer-8 | 162.91 | 155.59 | 118.25 | 1.17× | 1.39× | 3/5 | 5/5 |
| exact-URL-8 | 102.75 | 146.13 | 119.22 | 0.86× | 1.22× | 2/5 | 5/5 |
| exact-Title-8 | 128.28 | 197.69 | 141.13 | 0.96× | 1.42× | 2/5 | 5/5 |
| many-dense-SNAPPY-group | 80.60 | 54.72 | 81.07 | 1.14× | 0.67× | 3/5 | 0/5 |
| self-many-exact | 28.33 | 34.93 | 28.00 | 1.00× | 1.27× | 3/5 | 5/5 |
| self-hot-group | 14.77 | 23.15 | 13.42 | 1.05× | 1.61× | 4/5 | 5/5 |
| self-many-group | 49.17 | 49.06 | 55.25 | 0.79× | 0.91× | 0/5 | 2/5 |
| self-spread-group | 12.50 | 18.79 | 12.60 | 1.05× | 1.55× | 4/5 | 5/5 |
| report-Q15-8 | 53.36 | 71.21 | 53.07 | 1.00× | 1.36× | 2/5 | 5/5 |
| report-Q14-8 | 47.95 | 83.87 | 57.32 | 0.95× | 1.48× | 0/5 | 5/5 |
| top8 | 33.98 | 47.91 | 32.84 | 1.02× | 1.29× | 5/5 | 4/5 |
| phrases8 | 28.41 | 36.14 | 28.14 | 0.99× | 1.28× | 2/5 | 5/5 |
| Q38 Title ranking | 12.63 | 34.48 | 12.76 | 1.03× | 2.70× | 3/5 | 5/5 |
| Q37 URL ranking | 27.67 | 60.16 | 26.92 | 0.97× | 2.27× | 2/5 | 5/5 |
| report-Q15-100 | 420.37 | 695.79 | 404.18 | 1.04× | 1.74× | 3/5 | 4/5 |
| report-Q14-100 | 626.96 | 855.50 | 568.25 | 1.07× | 1.77× | 3/5 | 5/5 |
| Q13 phrase ranking | 258.50 | 511.63 | 279.37 | 1.00× | 1.78× | 3/5 | 5/5 |
| Q6 distinct phrases | 276.90 | 425.02 | 265.90 | 0.95× | 1.69× | 2/5 | 4/5 |
| large-24-exact | 831.03 | 368.78 | 774.84 | 1.12× | 0.42× | 3/5 | 0/5 |
| large-17-group | 435.73 | 270.84 | 510.98 | 0.85× | 0.64× | 1/5 | 0/5 |
| large-8-exact | 125.63 | 78.67 | 127.87 | 0.99× | 0.59× | 2/5 | 0/5 |

[range47-b](range47-b.csv)

