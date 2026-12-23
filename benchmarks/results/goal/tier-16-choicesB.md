### tier-16 versus slot-double and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | slot-double | DuckDB | Candidate | vs slot-double | vs DuckDB | Wins vs slot-double | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| short-collisions-exact | 3.70 | 4.04 | 4.03 | 0.91× | 1.00× | 1/10 | 5/10 |
| short-be7-group | 2.88 | 4.51 | 2.99 | 0.95× | 1.49× | 3/10 | 10/10 |
| exact-Referer-8 | 117.08 | 181.84 | 126.45 | 0.93× | 1.41× | 4/10 | 10/10 |
| exact-URL-8 | 124.34 | 201.32 | 137.90 | 0.92× | 1.42× | 4/10 | 9/10 |
| exact-Title-8 | 170.55 | 207.71 | 138.97 | 1.27× | 1.44× | 8/10 | 9/10 |
| many-dense-SNAPPY-group | 90.27 | 69.66 | 97.02 | 0.93× | 0.55× | 2/10 | 1/10 |
| self-many-exact | 32.37 | 42.66 | 33.38 | 0.97× | 1.25× | 3/10 | 9/10 |
| self-hot-group | 15.80 | 28.66 | 15.04 | 1.06× | 1.98× | 7/10 | 10/10 |
| self-many-group | 59.64 | 52.82 | 53.62 | 1.02× | 0.96× | 6/10 | 3/10 |
| self-spread-group | 15.25 | 22.14 | 15.19 | 1.01× | 1.46× | 6/10 | 9/10 |
| report-Q15-8 | 60.97 | 76.96 | 66.03 | 0.87× | 1.28× | 2/10 | 6/10 |
| report-Q14-8 | 59.55 | 95.36 | 52.34 | 1.15× | 1.79× | 7/10 | 10/10 |
| top8 | 33.81 | 43.69 | 35.78 | 0.94× | 1.26× | 3/10 | 9/10 |
| phrases8 | 29.56 | 38.73 | 29.29 | 1.01× | 1.32× | 6/10 | 9/10 |
| Q38 Title ranking | 12.68 | 34.96 | 13.17 | 0.96× | 2.67× | 0/10 | 10/10 |
| Q37 URL ranking | 27.95 | 58.92 | 28.26 | 0.99× | 2.11× | 4/10 | 10/10 |
| report-Q15-100 | 476.64 | 702.72 | 444.84 | 1.03× | 1.41× | 7/10 | 9/10 |
| report-Q14-100 | 468.36 | 1352.44 | 479.25 | 0.92× | 2.29× | 4/10 | 10/10 |
| Q13 phrase ranking | 322.15 | 524.40 | 279.65 | 1.13× | 1.77× | 7/10 | 10/10 |
| Q6 distinct phrases | 294.05 | 425.59 | 296.00 | 1.02× | 1.52× | 5/10 | 8/10 |

[tier46-b](tier46-b.csv)

