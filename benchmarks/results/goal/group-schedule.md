### rowgroups versus v36 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v36 | DuckDB | Candidate | vs v36 | vs DuckDB | Wins vs v36 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users1 | 14.77 | 7.93 | 13.88 | 1.08× | 0.60× | 4/8 | 0/8 |
| users4 | 22.62 | 18.12 | 18.29 | 1.24× | 1.00× | 8/8 | 5/8 |
| users8 | 29.60 | 24.13 | 22.94 | 1.32× | 1.05× | 8/8 | 6/8 |
| phrases8 | 55.04 | 38.01 | 33.72 | 1.72× | 1.09× | 7/8 | 7/8 |
| top8 | 58.91 | 39.85 | 34.66 | 1.67× | 1.14× | 8/8 | 8/8 |
| users16 | 77.89 | 41.23 | 69.00 | 1.06× | 0.60× | 7/8 | 0/8 |
| Q5 distinct users | 197.33 | 318.47 | 221.71 | 0.91× | 1.32× | 2/8 | 6/8 |
| Q6 distinct phrases | 402.97 | 443.81 | 362.97 | 0.99× | 1.16× | 4/8 | 6/8 |
| Q13 phrase ranking | 360.89 | 440.24 | 362.36 | 0.91× | 1.08× | 3/8 | 7/8 |

[group-schedule](group-schedule.csv)

