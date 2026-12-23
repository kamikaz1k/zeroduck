### publish-first versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-dict-group | 3.79 | 5.99 | 3.82 | 0.99× | 1.57× | 6/20 | 20/20 |
| self-many-group | 46.65 | 42.66 | 46.19 | 1.01× | 0.93× | 12/20 | 3/20 |
| self-spread-group | 13.02 | 20.77 | 13.21 | 1.00× | 1.52× | 9/20 | 20/20 |
| self-hot-group | 13.32 | 19.89 | 13.65 | 1.01× | 1.44× | 11/20 | 20/20 |
| Q37 URL ranking | 26.42 | 55.59 | 26.49 | 1.01× | 2.11× | 13/20 | 20/20 |
| large-17-exact | 383.25 | 216.25 | 410.09 | 0.96× | 0.51× | 7/20 | 1/20 |
| large-12-exact | 235.37 | 140.65 | 236.52 | 1.01× | 0.60× | 10/20 | 1/20 |
| large-4-exact | 49.89 | 39.70 | 49.36 | 1.00× | 0.81× | 10/20 | 0/20 |
| equal-snappy-longer-exact | 8.05 | 11.32 | 7.91 | 1.02× | 1.46× | 12/20 | 20/20 |
| equal-snappy-medium-exact | 4.83 | 5.91 | 4.96 | 0.96× | 1.15× | 8/20 | 15/20 |
| equal-snappy-small-exact | 3.87 | 3.95 | 3.71 | 1.06× | 1.07× | 11/20 | 15/20 |
| equal-none-longer-exact | 7.07 | 10.31 | 7.24 | 0.99× | 1.42× | 9/20 | 20/20 |
| equal-none-medium-exact | 4.65 | 5.80 | 4.57 | 1.00× | 1.28× | 11/20 | 19/20 |
| equal-none-border-exact | 4.03 | 4.30 | 3.82 | 1.04× | 1.12× | 12/20 | 17/20 |
| equal-none-small-exact | 3.61 | 3.95 | 3.67 | 0.99× | 1.05× | 9/20 | 13/20 |
| short-collisions-exact | 2.68 | 3.29 | 2.64 | 1.00× | 1.15× | 10/20 | 15/20 |
| short-digits-exact | 2.67 | 3.78 | 2.60 | 1.00× | 1.44× | 10/20 | 20/20 |
| short-be16-exact | 4.85 | 4.28 | 4.85 | 0.96× | 0.82× | 8/20 | 5/20 |
| short-le3-exact | 1.54 | 3.51 | 1.58 | 0.96× | 2.20× | 9/20 | 20/20 |
| short-be2-exact | 1.52 | 3.63 | 1.50 | 1.00× | 2.47× | 11/20 | 20/20 |
| short-variable-exact | 3.62 | 4.14 | 3.79 | 0.98× | 1.10× | 8/20 | 15/20 |
| self-spread-exact | 9.05 | 18.74 | 8.83 | 1.01× | 2.10× | 13/20 | 20/20 |
| self-dict-exact | 2.28 | 5.10 | 2.21 | 1.03× | 2.22× | 11/20 | 20/20 |
| self-many-exact | 29.76 | 37.59 | 30.34 | 0.99× | 1.23× | 9/20 | 19/20 |
| self-hot-exact | 8.65 | 17.54 | 8.85 | 0.98× | 1.96× | 6/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.37 | 5.63 | 1.38 | 0.99× | 4.20× | 9/20 | 20/20 |
| exact-Referer-8 | 111.16 | 157.25 | 120.45 | 0.94× | 1.32× | 6/20 | 18/20 |
| exact-URL-8 | 107.75 | 150.15 | 114.73 | 0.92× | 1.27× | 5/20 | 17/20 |
| exact-Title-8 | 130.15 | 184.50 | 124.54 | 1.02× | 1.43× | 11/20 | 19/20 |
| top8 | 33.31 | 41.93 | 32.57 | 1.02× | 1.29× | 16/20 | 20/20 |
| phrases8 | 29.32 | 37.96 | 29.23 | 1.01× | 1.26× | 11/20 | 20/20 |
| Q5 distinct users | 105.42 | 317.55 | 103.81 | 1.02× | 3.01× | 11/20 | 20/20 |
| report-Q15-100 | 414.85 | 643.08 | 419.51 | 1.08× | 1.66× | 11/20 | 19/20 |
| Q13 phrase ranking | 271.04 | 422.36 | 261.89 | 1.06× | 1.64× | 12/20 | 20/20 |
| Q6 distinct phrases | 249.27 | 406.88 | 250.86 | 1.00× | 1.57× | 11/20 | 19/20 |

[publish48-b](publish48-b.csv)

