### exact-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 252.19 | 409.15 | 262.28 | 1.02× | 1.60× | 11/20 | 17/20 |
| Q13 phrase ranking | 266.64 | 401.86 | 276.04 | 0.99× | 1.54× | 9/20 | 19/20 |
| report-Q15-100 | 359.40 | 605.58 | 364.82 | 0.98× | 1.58× | 9/20 | 20/20 |
| Q5 distinct users | 108.18 | 309.02 | 107.93 | 0.98× | 2.87× | 9/20 | 20/20 |
| phrases8 | 28.40 | 36.78 | 27.76 | 1.04× | 1.34× | 16/20 | 19/20 |
| top8 | 32.56 | 39.87 | 32.63 | 1.00× | 1.22× | 9/20 | 20/20 |
| exact-Title-8 | 123.23 | 174.85 | 119.13 | 1.02× | 1.42× | 12/20 | 19/20 |
| exact-URL-8 | 123.01 | 180.85 | 123.87 | 1.10× | 1.49× | 12/20 | 18/20 |
| exact-Referer-8 | 128.75 | 154.73 | 115.25 | 1.05× | 1.37× | 13/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.45 | 6.38 | 1.39 | 0.99× | 4.16× | 9/20 | 20/20 |
| self-hot-exact | 8.80 | 19.24 | 8.82 | 0.99× | 2.07× | 9/20 | 20/20 |
| self-many-exact | 30.17 | 37.08 | 27.10 | 1.10× | 1.39× | 18/20 | 19/20 |
| self-dict-exact | 2.50 | 5.32 | 2.52 | 1.02× | 2.26× | 12/20 | 20/20 |
| self-spread-exact | 8.70 | 17.99 | 8.70 | 1.00× | 2.04× | 11/20 | 20/20 |
| short-variable-exact | 4.23 | 4.91 | 4.19 | 0.98× | 1.09× | 8/20 | 16/20 |
| short-be2-exact | 1.57 | 4.00 | 1.57 | 1.04× | 2.57× | 11/20 | 20/20 |
| short-le3-exact | 1.70 | 4.07 | 1.80 | 0.97× | 2.40× | 9/20 | 20/20 |
| short-be16-exact | 4.97 | 4.18 | 4.88 | 1.03× | 0.88× | 10/20 | 2/20 |
| short-digits-exact | 2.54 | 3.85 | 2.64 | 0.95× | 1.47× | 6/20 | 20/20 |
| short-collisions-exact | 2.58 | 2.97 | 2.59 | 1.01× | 1.12× | 12/20 | 17/20 |
| equal-none-small-exact | 3.61 | 3.96 | 3.57 | 1.01× | 1.08× | 10/20 | 15/20 |
| equal-none-border-exact | 3.81 | 4.30 | 3.97 | 1.02× | 1.10× | 11/20 | 16/20 |
| equal-none-medium-exact | 4.75 | 5.75 | 4.66 | 0.99× | 1.15× | 9/20 | 17/20 |
| equal-none-longer-exact | 7.05 | 10.00 | 6.89 | 1.01× | 1.45× | 12/20 | 20/20 |
| equal-snappy-small-exact | 3.85 | 4.38 | 3.97 | 1.03× | 1.07× | 13/20 | 13/20 |
| equal-snappy-medium-exact | 5.27 | 6.43 | 5.54 | 1.01× | 1.15× | 12/20 | 15/20 |
| equal-snappy-longer-exact | 7.34 | 10.77 | 7.33 | 0.99× | 1.42× | 9/20 | 18/20 |
| large-4-exact | 52.55 | 40.54 | 45.59 | 1.14× | 0.90× | 19/20 | 4/20 |
| large-12-exact | 259.49 | 131.89 | 215.16 | 1.09× | 0.59× | 17/20 | 1/20 |
| large-17-exact | 381.53 | 203.84 | 323.54 | 1.19× | 0.59× | 17/20 | 0/20 |
| Q37 URL ranking | 27.66 | 60.98 | 28.13 | 0.96× | 2.14× | 5/20 | 20/20 |

[marker48-a](marker48-a.csv)

