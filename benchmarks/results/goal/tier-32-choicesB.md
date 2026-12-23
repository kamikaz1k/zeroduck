### tier-32 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.70 | 4.04 | 4.00 | 0.94× | 1.00× | 0/10 | 6/10 |
| short-be7-group | 2.88 | 4.51 | 3.08 | 0.93× | 1.47× | 2/10 | 10/10 |
| exact-Referer-8 | 117.08 | 181.84 | 147.12 | 0.82× | 1.32× | 1/10 | 9/10 |
| exact-URL-8 | 124.34 | 201.32 | 139.38 | 1.00× | 1.38× | 5/10 | 9/10 |
| exact-Title-8 | 170.55 | 207.71 | 152.50 | 1.07× | 1.47× | 6/10 | 10/10 |
| many-dense-SNAPPY-group | 90.27 | 69.66 | 106.64 | 0.87× | 0.53× | 2/10 | 1/10 |
| self-many-exact | 32.37 | 42.66 | 33.92 | 0.98× | 1.23× | 4/10 | 10/10 |
| self-hot-group | 15.80 | 28.66 | 15.36 | 1.01× | 2.00× | 5/10 | 10/10 |
| self-many-group | 59.64 | 52.82 | 54.74 | 1.07× | 0.94× | 6/10 | 4/10 |
| self-spread-group | 15.25 | 22.14 | 14.92 | 1.00× | 1.49× | 6/10 | 10/10 |
| report-Q15-8 | 60.97 | 76.96 | 68.71 | 0.84× | 1.16× | 3/10 | 6/10 |
| report-Q14-8 | 59.55 | 95.36 | 59.10 | 1.02× | 1.68× | 5/10 | 9/10 |
| top8 | 33.81 | 43.69 | 34.45 | 0.97× | 1.27× | 4/10 | 9/10 |
| phrases8 | 29.56 | 38.73 | 30.23 | 0.98× | 1.31× | 3/10 | 9/10 |
| Q38 Title ranking | 12.68 | 34.96 | 13.70 | 0.94× | 2.60× | 1/10 | 10/10 |
| Q37 URL ranking | 27.95 | 58.92 | 28.46 | 0.99× | 2.08× | 4/10 | 10/10 |
| report-Q15-100 | 476.64 | 702.72 | 530.18 | 1.06× | 1.34× | 6/10 | 9/10 |
| report-Q14-100 | 468.36 | 1352.44 | 568.48 | 0.86× | 2.31× | 3/10 | 9/10 |
| Q13 phrase ranking | 322.15 | 524.40 | 299.19 | 1.16× | 1.70× | 6/10 | 10/10 |
| Q6 distinct phrases | 294.05 | 425.59 | 296.57 | 1.05× | 1.56× | 5/10 | 9/10 |

[tier46-b](tier46-b.csv)

