### tier-32 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 294.05 | 451.49 | 270.44 | 1.06× | 1.59× | 11/20 | 19/20 |
| Q13 phrase ranking | 335.60 | 554.74 | 319.28 | 1.14× | 1.71× | 11/20 | 19/20 |
| report-Q14-100 | 457.41 | 1413.05 | 521.30 | 0.87× | 2.37× | 6/20 | 19/20 |
| report-Q15-100 | 493.22 | 775.94 | 487.28 | 1.01× | 1.42× | 10/20 | 18/20 |
| Q37 URL ranking | 27.95 | 58.38 | 28.46 | 0.98× | 2.07× | 7/20 | 18/20 |
| Q38 Title ranking | 12.76 | 34.83 | 13.16 | 0.96× | 2.59× | 7/20 | 20/20 |
| phrases8 | 30.78 | 41.97 | 30.65 | 0.98× | 1.31× | 8/20 | 19/20 |
| top8 | 33.99 | 42.50 | 34.61 | 0.99× | 1.26× | 10/20 | 18/20 |
| report-Q14-8 | 55.61 | 88.61 | 53.82 | 0.98× | 1.59× | 9/20 | 18/20 |
| report-Q15-8 | 63.62 | 72.36 | 68.08 | 0.97× | 1.16× | 9/20 | 15/20 |
| self-spread-group | 14.61 | 20.93 | 14.16 | 1.02× | 1.48× | 13/20 | 20/20 |
| self-many-group | 56.69 | 54.39 | 54.84 | 1.01× | 0.93× | 11/20 | 7/20 |
| self-hot-group | 15.32 | 23.29 | 15.36 | 0.97× | 1.53× | 8/20 | 20/20 |
| self-many-exact | 33.57 | 42.75 | 34.28 | 0.99× | 1.23× | 9/20 | 19/20 |
| many-dense-SNAPPY-group | 90.27 | 62.66 | 95.01 | 0.92× | 0.54× | 6/20 | 2/20 |
| exact-Title-8 | 151.26 | 196.38 | 138.02 | 1.03× | 1.43× | 12/20 | 19/20 |
| exact-URL-8 | 124.74 | 201.32 | 125.88 | 0.94× | 1.46× | 7/20 | 17/20 |
| exact-Referer-8 | 127.61 | 189.05 | 147.80 | 0.83× | 1.31× | 4/20 | 17/20 |
| short-be7-group | 3.17 | 5.42 | 3.47 | 0.97× | 1.49× | 7/20 | 18/20 |
| short-collisions-exact | 3.90 | 4.44 | 4.19 | 0.90× | 1.00× | 2/20 | 11/20 |

[tier46-a](tier46-a.csv) · [tier46-b](tier46-b.csv)

