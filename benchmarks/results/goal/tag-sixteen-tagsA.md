### tag-sixteen versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-8-exact | 263.70 | 82.64 | 118.23 | 1.91× | 0.66× | 6/6 | 1/6 |
| large-17-group | 820.08 | 292.40 | 493.82 | 1.58× | 0.49× | 6/6 | 0/6 |
| large-24-exact | 1254.47 | 306.78 | 904.43 | 1.50× | 0.33× | 6/6 | 0/6 |
| Q6 distinct phrases | 241.43 | 394.94 | 257.68 | 0.89× | 1.37× | 1/6 | 5/6 |
| Q13 phrase ranking | 253.04 | 390.89 | 242.06 | 1.07× | 1.61× | 5/6 | 6/6 |
| report-Q14-100 | 426.37 | 940.96 | 428.89 | 1.00× | 2.28× | 3/6 | 6/6 |
| report-Q15-100 | 415.64 | 769.05 | 506.40 | 0.82× | 1.43× | 1/6 | 6/6 |
| Q37 URL ranking | 28.91 | 55.38 | 27.70 | 1.03× | 2.04× | 3/6 | 6/6 |
| Q38 Title ranking | 15.41 | 42.08 | 15.35 | 0.95× | 2.70× | 2/6 | 6/6 |
| phrases8 | 28.63 | 36.14 | 28.30 | 1.00× | 1.28× | 4/6 | 6/6 |
| top8 | 32.88 | 41.14 | 34.79 | 0.96× | 1.21× | 2/6 | 5/6 |
| report-Q14-8 | 53.57 | 105.19 | 50.83 | 1.09× | 1.73× | 4/6 | 6/6 |
| report-Q15-8 | 56.94 | 66.34 | 54.43 | 1.02× | 1.11× | 3/6 | 5/6 |
| self-spread-group | 12.57 | 19.75 | 12.38 | 1.00× | 1.59× | 3/6 | 6/6 |
| self-many-group | 47.66 | 41.91 | 44.00 | 1.08× | 0.93× | 6/6 | 0/6 |
| self-hot-group | 15.11 | 22.25 | 14.21 | 1.02× | 1.54× | 3/6 | 6/6 |
| self-many-exact | 30.85 | 36.64 | 29.64 | 1.07× | 1.29× | 4/6 | 6/6 |
| many-dense-SNAPPY-group | 82.88 | 47.27 | 74.81 | 1.05× | 0.63× | 3/6 | 0/6 |
| exact-Title-8 | 123.75 | 169.12 | 122.26 | 1.02× | 1.37× | 4/6 | 6/6 |
| exact-URL-8 | 119.81 | 150.85 | 108.87 | 1.09× | 1.35× | 5/6 | 6/6 |
| exact-Referer-8 | 139.89 | 180.91 | 126.97 | 1.05× | 1.33× | 5/6 | 5/6 |
| short-be7-group | 3.43 | 4.76 | 2.98 | 1.16× | 1.68× | 5/6 | 6/6 |
| short-collisions-exact | 3.46 | 3.70 | 3.57 | 0.96× | 1.08× | 2/6 | 5/6 |

[tag47-a](tag47-a.csv)

