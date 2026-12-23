### tier-16 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 294.45 | 465.06 | 260.64 | 1.09× | 1.62× | 8/10 | 9/10 |
| Q13 phrase ranking | 347.98 | 599.33 | 309.45 | 1.18× | 1.77× | 6/10 | 9/10 |
| report-Q14-100 | 453.56 | 1515.88 | 600.98 | 0.79× | 2.20× | 2/10 | 10/10 |
| report-Q15-100 | 505.10 | 865.97 | 541.98 | 0.89× | 1.49× | 4/10 | 9/10 |
| Q37 URL ranking | 27.96 | 57.96 | 28.58 | 0.98× | 2.05× | 3/10 | 8/10 |
| Q38 Title ranking | 13.29 | 33.71 | 13.08 | 1.02× | 2.55× | 6/10 | 10/10 |
| phrases8 | 35.38 | 48.41 | 35.31 | 1.04× | 1.37× | 6/10 | 10/10 |
| top8 | 34.41 | 41.33 | 35.35 | 0.95× | 1.12× | 2/10 | 8/10 |
| report-Q14-8 | 53.62 | 83.87 | 51.52 | 0.98× | 1.64× | 4/10 | 9/10 |
| report-Q15-8 | 65.08 | 71.83 | 54.82 | 1.09× | 1.24× | 8/10 | 9/10 |
| self-spread-group | 13.62 | 20.02 | 13.49 | 1.04× | 1.44× | 7/10 | 10/10 |
| self-many-group | 53.54 | 57.02 | 56.54 | 0.97× | 0.96× | 5/10 | 4/10 |
| self-hot-group | 14.48 | 21.87 | 14.33 | 1.01× | 1.53× | 5/10 | 10/10 |
| self-many-exact | 35.21 | 42.75 | 33.08 | 1.06× | 1.28× | 7/10 | 9/10 |
| many-dense-SNAPPY-group | 91.22 | 56.16 | 90.09 | 1.00× | 0.59× | 5/10 | 0/10 |
| exact-Title-8 | 133.60 | 185.97 | 137.85 | 0.96× | 1.35× | 4/10 | 9/10 |
| exact-URL-8 | 126.28 | 206.72 | 146.00 | 0.79× | 1.44× | 2/10 | 7/10 |
| exact-Referer-8 | 138.71 | 238.43 | 156.25 | 0.93× | 1.47× | 2/10 | 8/10 |
| short-be7-group | 4.00 | 6.56 | 4.01 | 1.03× | 1.55× | 6/10 | 10/10 |
| short-collisions-exact | 4.24 | 5.00 | 4.52 | 0.88× | 1.08× | 3/10 | 6/10 |

[tier46-a](tier46-a.csv)

