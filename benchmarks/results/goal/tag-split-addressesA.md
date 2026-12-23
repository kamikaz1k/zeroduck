### tag-split versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 120.89 | 88.95 | 146.51 | 0.83× | 0.51× | 1/5 | 1/5 |
| large-17-group | 805.55 | 381.13 | 641.81 | 0.95× | 0.54× | 2/5 | 0/5 |
| large-24-exact | 811.62 | 326.82 | 917.39 | 0.79× | 0.35× | 1/5 | 0/5 |
| Q6 distinct phrases | 246.61 | 429.51 | 264.66 | 0.96× | 1.43× | 2/5 | 5/5 |
| Q13 phrase ranking | 287.46 | 1009.98 | 317.06 | 1.10× | 3.10× | 3/5 | 5/5 |
| report-Q14-100 | 474.20 | 1307.34 | 504.19 | 0.91× | 2.58× | 1/5 | 4/5 |
| report-Q15-100 | 469.84 | 811.37 | 516.70 | 0.87× | 1.34× | 1/5 | 4/5 |
| Q37 URL ranking | 26.33 | 59.20 | 26.76 | 0.99× | 2.15× | 2/5 | 5/5 |
| Q38 Title ranking | 13.38 | 35.90 | 12.31 | 1.09× | 2.86× | 3/5 | 5/5 |
| phrases8 | 29.14 | 35.86 | 28.32 | 1.02× | 1.28× | 4/5 | 5/5 |
| top8 | 47.31 | 52.31 | 35.24 | 1.04× | 1.48× | 4/5 | 5/5 |
| report-Q14-8 | 55.32 | 91.91 | 51.37 | 1.08× | 1.75× | 4/5 | 5/5 |
| report-Q15-8 | 56.61 | 85.42 | 54.42 | 1.01× | 1.52× | 3/5 | 5/5 |
| self-spread-group | 11.97 | 18.51 | 12.03 | 0.99× | 1.50× | 2/5 | 5/5 |
| self-many-group | 51.74 | 53.25 | 54.49 | 0.92× | 0.98× | 2/5 | 2/5 |
| self-hot-group | 13.93 | 19.81 | 14.72 | 0.93× | 1.40× | 1/5 | 5/5 |
| self-many-exact | 28.34 | 47.60 | 28.88 | 0.97× | 1.54× | 0/5 | 5/5 |
| many-dense-SNAPPY-group | 82.94 | 51.95 | 90.55 | 0.99× | 0.56× | 1/5 | 0/5 |
| exact-Title-8 | 123.36 | 173.38 | 119.04 | 1.01× | 1.45× | 3/5 | 5/5 |
| exact-URL-8 | 104.42 | 151.73 | 126.46 | 0.86× | 1.31× | 1/5 | 5/5 |
| exact-Referer-8 | 135.45 | 171.05 | 109.95 | 1.21× | 1.40× | 3/5 | 5/5 |
| short-be7-group | 4.99 | 8.31 | 4.16 | 1.09× | 1.72× | 4/5 | 5/5 |
| short-collisions-exact | 3.24 | 4.83 | 3.56 | 0.79× | 1.34× | 2/5 | 4/5 |

[range47-a](range47-a.csv)

