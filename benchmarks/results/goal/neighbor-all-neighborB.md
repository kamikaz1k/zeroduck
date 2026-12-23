### neighbor-all versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| equal-snappy-longer-group | 10.25 | 11.49 | 10.42 | 0.98× | 1.10× | 8/20 | 19/20 |
| equal-snappy-longer-exact | 8.00 | 11.11 | 8.31 | 0.92× | 1.34× | 8/20 | 19/20 |
| equal-snappy-medium-group | 7.18 | 6.53 | 7.36 | 1.01× | 0.85× | 11/20 | 2/20 |
| equal-snappy-medium-exact | 5.32 | 5.97 | 5.26 | 0.99× | 1.12× | 9/20 | 16/20 |
| equal-snappy-border-group | 6.64 | 5.15 | 6.65 | 1.00× | 0.73× | 10/20 | 0/20 |
| equal-snappy-border-exact | 4.41 | 5.01 | 4.35 | 1.02× | 1.18× | 11/20 | 17/20 |
| equal-snappy-small-group | 5.52 | 4.60 | 5.55 | 0.99× | 0.82× | 9/20 | 3/20 |
| equal-snappy-small-exact | 6.19 | 6.03 | 6.17 | 0.95× | 0.99× | 7/20 | 8/20 |
| equal-none-longer-group | 9.61 | 11.84 | 9.68 | 0.99× | 1.19× | 10/20 | 19/20 |
| equal-none-longer-exact | 8.59 | 11.95 | 7.77 | 1.01× | 1.36× | 11/20 | 17/20 |
| equal-none-medium-group | 7.36 | 6.54 | 7.12 | 1.04× | 0.92× | 12/20 | 6/20 |
| equal-none-medium-exact | 4.97 | 6.43 | 5.11 | 0.97× | 1.24× | 8/20 | 18/20 |
| equal-none-border-group | 6.68 | 5.32 | 6.63 | 0.98× | 0.82× | 8/20 | 2/20 |
| equal-none-border-exact | 4.22 | 4.90 | 4.34 | 1.01× | 1.13× | 11/20 | 19/20 |
| equal-none-small-group | 5.57 | 4.93 | 5.69 | 1.00× | 0.83× | 10/20 | 1/20 |
| equal-none-small-exact | 3.92 | 4.14 | 4.07 | 0.95× | 1.02× | 6/20 | 13/20 |
| Q38 Title ranking | 13.89 | 35.33 | 13.85 | 0.97× | 2.61× | 7/20 | 20/20 |
| Q37 URL ranking | 30.45 | 60.80 | 28.60 | 1.01× | 2.05× | 11/20 | 20/20 |
| report-Q15-8 | 52.58 | 67.35 | 54.66 | 0.99× | 1.20× | 10/20 | 15/20 |
| report-Q14-8 | 48.25 | 83.11 | 46.99 | 1.01× | 1.77× | 12/20 | 20/20 |
| large-27-exact | 1042.05 | 368.37 | 1054.05 | 0.89× | 0.38× | 8/20 | 1/20 |
| large-17-group | 453.19 | 291.26 | 488.09 | 0.96× | 0.61× | 7/20 | 2/20 |
| large-4-exact | 57.87 | 42.37 | 60.88 | 0.97× | 0.69× | 9/20 | 1/20 |
| short-digits-exact | 3.68 | 5.27 | 4.11 | 0.98× | 1.38× | 9/20 | 15/20 |
| short-be3-exact | 2.26 | 4.46 | 2.27 | 1.03× | 2.11× | 12/20 | 20/20 |
| short-variable-exact | 5.89 | 6.49 | 6.53 | 0.93× | 0.95× | 7/20 | 9/20 |
| short-collisions-exact | 4.66 | 4.32 | 4.49 | 0.98× | 0.96× | 10/20 | 8/20 |
| self-dict-group | 4.26 | 6.48 | 4.33 | 0.96× | 1.51× | 6/20 | 20/20 |
| self-dict-exact | 2.85 | 6.00 | 2.75 | 1.02× | 2.14× | 13/20 | 20/20 |
| self-spread-group | 13.58 | 21.55 | 17.50 | 0.78× | 1.20× | 0/20 | 19/20 |
| self-spread-exact | 9.94 | 19.64 | 13.62 | 0.70× | 1.43× | 1/20 | 20/20 |
| self-many-group | 51.34 | 49.66 | 55.79 | 0.92× | 0.87× | 5/20 | 2/20 |
| self-many-exact | 32.76 | 45.20 | 37.47 | 0.87× | 1.12× | 2/20 | 13/20 |
| self-hot-group | 14.56 | 20.67 | 9.41 | 1.54× | 2.21× | 19/20 | 20/20 |
| self-hot-exact | 10.36 | 19.92 | 7.50 | 1.30× | 2.62× | 19/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.68 | 6.87 | 1.72 | 0.99× | 4.13× | 9/20 | 20/20 |
| exact-Referer-8 | 135.69 | 190.21 | 127.56 | 1.01× | 1.42× | 10/20 | 18/20 |
| exact-URL-8 | 122.02 | 168.18 | 118.09 | 1.02× | 1.40× | 12/20 | 19/20 |
| exact-Title-8 | 153.23 | 204.52 | 139.30 | 1.06× | 1.46× | 14/20 | 17/20 |
| top8 | 35.30 | 42.94 | 33.24 | 1.06× | 1.28× | 14/20 | 20/20 |
| phrases8 | 30.82 | 43.13 | 30.45 | 1.01× | 1.39× | 11/20 | 19/20 |
| Q13 phrase ranking | 337.33 | 493.56 | 325.94 | 1.01× | 1.52× | 10/20 | 17/20 |
| Q6 distinct phrases | 295.01 | 494.74 | 287.29 | 0.99× | 1.76× | 9/20 | 20/20 |

[neighbor48-b](neighbor48-b.csv)

