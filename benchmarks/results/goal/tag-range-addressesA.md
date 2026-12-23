### tag-range versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 120.89 | 88.95 | 109.82 | 1.08× | 0.70× | 4/5 | 1/5 |
| large-17-group | 805.55 | 381.13 | 575.43 | 1.40× | 0.66× | 4/5 | 1/5 |
| large-24-exact | 811.62 | 326.82 | 985.13 | 0.80× | 0.34× | 1/5 | 0/5 |
| Q6 distinct phrases | 246.61 | 429.51 | 263.44 | 0.88× | 1.65× | 2/5 | 4/5 |
| Q13 phrase ranking | 287.46 | 1009.98 | 380.02 | 0.91× | 2.66× | 2/5 | 4/5 |
| report-Q14-100 | 474.20 | 1307.34 | 462.31 | 0.96× | 2.36× | 2/5 | 5/5 |
| report-Q15-100 | 469.84 | 811.37 | 693.80 | 0.68× | 1.18× | 1/5 | 4/5 |
| Q37 URL ranking | 26.33 | 59.20 | 28.57 | 0.95× | 2.18× | 2/5 | 5/5 |
| Q38 Title ranking | 13.38 | 35.90 | 13.09 | 1.00× | 2.81× | 3/5 | 5/5 |
| phrases8 | 29.14 | 35.86 | 28.67 | 1.01× | 1.26× | 3/5 | 5/5 |
| top8 | 47.31 | 52.31 | 44.76 | 0.99× | 1.23× | 2/5 | 4/5 |
| report-Q14-8 | 55.32 | 91.91 | 51.26 | 1.17× | 1.74× | 3/5 | 4/5 |
| report-Q15-8 | 56.61 | 85.42 | 80.72 | 0.72× | 1.04× | 1/5 | 3/5 |
| self-spread-group | 11.97 | 18.51 | 12.03 | 1.00× | 1.51× | 3/5 | 5/5 |
| self-many-group | 51.74 | 53.25 | 50.49 | 1.09× | 1.02× | 4/5 | 3/5 |
| self-hot-group | 13.93 | 19.81 | 14.34 | 0.99× | 1.38× | 2/5 | 5/5 |
| self-many-exact | 28.34 | 47.60 | 30.94 | 1.00× | 1.35× | 1/5 | 4/5 |
| many-dense-SNAPPY-group | 82.94 | 51.95 | 102.45 | 0.72× | 0.46× | 2/5 | 0/5 |
| exact-Title-8 | 123.36 | 173.38 | 119.92 | 1.01× | 1.44× | 3/5 | 5/5 |
| exact-URL-8 | 104.42 | 151.73 | 123.86 | 0.87× | 1.40× | 1/5 | 4/5 |
| exact-Referer-8 | 135.45 | 171.05 | 115.65 | 1.14× | 1.34× | 3/5 | 5/5 |
| short-be7-group | 4.99 | 8.31 | 4.79 | 0.85× | 1.94× | 2/5 | 4/5 |
| short-collisions-exact | 3.24 | 4.83 | 3.28 | 1.11× | 1.50× | 3/5 | 5/5 |

[range47-a](range47-a.csv)

