### neighbor-wide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| equal-snappy-longer-group | 10.25 | 11.49 | 10.14 | 1.00× | 1.10× | 10/20 | 16/20 |
| equal-snappy-longer-exact | 8.00 | 11.11 | 8.09 | 1.01× | 1.36× | 11/20 | 20/20 |
| equal-snappy-medium-group | 7.18 | 6.53 | 7.52 | 1.00× | 0.86× | 9/20 | 4/20 |
| equal-snappy-medium-exact | 5.32 | 5.97 | 5.32 | 0.99× | 1.10× | 8/20 | 18/20 |
| equal-snappy-border-group | 6.64 | 5.15 | 6.48 | 1.01× | 0.78× | 13/20 | 0/20 |
| equal-snappy-border-exact | 4.41 | 5.01 | 4.36 | 1.02× | 1.15× | 11/20 | 17/20 |
| equal-snappy-small-group | 5.52 | 4.60 | 5.42 | 1.02× | 0.86× | 11/20 | 2/20 |
| equal-snappy-small-exact | 6.19 | 6.03 | 5.25 | 0.96× | 1.03× | 7/20 | 11/20 |
| equal-none-longer-group | 9.61 | 11.84 | 9.80 | 0.98× | 1.18× | 7/20 | 18/20 |
| equal-none-longer-exact | 8.59 | 11.95 | 7.79 | 1.04× | 1.41× | 12/20 | 19/20 |
| equal-none-medium-group | 7.36 | 6.54 | 7.13 | 1.00× | 0.91× | 10/20 | 3/20 |
| equal-none-medium-exact | 4.97 | 6.43 | 5.16 | 0.97× | 1.29× | 8/20 | 17/20 |
| equal-none-border-group | 6.68 | 5.32 | 6.77 | 0.99× | 0.81× | 10/20 | 4/20 |
| equal-none-border-exact | 4.22 | 4.90 | 4.36 | 0.95× | 1.10× | 5/20 | 14/20 |
| equal-none-small-group | 5.57 | 4.93 | 5.69 | 1.00× | 0.85× | 9/20 | 1/20 |
| equal-none-small-exact | 3.92 | 4.14 | 3.95 | 0.97× | 1.04× | 8/20 | 12/20 |
| Q38 Title ranking | 13.89 | 35.33 | 13.96 | 0.96× | 2.62× | 5/20 | 20/20 |
| Q37 URL ranking | 30.45 | 60.80 | 28.47 | 1.04× | 2.16× | 13/20 | 20/20 |
| report-Q15-8 | 52.58 | 67.35 | 54.00 | 0.96× | 1.28× | 9/20 | 16/20 |
| report-Q14-8 | 48.25 | 83.11 | 46.70 | 1.02× | 1.69× | 12/20 | 20/20 |
| large-27-exact | 1042.05 | 368.37 | 971.82 | 0.96× | 0.42× | 9/20 | 0/20 |
| large-17-group | 453.19 | 291.26 | 442.44 | 0.99× | 0.61× | 8/20 | 3/20 |
| large-4-exact | 57.87 | 42.37 | 57.98 | 1.00× | 0.72× | 10/20 | 0/20 |
| short-digits-exact | 3.68 | 5.27 | 3.97 | 0.96× | 1.45× | 9/20 | 17/20 |
| short-be3-exact | 2.26 | 4.46 | 2.12 | 1.08× | 2.17× | 15/20 | 20/20 |
| short-variable-exact | 5.89 | 6.49 | 5.64 | 1.14× | 1.17× | 13/20 | 13/20 |
| short-collisions-exact | 4.66 | 4.32 | 4.27 | 1.11× | 1.05× | 12/20 | 11/20 |
| self-dict-group | 4.26 | 6.48 | 4.28 | 0.98× | 1.53× | 5/20 | 20/20 |
| self-dict-exact | 2.85 | 6.00 | 2.73 | 1.07× | 2.26× | 17/20 | 20/20 |
| self-spread-group | 13.58 | 21.55 | 14.68 | 0.95× | 1.42× | 1/20 | 20/20 |
| self-spread-exact | 9.94 | 19.64 | 9.94 | 0.95× | 1.90× | 6/20 | 20/20 |
| self-many-group | 51.34 | 49.66 | 52.60 | 0.97× | 0.95× | 9/20 | 5/20 |
| self-many-exact | 32.76 | 45.20 | 37.91 | 0.95× | 1.22× | 4/20 | 15/20 |
| self-hot-group | 14.56 | 20.67 | 15.23 | 0.97× | 1.36× | 4/20 | 20/20 |
| self-hot-exact | 10.36 | 19.92 | 10.13 | 0.95× | 1.91× | 6/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.68 | 6.87 | 1.84 | 0.96× | 4.08× | 7/20 | 20/20 |
| exact-Referer-8 | 135.69 | 190.21 | 129.41 | 1.07× | 1.46× | 13/20 | 17/20 |
| exact-URL-8 | 122.02 | 168.18 | 131.72 | 0.93× | 1.35× | 8/20 | 17/20 |
| exact-Title-8 | 153.23 | 204.52 | 138.28 | 1.06× | 1.45× | 14/20 | 19/20 |
| top8 | 35.30 | 42.94 | 33.89 | 1.03× | 1.25× | 12/20 | 19/20 |
| phrases8 | 30.82 | 43.13 | 31.87 | 1.02× | 1.45× | 13/20 | 20/20 |
| Q13 phrase ranking | 337.33 | 493.56 | 307.35 | 1.03× | 1.51× | 12/20 | 19/20 |
| Q6 distinct phrases | 295.01 | 494.74 | 284.51 | 0.99× | 1.68× | 10/20 | 20/20 |

[neighbor48-b](neighbor48-b.csv)

