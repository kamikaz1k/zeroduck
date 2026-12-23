### neighbor-set versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| equal-snappy-longer-group | 10.25 | 11.49 | 9.94 | 1.00× | 1.08× | 10/20 | 16/20 |
| equal-snappy-longer-exact | 8.00 | 11.11 | 7.92 | 1.00× | 1.39× | 10/20 | 19/20 |
| equal-snappy-medium-group | 7.18 | 6.53 | 7.24 | 1.01× | 0.86× | 12/20 | 5/20 |
| equal-snappy-medium-exact | 5.32 | 5.97 | 5.10 | 1.06× | 1.15× | 13/20 | 19/20 |
| equal-snappy-border-group | 6.64 | 5.15 | 6.55 | 0.99× | 0.78× | 9/20 | 0/20 |
| equal-snappy-border-exact | 4.41 | 5.01 | 4.44 | 0.97× | 1.11× | 8/20 | 17/20 |
| equal-snappy-small-group | 5.52 | 4.60 | 5.48 | 1.01× | 0.85× | 13/20 | 2/20 |
| equal-snappy-small-exact | 6.19 | 6.03 | 5.17 | 0.97× | 1.07× | 8/20 | 13/20 |
| equal-none-longer-group | 9.61 | 11.84 | 9.56 | 1.00× | 1.26× | 10/20 | 17/20 |
| equal-none-longer-exact | 8.59 | 11.95 | 8.21 | 1.03× | 1.42× | 11/20 | 20/20 |
| equal-none-medium-group | 7.36 | 6.54 | 7.30 | 0.99× | 0.92× | 10/20 | 2/20 |
| equal-none-medium-exact | 4.97 | 6.43 | 5.00 | 0.96× | 1.31× | 8/20 | 18/20 |
| equal-none-border-group | 6.68 | 5.32 | 6.50 | 1.03× | 0.83× | 12/20 | 5/20 |
| equal-none-border-exact | 4.22 | 4.90 | 4.37 | 0.98× | 1.12× | 7/20 | 18/20 |
| equal-none-small-group | 5.57 | 4.93 | 5.69 | 1.00× | 0.86× | 10/20 | 0/20 |
| equal-none-small-exact | 3.92 | 4.14 | 4.20 | 0.96× | 1.02× | 10/20 | 11/20 |
| Q38 Title ranking | 13.89 | 35.33 | 13.68 | 0.99× | 2.67× | 10/20 | 20/20 |
| Q37 URL ranking | 30.45 | 60.80 | 29.90 | 1.00× | 2.07× | 10/20 | 19/20 |
| report-Q15-8 | 52.58 | 67.35 | 56.12 | 0.96× | 1.23× | 9/20 | 17/20 |
| report-Q14-8 | 48.25 | 83.11 | 47.01 | 1.02× | 1.76× | 12/20 | 20/20 |
| large-27-exact | 1042.05 | 368.37 | 1002.22 | 0.99× | 0.37× | 9/20 | 1/20 |
| large-17-group | 453.19 | 291.26 | 448.02 | 0.95× | 0.58× | 7/20 | 1/20 |
| large-4-exact | 57.87 | 42.37 | 60.24 | 0.97× | 0.70× | 6/20 | 0/20 |
| short-digits-exact | 3.68 | 5.27 | 4.35 | 0.95× | 1.39× | 8/20 | 19/20 |
| short-be3-exact | 2.26 | 4.46 | 2.18 | 1.06× | 2.08× | 14/20 | 20/20 |
| short-variable-exact | 5.89 | 6.49 | 6.25 | 1.03× | 1.11× | 11/20 | 11/20 |
| short-collisions-exact | 4.66 | 4.32 | 4.23 | 1.03× | 1.00× | 11/20 | 10/20 |
| self-dict-group | 4.26 | 6.48 | 4.44 | 0.94× | 1.50× | 6/20 | 18/20 |
| self-dict-exact | 2.85 | 6.00 | 2.78 | 1.03× | 2.20× | 12/20 | 20/20 |
| self-spread-group | 13.58 | 21.55 | 14.21 | 0.94× | 1.44× | 4/20 | 20/20 |
| self-spread-exact | 9.94 | 19.64 | 12.81 | 0.74× | 1.49× | 1/20 | 19/20 |
| self-many-group | 51.34 | 49.66 | 52.32 | 0.98× | 0.92× | 9/20 | 7/20 |
| self-many-exact | 32.76 | 45.20 | 38.09 | 0.85× | 1.14× | 3/20 | 16/20 |
| self-hot-group | 14.56 | 20.67 | 14.71 | 0.99× | 1.38× | 9/20 | 20/20 |
| self-hot-exact | 10.36 | 19.92 | 7.79 | 1.32× | 2.60× | 20/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.68 | 6.87 | 1.77 | 0.99× | 3.96× | 9/20 | 20/20 |
| exact-Referer-8 | 135.69 | 190.21 | 120.50 | 1.04× | 1.50× | 15/20 | 20/20 |
| exact-URL-8 | 122.02 | 168.18 | 113.25 | 1.06× | 1.49× | 13/20 | 20/20 |
| exact-Title-8 | 153.23 | 204.52 | 139.57 | 1.04× | 1.45× | 11/20 | 16/20 |
| top8 | 35.30 | 42.94 | 34.67 | 1.00× | 1.23× | 10/20 | 20/20 |
| phrases8 | 30.82 | 43.13 | 29.84 | 1.02× | 1.38× | 11/20 | 19/20 |
| Q13 phrase ranking | 337.33 | 493.56 | 351.05 | 0.94× | 1.50× | 8/20 | 17/20 |
| Q6 distinct phrases | 295.01 | 494.74 | 279.76 | 0.99× | 1.69× | 9/20 | 19/20 |

[neighbor48-b](neighbor48-b.csv)

