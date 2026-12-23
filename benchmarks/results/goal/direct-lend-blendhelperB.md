### direct-lend versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| pairs-taxi | 176.30 | 101.83 | 178.23 | 0.97× | 0.59× | 9/20 | 1/20 |
| pairs-shuffled | 23.90 | 32.23 | 22.35 | 1.01× | 1.36× | 11/20 | 17/20 |
| large-17-exact | 372.37 | 197.04 | 334.82 | 1.10× | 0.56× | 17/20 | 0/20 |
| large-4-exact | 54.62 | 40.03 | 51.08 | 1.02× | 0.79× | 12/20 | 2/20 |
| equal-snappy-longer-exact | 7.44 | 10.94 | 7.86 | 0.97× | 1.38× | 8/20 | 20/20 |
| equal-none-border-exact | 4.12 | 5.03 | 4.22 | 0.98× | 1.16× | 9/20 | 19/20 |
| short-collisions-exact | 2.55 | 3.18 | 2.52 | 1.01× | 1.21× | 12/20 | 18/20 |
| short-variable-exact | 4.03 | 4.39 | 3.93 | 1.03× | 1.14× | 13/20 | 17/20 |
| self-dict-exact | 2.21 | 5.01 | 2.55 | 0.94× | 2.15× | 4/20 | 20/20 |
| self-spread-exact | 9.97 | 20.39 | 10.36 | 0.94× | 1.93× | 8/20 | 20/20 |
| self-hot-exact | 10.05 | 20.44 | 11.12 | 0.91× | 1.96× | 6/20 | 19/20 |
| self-many-exact | 33.01 | 42.30 | 33.71 | 0.97× | 1.23× | 9/20 | 18/20 |
| exact-SearchPhrase-8 | 29.06 | 37.95 | 25.83 | 1.15× | 1.42× | 18/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.32 | 5.32 | 1.28 | 0.99× | 4.05× | 8/20 | 20/20 |
| exact-Referer-8 | 113.05 | 161.57 | 117.55 | 1.01× | 1.35× | 11/20 | 17/20 |
| exact-Title-8 | 122.89 | 173.74 | 111.56 | 1.06× | 1.50× | 16/20 | 19/20 |
| exact-URL-8 | 117.67 | 173.24 | 107.45 | 1.07× | 1.50× | 15/20 | 20/20 |
| phrases8 | 29.56 | 38.84 | 26.19 | 1.17× | 1.48× | 15/20 | 19/20 |
| Q38 Title ranking | 15.84 | 40.18 | 16.50 | 0.99× | 2.55× | 10/20 | 20/20 |
| Q37 URL ranking | 30.43 | 60.15 | 28.78 | 1.04× | 2.08× | 12/20 | 20/20 |
| Q13 phrase ranking | 270.97 | 476.63 | 268.50 | 1.09× | 1.69× | 13/20 | 19/20 |
| Q5 distinct users | 119.44 | 341.47 | 122.73 | 1.00× | 2.82× | 11/20 | 19/20 |
| report-Q15-100 | 399.29 | 600.57 | 344.62 | 1.13× | 1.71× | 15/20 | 20/20 |
| report-Q14-100 | 435.13 | 920.48 | 382.65 | 1.14× | 2.39× | 13/20 | 20/20 |
| report-Q11-100 | 53.98 | 129.94 | 54.37 | 1.02× | 2.44× | 12/20 | 20/20 |
| report-Q9-100 | 221.62 | 429.19 | 206.21 | 1.06× | 2.12× | 15/20 | 20/20 |
| Q6 distinct phrases | 280.81 | 420.53 | 275.67 | 1.06× | 1.62× | 11/20 | 19/20 |

[blendhelper48-b](blendhelper48-b.csv)

