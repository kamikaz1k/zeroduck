### neighbor-wide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 337.43 | 540.80 | 374.56 | 0.95× | 1.39× | 9/20 | 18/20 |
| Q13 phrase ranking | 302.90 | 522.65 | 316.48 | 1.02× | 1.64× | 11/20 | 16/20 |
| phrases8 | 30.98 | 42.64 | 30.19 | 1.02× | 1.41× | 11/20 | 19/20 |
| top8 | 38.71 | 57.73 | 43.71 | 0.97× | 1.24× | 9/20 | 18/20 |
| exact-Title-8 | 142.96 | 219.51 | 142.60 | 1.01× | 1.44× | 11/20 | 19/20 |
| exact-URL-8 | 136.89 | 175.83 | 126.86 | 0.99× | 1.41× | 9/20 | 17/20 |
| exact-Referer-8 | 139.79 | 178.21 | 140.49 | 1.04× | 1.41× | 12/20 | 16/20 |
| exact-MobilePhoneModel-8 | 1.65 | 6.98 | 1.69 | 1.00× | 3.94× | 10/20 | 20/20 |
| self-hot-exact | 10.08 | 22.51 | 11.01 | 0.96× | 1.98× | 8/20 | 20/20 |
| self-hot-group | 14.77 | 22.16 | 15.56 | 0.94× | 1.41× | 5/20 | 20/20 |
| self-many-exact | 36.16 | 48.58 | 41.11 | 1.00× | 1.18× | 10/20 | 15/20 |
| self-many-group | 59.34 | 61.17 | 62.10 | 0.95× | 1.04× | 7/20 | 12/20 |
| self-spread-exact | 9.58 | 20.39 | 10.51 | 0.92× | 1.84× | 3/20 | 19/20 |
| self-spread-group | 14.52 | 22.74 | 15.85 | 0.91× | 1.47× | 6/20 | 20/20 |
| self-dict-exact | 2.67 | 5.51 | 2.64 | 1.02× | 2.08× | 11/20 | 20/20 |
| self-dict-group | 4.38 | 6.47 | 4.28 | 1.01× | 1.51× | 10/20 | 20/20 |
| short-collisions-exact | 3.73 | 3.73 | 3.86 | 0.99× | 0.96× | 8/20 | 9/20 |
| short-variable-exact | 4.42 | 5.33 | 4.52 | 0.98× | 1.18× | 8/20 | 18/20 |
| short-be3-exact | 2.01 | 4.20 | 2.03 | 0.98× | 2.18× | 8/20 | 20/20 |
| short-digits-exact | 3.04 | 4.31 | 3.03 | 0.99× | 1.36× | 8/20 | 18/20 |
| large-4-exact | 68.81 | 54.86 | 68.11 | 0.97× | 0.77× | 8/20 | 5/20 |
| large-17-group | 481.07 | 257.63 | 484.41 | 0.99× | 0.49× | 8/20 | 3/20 |
| large-27-exact | 1056.97 | 449.62 | 1100.16 | 0.91× | 0.40× | 8/20 | 0/20 |
| report-Q14-8 | 52.18 | 84.94 | 49.14 | 1.00× | 1.70× | 10/20 | 18/20 |
| report-Q15-8 | 49.01 | 60.87 | 49.98 | 0.99× | 1.23× | 9/20 | 18/20 |
| Q37 URL ranking | 30.16 | 63.06 | 28.99 | 1.04× | 2.21× | 14/20 | 20/20 |
| Q38 Title ranking | 13.28 | 35.52 | 13.24 | 0.99× | 2.66× | 10/20 | 20/20 |
| equal-none-small-exact | 3.96 | 4.08 | 4.05 | 0.96× | 1.03× | 7/20 | 12/20 |
| equal-none-small-group | 5.46 | 4.78 | 5.35 | 0.97× | 0.85× | 8/20 | 2/20 |
| equal-none-border-exact | 4.30 | 5.33 | 4.43 | 0.96× | 1.20× | 7/20 | 14/20 |
| equal-none-border-group | 6.85 | 6.02 | 6.99 | 1.02× | 0.80× | 12/20 | 3/20 |
| equal-none-medium-exact | 5.06 | 6.28 | 5.13 | 0.98× | 1.22× | 8/20 | 15/20 |
| equal-none-medium-group | 7.34 | 6.86 | 7.51 | 0.99× | 0.92× | 9/20 | 4/20 |
| equal-none-longer-exact | 8.09 | 11.72 | 8.02 | 0.96× | 1.44× | 7/20 | 19/20 |
| equal-none-longer-group | 9.29 | 11.67 | 9.32 | 0.99× | 1.17× | 9/20 | 19/20 |
| equal-snappy-small-exact | 4.19 | 4.25 | 4.40 | 0.97× | 0.99× | 6/20 | 8/20 |
| equal-snappy-small-group | 5.60 | 4.87 | 5.76 | 0.94× | 0.84× | 8/20 | 4/20 |
| equal-snappy-border-exact | 5.80 | 6.15 | 5.20 | 1.02× | 1.13× | 11/20 | 15/20 |
| equal-snappy-border-group | 6.60 | 5.34 | 6.62 | 0.99× | 0.80× | 9/20 | 1/20 |
| equal-snappy-medium-exact | 5.73 | 6.05 | 5.14 | 1.08× | 1.16× | 12/20 | 17/20 |
| equal-snappy-medium-group | 7.39 | 6.72 | 7.42 | 0.98× | 0.92× | 6/20 | 5/20 |
| equal-snappy-longer-exact | 9.09 | 13.30 | 8.71 | 0.99× | 1.40× | 8/20 | 17/20 |
| equal-snappy-longer-group | 10.31 | 12.65 | 10.52 | 1.00× | 1.17× | 10/20 | 19/20 |

[neighbor48-a](neighbor48-a.csv)

