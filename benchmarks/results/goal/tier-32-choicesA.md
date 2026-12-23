### tier-32 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 294.45 | 465.06 | 265.67 | 1.08× | 1.64× | 6/10 | 10/10 |
| Q13 phrase ranking | 347.98 | 599.33 | 330.38 | 1.06× | 1.71× | 5/10 | 9/10 |
| report-Q14-100 | 453.56 | 1515.88 | 498.11 | 0.89× | 2.37× | 3/10 | 10/10 |
| report-Q15-100 | 505.10 | 865.97 | 487.28 | 0.96× | 1.55× | 4/10 | 9/10 |
| Q37 URL ranking | 27.96 | 57.96 | 28.82 | 0.97× | 1.97× | 3/10 | 8/10 |
| Q38 Title ranking | 13.29 | 33.71 | 12.92 | 1.02× | 2.57× | 6/10 | 10/10 |
| phrases8 | 35.38 | 48.41 | 34.24 | 1.01× | 1.28× | 5/10 | 10/10 |
| top8 | 34.41 | 41.33 | 34.92 | 1.01× | 1.24× | 6/10 | 9/10 |
| report-Q14-8 | 53.62 | 83.87 | 51.31 | 0.96× | 1.59× | 4/10 | 9/10 |
| report-Q15-8 | 65.08 | 71.83 | 59.62 | 1.04× | 1.16× | 6/10 | 9/10 |
| self-spread-group | 13.62 | 20.02 | 13.31 | 1.04× | 1.45× | 7/10 | 10/10 |
| self-many-group | 53.54 | 57.02 | 55.15 | 0.98× | 0.92× | 5/10 | 3/10 |
| self-hot-group | 14.48 | 21.87 | 15.44 | 0.96× | 1.40× | 3/10 | 10/10 |
| self-many-exact | 35.21 | 42.75 | 34.36 | 1.00× | 1.20× | 5/10 | 9/10 |
| many-dense-SNAPPY-group | 91.22 | 56.16 | 92.69 | 0.99× | 0.54× | 4/10 | 1/10 |
| exact-Title-8 | 133.60 | 185.97 | 134.32 | 1.02× | 1.33× | 6/10 | 9/10 |
| exact-URL-8 | 126.28 | 206.72 | 122.51 | 0.93× | 1.50× | 2/10 | 8/10 |
| exact-Referer-8 | 138.71 | 238.43 | 162.65 | 0.86× | 1.29× | 3/10 | 8/10 |
| short-be7-group | 4.00 | 6.56 | 3.97 | 1.00× | 1.50× | 5/10 | 8/10 |
| short-collisions-exact | 4.24 | 5.00 | 4.70 | 0.85× | 0.98× | 2/10 | 5/10 |

[tier46-a](tier46-a.csv)

