### exact-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.36 | 59.81 | 26.69 | 1.02× | 2.22× | 11/20 | 19/20 |
| large-17-exact | 367.81 | 209.31 | 347.01 | 1.02× | 0.54× | 13/20 | 0/20 |
| large-12-exact | 224.64 | 119.35 | 231.63 | 0.96× | 0.52× | 8/20 | 0/20 |
| large-4-exact | 51.42 | 39.52 | 53.10 | 1.03× | 0.77× | 11/20 | 2/20 |
| equal-snappy-longer-exact | 7.39 | 10.89 | 7.41 | 1.01× | 1.38× | 11/20 | 19/20 |
| equal-snappy-medium-exact | 4.80 | 5.90 | 4.78 | 1.01× | 1.22× | 11/20 | 18/20 |
| equal-snappy-small-exact | 4.05 | 4.29 | 3.91 | 0.98× | 1.01× | 9/20 | 11/20 |
| equal-none-longer-exact | 7.20 | 10.58 | 7.19 | 1.02× | 1.45× | 13/20 | 19/20 |
| equal-none-medium-exact | 4.84 | 5.73 | 4.77 | 1.02× | 1.22× | 12/20 | 19/20 |
| equal-none-border-exact | 3.84 | 4.21 | 3.85 | 1.00× | 1.06× | 11/20 | 17/20 |
| equal-none-small-exact | 3.64 | 4.07 | 3.81 | 0.97× | 1.09× | 7/20 | 16/20 |
| short-collisions-exact | 2.54 | 3.10 | 2.64 | 1.00× | 1.15× | 9/20 | 16/20 |
| short-digits-exact | 2.71 | 3.85 | 2.71 | 0.99× | 1.41× | 9/20 | 20/20 |
| short-be16-exact | 4.85 | 4.22 | 4.79 | 1.05× | 0.86× | 12/20 | 4/20 |
| short-le3-exact | 1.60 | 3.60 | 1.56 | 1.03× | 2.30× | 13/20 | 20/20 |
| short-be2-exact | 1.50 | 3.68 | 1.48 | 1.04× | 2.41× | 13/20 | 20/20 |
| short-variable-exact | 4.03 | 4.75 | 3.99 | 1.01× | 1.26× | 10/20 | 18/20 |
| self-spread-exact | 8.75 | 17.42 | 8.67 | 1.00× | 1.95× | 10/20 | 20/20 |
| self-dict-exact | 2.33 | 5.02 | 2.45 | 0.98× | 2.05× | 9/20 | 20/20 |
| self-many-exact | 28.11 | 36.16 | 28.34 | 0.99× | 1.25× | 6/20 | 20/20 |
| self-hot-exact | 8.78 | 17.95 | 8.94 | 1.01× | 1.96× | 12/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.30 | 5.34 | 1.34 | 0.97× | 4.04× | 8/20 | 20/20 |
| exact-Referer-8 | 114.76 | 154.40 | 110.03 | 1.02× | 1.36× | 13/20 | 18/20 |
| exact-URL-8 | 109.00 | 165.19 | 108.13 | 1.02× | 1.40× | 14/20 | 20/20 |
| exact-Title-8 | 122.82 | 175.47 | 124.92 | 0.99× | 1.39× | 6/20 | 19/20 |
| top8 | 33.72 | 45.61 | 35.57 | 1.00× | 1.34× | 9/20 | 20/20 |
| phrases8 | 29.18 | 37.39 | 28.12 | 1.03× | 1.33× | 14/20 | 20/20 |
| Q5 distinct users | 112.16 | 317.90 | 109.12 | 1.02× | 2.93× | 12/20 | 20/20 |
| report-Q15-100 | 392.88 | 655.88 | 365.69 | 1.02× | 1.80× | 11/20 | 20/20 |
| Q13 phrase ranking | 269.22 | 451.13 | 269.14 | 1.00× | 1.66× | 11/20 | 19/20 |
| Q6 distinct phrases | 249.51 | 421.25 | 243.22 | 1.03× | 1.61× | 13/20 | 20/20 |

[marker48-b](marker48-b.csv)

