### tier-4 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 294.45 | 465.06 | 287.73 | 1.01× | 1.56× | 5/10 | 8/10 |
| Q13 phrase ranking | 347.98 | 599.33 | 296.24 | 1.07× | 1.68× | 7/10 | 9/10 |
| report-Q14-100 | 453.56 | 1515.88 | 690.23 | 0.69× | 1.82× | 2/10 | 10/10 |
| report-Q15-100 | 505.10 | 865.97 | 608.56 | 0.93× | 1.33× | 4/10 | 7/10 |
| Q37 URL ranking | 27.96 | 57.96 | 27.91 | 1.00× | 2.04× | 5/10 | 10/10 |
| Q38 Title ranking | 13.29 | 33.71 | 13.96 | 0.93× | 2.39× | 2/10 | 10/10 |
| phrases8 | 35.38 | 48.41 | 33.45 | 1.00× | 1.43× | 5/10 | 10/10 |
| top8 | 34.41 | 41.33 | 34.50 | 1.01× | 1.22× | 6/10 | 9/10 |
| report-Q14-8 | 53.62 | 83.87 | 52.93 | 1.01× | 1.55× | 6/10 | 9/10 |
| report-Q15-8 | 65.08 | 71.83 | 55.00 | 1.12× | 1.25× | 6/10 | 10/10 |
| self-spread-group | 13.62 | 20.02 | 13.58 | 1.01× | 1.42× | 7/10 | 10/10 |
| self-many-group | 53.54 | 57.02 | 56.81 | 0.96× | 1.04× | 4/10 | 6/10 |
| self-hot-group | 14.48 | 21.87 | 14.76 | 1.01× | 1.50× | 5/10 | 10/10 |
| self-many-exact | 35.21 | 42.75 | 33.13 | 1.05× | 1.21× | 8/10 | 10/10 |
| many-dense-SNAPPY-group | 91.22 | 56.16 | 89.74 | 1.00× | 0.59× | 5/10 | 0/10 |
| exact-Title-8 | 133.60 | 185.97 | 142.05 | 1.03× | 1.37× | 5/10 | 10/10 |
| exact-URL-8 | 126.28 | 206.72 | 129.92 | 0.88× | 1.48× | 4/10 | 9/10 |
| exact-Referer-8 | 138.71 | 238.43 | 182.56 | 0.91× | 1.45× | 4/10 | 7/10 |
| short-be7-group | 4.00 | 6.56 | 4.07 | 1.02× | 1.52× | 6/10 | 8/10 |
| short-collisions-exact | 4.24 | 5.00 | 4.47 | 0.84× | 1.08× | 1/10 | 7/10 |

[tier46-a](tier46-a.csv)

