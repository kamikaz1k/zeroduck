### tier-4 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.70 | 4.04 | 4.06 | 0.92× | 1.03× | 1/10 | 6/10 |
| short-be7-group | 2.88 | 4.51 | 2.92 | 0.98× | 1.52× | 3/10 | 10/10 |
| exact-Referer-8 | 117.08 | 181.84 | 121.54 | 0.98× | 1.47× | 4/10 | 9/10 |
| exact-URL-8 | 124.34 | 201.32 | 126.95 | 1.02× | 1.55× | 6/10 | 10/10 |
| exact-Title-8 | 170.55 | 207.71 | 155.95 | 1.11× | 1.38× | 7/10 | 10/10 |
| many-dense-SNAPPY-group | 90.27 | 69.66 | 97.41 | 0.93× | 0.56× | 4/10 | 1/10 |
| self-many-exact | 32.37 | 42.66 | 33.38 | 0.97× | 1.24× | 3/10 | 9/10 |
| self-hot-group | 15.80 | 28.66 | 15.58 | 0.94× | 1.64× | 2/10 | 10/10 |
| self-many-group | 59.64 | 52.82 | 63.04 | 0.96× | 0.93× | 3/10 | 3/10 |
| self-spread-group | 15.25 | 22.14 | 15.04 | 1.01× | 1.49× | 5/10 | 10/10 |
| report-Q15-8 | 60.97 | 76.96 | 59.90 | 0.98× | 1.39× | 5/10 | 9/10 |
| report-Q14-8 | 59.55 | 95.36 | 58.37 | 0.98× | 1.67× | 5/10 | 9/10 |
| top8 | 33.81 | 43.69 | 34.97 | 0.99× | 1.30× | 4/10 | 9/10 |
| phrases8 | 29.56 | 38.73 | 29.77 | 0.99× | 1.32× | 4/10 | 10/10 |
| Q38 Title ranking | 12.68 | 34.96 | 13.29 | 0.95× | 2.60× | 1/10 | 10/10 |
| Q37 URL ranking | 27.95 | 58.92 | 28.17 | 0.99× | 2.10× | 3/10 | 10/10 |
| report-Q15-100 | 476.64 | 702.72 | 488.33 | 0.97× | 1.45× | 4/10 | 9/10 |
| report-Q14-100 | 468.36 | 1352.44 | 505.64 | 0.89× | 2.19× | 2/10 | 10/10 |
| Q13 phrase ranking | 322.15 | 524.40 | 324.97 | 1.05× | 1.66× | 5/10 | 8/10 |
| Q6 distinct phrases | 294.05 | 425.59 | 289.73 | 1.01× | 1.42× | 6/10 | 9/10 |

[tier46-b](tier46-b.csv)

