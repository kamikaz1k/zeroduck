### tier-16 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 294.05 | 451.49 | 278.65 | 1.06× | 1.60× | 13/20 | 17/20 |
| Q13 phrase ranking | 335.60 | 554.74 | 293.73 | 1.13× | 1.77× | 13/20 | 19/20 |
| report-Q14-100 | 457.41 | 1413.05 | 545.81 | 0.85× | 2.20× | 6/20 | 20/20 |
| report-Q15-100 | 493.22 | 775.94 | 509.16 | 1.02× | 1.41× | 11/20 | 18/20 |
| Q37 URL ranking | 27.95 | 58.38 | 28.58 | 0.98× | 2.07× | 7/20 | 18/20 |
| Q38 Title ranking | 12.76 | 34.83 | 13.14 | 0.98× | 2.57× | 6/20 | 20/20 |
| phrases8 | 30.78 | 41.97 | 29.74 | 1.02× | 1.34× | 12/20 | 19/20 |
| top8 | 33.99 | 42.50 | 35.45 | 0.95× | 1.18× | 5/20 | 17/20 |
| report-Q14-8 | 55.61 | 88.61 | 52.05 | 1.04× | 1.73× | 11/20 | 19/20 |
| report-Q15-8 | 63.62 | 72.36 | 57.40 | 0.99× | 1.24× | 10/20 | 15/20 |
| self-spread-group | 14.61 | 20.93 | 14.93 | 1.02× | 1.46× | 13/20 | 19/20 |
| self-many-group | 56.69 | 54.39 | 54.20 | 1.01× | 0.96× | 11/20 | 7/20 |
| self-hot-group | 15.32 | 23.29 | 14.99 | 1.03× | 1.56× | 12/20 | 20/20 |
| self-many-exact | 33.57 | 42.75 | 33.08 | 1.00× | 1.26× | 10/20 | 18/20 |
| many-dense-SNAPPY-group | 90.27 | 62.66 | 92.91 | 0.99× | 0.58× | 7/20 | 1/20 |
| exact-Title-8 | 151.26 | 196.38 | 137.85 | 1.04× | 1.39× | 12/20 | 18/20 |
| exact-URL-8 | 124.74 | 201.32 | 143.03 | 0.85× | 1.42× | 6/20 | 16/20 |
| exact-Referer-8 | 127.61 | 189.05 | 132.42 | 0.93× | 1.44× | 6/20 | 18/20 |
| short-be7-group | 3.17 | 5.42 | 3.29 | 0.96× | 1.51× | 9/20 | 20/20 |
| short-collisions-exact | 3.90 | 4.44 | 4.33 | 0.91× | 1.01× | 4/20 | 11/20 |

[tier46-a](tier46-a.csv) · [tier46-b](tier46-b.csv)

