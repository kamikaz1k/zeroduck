### tag-divide versus tag-eight and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | tag-eight | DuckDB | Candidate | vs tag-eight | vs DuckDB | Wins vs tag-eight | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 120.89 | 88.95 | 123.84 | 1.00× | 0.66× | 3/5 | 1/5 |
| large-17-group | 805.55 | 381.13 | 615.39 | 1.10× | 0.70× | 3/5 | 1/5 |
| large-24-exact | 811.62 | 326.82 | 973.87 | 0.83× | 0.34× | 2/5 | 0/5 |
| Q6 distinct phrases | 246.61 | 429.51 | 240.75 | 0.94× | 1.68× | 2/5 | 5/5 |
| Q13 phrase ranking | 287.46 | 1009.98 | 455.07 | 0.86× | 1.80× | 2/5 | 5/5 |
| report-Q14-100 | 474.20 | 1307.34 | 849.37 | 0.61× | 1.39× | 0/5 | 5/5 |
| report-Q15-100 | 469.84 | 811.37 | 481.54 | 0.98× | 1.61× | 2/5 | 5/5 |
| Q37 URL ranking | 26.33 | 59.20 | 27.79 | 0.92× | 2.05× | 2/5 | 5/5 |
| Q38 Title ranking | 13.38 | 35.90 | 13.77 | 0.98× | 2.75× | 2/5 | 5/5 |
| phrases8 | 29.14 | 35.86 | 28.86 | 1.01× | 1.25× | 3/5 | 5/5 |
| top8 | 47.31 | 52.31 | 39.84 | 1.05× | 1.34× | 4/5 | 5/5 |
| report-Q14-8 | 55.32 | 91.91 | 49.64 | 1.14× | 1.67× | 4/5 | 5/5 |
| report-Q15-8 | 56.61 | 85.42 | 60.64 | 1.02× | 1.18× | 3/5 | 5/5 |
| self-spread-group | 11.97 | 18.51 | 11.93 | 1.00× | 1.56× | 3/5 | 5/5 |
| self-many-group | 51.74 | 53.25 | 54.85 | 0.88× | 1.00× | 2/5 | 2/5 |
| self-hot-group | 13.93 | 19.81 | 15.31 | 0.95× | 1.44× | 0/5 | 5/5 |
| self-many-exact | 28.34 | 47.60 | 33.35 | 1.00× | 1.54× | 2/5 | 5/5 |
| many-dense-SNAPPY-group | 82.94 | 51.95 | 101.06 | 0.94× | 0.59× | 1/5 | 0/5 |
| exact-Title-8 | 123.36 | 173.38 | 130.56 | 1.03× | 1.54× | 3/5 | 5/5 |
| exact-URL-8 | 104.42 | 151.73 | 101.32 | 1.01× | 1.50× | 4/5 | 5/5 |
| exact-Referer-8 | 135.45 | 171.05 | 119.10 | 0.91× | 1.21× | 2/5 | 5/5 |
| short-be7-group | 4.99 | 8.31 | 4.11 | 1.18× | 2.12× | 5/5 | 5/5 |
| short-collisions-exact | 3.24 | 4.83 | 3.04 | 1.14× | 1.59× | 4/5 | 5/5 |

[range47-a](range47-a.csv)

