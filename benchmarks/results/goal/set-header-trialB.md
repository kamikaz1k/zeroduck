### set-header versus span-int and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | span-int | DuckDB | Candidate | vs span-int | vs DuckDB | Wins vs span-int | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| report-Q15-8 | 51.90 | 58.35 | 51.55 | 1.01× | 1.09× | 5/8 | 6/8 |
| report-Q14-8 | 52.44 | 73.21 | 49.11 | 1.00× | 1.48× | 4/8 | 7/8 |
| Q38 Title ranking | 12.48 | 32.97 | 12.81 | 0.99× | 2.63× | 4/8 | 8/8 |
| Q37 URL ranking | 28.19 | 60.46 | 30.82 | 0.94× | 2.03× | 1/8 | 8/8 |
| top8 | 32.36 | 40.60 | 32.39 | 1.01× | 1.22× | 5/8 | 8/8 |
| Q13 phrase ranking | 264.64 | 383.49 | 268.26 | 1.02× | 1.47× | 5/8 | 8/8 |
| short-collisions-exact | 2.59 | 3.27 | 2.57 | 1.02× | 1.19× | 6/8 | 7/8 |
| short-be7-exact | 1.61 | 3.69 | 1.61 | 1.00× | 2.26× | 4/8 | 8/8 |
| short-le3-exact | 1.61 | 3.73 | 1.61 | 1.00× | 2.17× | 4/8 | 8/8 |
| self-hot-exact | 10.03 | 20.83 | 11.10 | 1.00× | 1.96× | 4/8 | 8/8 |
| self-dict-exact | 2.66 | 5.22 | 2.59 | 1.03× | 2.05× | 5/8 | 8/8 |
| self-spread-exact | 8.57 | 18.27 | 8.91 | 0.96× | 2.11× | 1/8 | 8/8 |
| self-many-exact | 29.16 | 36.87 | 29.27 | 1.00× | 1.23× | 3/8 | 8/8 |
| exact-MobilePhoneModel-8 | 1.30 | 5.48 | 1.36 | 0.99× | 4.00× | 3/8 | 8/8 |
| exact-Referer-8 | 124.72 | 154.33 | 137.82 | 0.94× | 1.11× | 3/8 | 7/8 |
| exact-URL-8 | 115.00 | 136.64 | 120.40 | 0.97× | 1.16× | 3/8 | 6/8 |
| exact-Title-8 | 123.50 | 174.25 | 118.51 | 1.06× | 1.39× | 5/8 | 8/8 |
| phrases8 | 30.97 | 38.27 | 28.30 | 1.03× | 1.28× | 5/8 | 6/8 |
| Q6 distinct phrases | 243.85 | 375.35 | 232.03 | 1.04× | 1.58× | 7/8 | 8/8 |

[header46-b](header46-b.csv)

