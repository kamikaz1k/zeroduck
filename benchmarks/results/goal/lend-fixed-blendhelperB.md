### lend-fixed versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 176.30 | 101.83 | 178.05 | 0.96× | 0.57× | 9/20 | 1/20 |
| pairs-shuffled | 23.90 | 32.23 | 23.66 | 0.99× | 1.35× | 9/20 | 19/20 |
| large-17-exact | 372.37 | 197.04 | 388.44 | 0.96× | 0.48× | 8/20 | 0/20 |
| large-4-exact | 54.62 | 40.03 | 50.72 | 1.00× | 0.79× | 10/20 | 3/20 |
| equal-snappy-longer-exact | 7.44 | 10.94 | 7.40 | 1.01× | 1.42× | 12/20 | 20/20 |
| equal-none-border-exact | 4.12 | 5.03 | 4.14 | 1.02× | 1.22× | 11/20 | 17/20 |
| short-collisions-exact | 2.55 | 3.18 | 2.50 | 1.03× | 1.22× | 11/20 | 18/20 |
| short-variable-exact | 4.03 | 4.39 | 3.86 | 1.02× | 1.12× | 11/20 | 18/20 |
| self-dict-exact | 2.21 | 5.01 | 2.18 | 1.02× | 2.24× | 11/20 | 20/20 |
| self-spread-exact | 9.97 | 20.39 | 9.32 | 1.04× | 2.09× | 12/20 | 20/20 |
| self-hot-exact | 10.05 | 20.44 | 9.46 | 1.00× | 2.07× | 10/20 | 20/20 |
| self-many-exact | 33.01 | 42.30 | 32.18 | 1.03× | 1.27× | 11/20 | 18/20 |
| exact-SearchPhrase-8 | 29.06 | 37.95 | 25.04 | 1.19× | 1.51× | 19/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.32 | 5.32 | 1.25 | 1.06× | 4.31× | 15/20 | 20/20 |
| exact-Referer-8 | 113.05 | 161.57 | 102.60 | 1.09× | 1.52× | 13/20 | 20/20 |
| exact-Title-8 | 122.89 | 173.74 | 110.14 | 1.11× | 1.55× | 18/20 | 20/20 |
| exact-URL-8 | 117.67 | 173.24 | 110.11 | 1.07× | 1.50× | 13/20 | 17/20 |
| phrases8 | 29.56 | 38.84 | 26.24 | 1.17× | 1.50× | 17/20 | 20/20 |
| Q38 Title ranking | 15.84 | 40.18 | 15.46 | 1.02× | 2.68× | 11/20 | 20/20 |
| Q37 URL ranking | 30.43 | 60.15 | 30.71 | 0.97× | 1.99× | 8/20 | 20/20 |
| Q13 phrase ranking | 270.97 | 476.63 | 324.63 | 0.96× | 1.45× | 9/20 | 19/20 |
| Q5 distinct users | 119.44 | 341.47 | 120.93 | 1.02× | 2.72× | 12/20 | 19/20 |
| report-Q15-100 | 399.29 | 600.57 | 388.75 | 0.99× | 1.54× | 9/20 | 19/20 |
| report-Q14-100 | 435.13 | 920.48 | 438.49 | 0.99× | 2.12× | 8/20 | 20/20 |
| report-Q11-100 | 53.98 | 129.94 | 55.50 | 1.00× | 2.52× | 11/20 | 20/20 |
| report-Q9-100 | 221.62 | 429.19 | 214.11 | 1.01× | 1.92× | 11/20 | 20/20 |
| Q6 distinct phrases | 280.81 | 420.53 | 262.18 | 1.08× | 1.58× | 14/20 | 18/20 |

[blendhelper48-b](blendhelper48-b.csv)

