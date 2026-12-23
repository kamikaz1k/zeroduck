### tier-4 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 294.05 | 451.49 | 289.73 | 1.01× | 1.49× | 11/20 | 17/20 |
| Q13 phrase ranking | 335.60 | 554.74 | 297.52 | 1.07× | 1.68× | 12/20 | 17/20 |
| report-Q14-100 | 457.41 | 1413.05 | 569.61 | 0.82× | 2.01× | 4/20 | 20/20 |
| report-Q15-100 | 493.22 | 775.94 | 521.71 | 0.96× | 1.43× | 8/20 | 16/20 |
| Q37 URL ranking | 27.95 | 58.38 | 27.96 | 0.99× | 2.08× | 8/20 | 20/20 |
| Q38 Title ranking | 12.76 | 34.83 | 13.75 | 0.94× | 2.49× | 3/20 | 20/20 |
| phrases8 | 30.78 | 41.97 | 30.23 | 0.99× | 1.34× | 9/20 | 20/20 |
| top8 | 33.99 | 42.50 | 34.69 | 1.00× | 1.25× | 10/20 | 18/20 |
| report-Q14-8 | 55.61 | 88.61 | 54.78 | 1.01× | 1.61× | 11/20 | 18/20 |
| report-Q15-8 | 63.62 | 72.36 | 57.71 | 1.02× | 1.31× | 11/20 | 19/20 |
| self-spread-group | 14.61 | 20.93 | 14.57 | 1.01× | 1.43× | 12/20 | 20/20 |
| self-many-group | 56.69 | 54.39 | 59.37 | 0.96× | 0.99× | 7/20 | 9/20 |
| self-hot-group | 15.32 | 23.29 | 15.37 | 0.97× | 1.50× | 7/20 | 20/20 |
| self-many-exact | 33.57 | 42.75 | 33.37 | 1.03× | 1.22× | 11/20 | 19/20 |
| many-dense-SNAPPY-group | 90.27 | 62.66 | 92.49 | 0.98× | 0.59× | 9/20 | 1/20 |
| exact-Title-8 | 151.26 | 196.38 | 146.71 | 1.04× | 1.37× | 12/20 | 20/20 |
| exact-URL-8 | 124.74 | 201.32 | 128.62 | 0.98× | 1.53× | 10/20 | 19/20 |
| exact-Referer-8 | 127.61 | 189.05 | 125.38 | 0.97× | 1.45× | 8/20 | 16/20 |
| short-be7-group | 3.17 | 5.42 | 3.26 | 1.00× | 1.52× | 9/20 | 18/20 |
| short-collisions-exact | 3.90 | 4.44 | 4.18 | 0.91× | 1.03× | 2/20 | 13/20 |

[tier46-a](tier46-a.csv) · [tier46-b](tier46-b.csv)

