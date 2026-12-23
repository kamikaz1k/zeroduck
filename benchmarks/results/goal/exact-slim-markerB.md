### exact-slim versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.36 | 59.81 | 26.83 | 1.01× | 2.18× | 12/20 | 20/20 |
| large-17-exact | 367.81 | 209.31 | 358.23 | 1.03× | 0.54× | 12/20 | 0/20 |
| large-12-exact | 224.64 | 119.35 | 225.04 | 1.02× | 0.53× | 13/20 | 0/20 |
| large-4-exact | 51.42 | 39.52 | 52.15 | 1.02× | 0.78× | 12/20 | 2/20 |
| equal-snappy-longer-exact | 7.39 | 10.89 | 7.24 | 1.02× | 1.41× | 13/20 | 20/20 |
| equal-snappy-medium-exact | 4.80 | 5.90 | 4.87 | 0.99× | 1.20× | 9/20 | 18/20 |
| equal-snappy-small-exact | 4.05 | 4.29 | 4.08 | 1.01× | 1.00× | 11/20 | 10/20 |
| equal-none-longer-exact | 7.20 | 10.58 | 7.26 | 1.00× | 1.43× | 9/20 | 20/20 |
| equal-none-medium-exact | 4.84 | 5.73 | 4.65 | 1.02× | 1.24× | 12/20 | 20/20 |
| equal-none-border-exact | 3.84 | 4.21 | 4.01 | 1.01× | 1.09× | 12/20 | 16/20 |
| equal-none-small-exact | 3.64 | 4.07 | 3.63 | 1.00× | 1.11× | 10/20 | 16/20 |
| short-collisions-exact | 2.54 | 3.10 | 2.61 | 1.00× | 1.14× | 11/20 | 15/20 |
| short-digits-exact | 2.71 | 3.85 | 2.74 | 1.00× | 1.43× | 10/20 | 20/20 |
| short-be16-exact | 4.85 | 4.22 | 4.80 | 1.03× | 0.87× | 12/20 | 2/20 |
| short-le3-exact | 1.60 | 3.60 | 1.57 | 1.01× | 2.21× | 11/20 | 20/20 |
| short-be2-exact | 1.50 | 3.68 | 1.65 | 1.01× | 2.20× | 11/20 | 20/20 |
| short-variable-exact | 4.03 | 4.75 | 3.89 | 1.03× | 1.24× | 13/20 | 19/20 |
| self-spread-exact | 8.75 | 17.42 | 8.69 | 1.00× | 2.01× | 9/20 | 20/20 |
| self-dict-exact | 2.33 | 5.02 | 2.38 | 1.01× | 2.23× | 11/20 | 20/20 |
| self-many-exact | 28.11 | 36.16 | 28.70 | 0.97× | 1.27× | 8/20 | 19/20 |
| self-hot-exact | 8.78 | 17.95 | 9.41 | 1.00× | 1.91× | 9/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.30 | 5.34 | 1.32 | 0.99× | 4.10× | 9/20 | 20/20 |
| exact-Referer-8 | 114.76 | 154.40 | 113.63 | 1.01× | 1.33× | 12/20 | 18/20 |
| exact-URL-8 | 109.00 | 165.19 | 108.44 | 1.01× | 1.32× | 11/20 | 17/20 |
| exact-Title-8 | 122.82 | 175.47 | 125.73 | 0.97× | 1.39× | 6/20 | 20/20 |
| top8 | 33.72 | 45.61 | 34.31 | 0.98× | 1.32× | 7/20 | 18/20 |
| phrases8 | 29.18 | 37.39 | 28.33 | 1.02× | 1.32× | 16/20 | 20/20 |
| Q5 distinct users | 112.16 | 317.90 | 111.55 | 1.03× | 2.95× | 11/20 | 20/20 |
| report-Q15-100 | 392.88 | 655.88 | 429.15 | 0.92× | 1.59× | 6/20 | 19/20 |
| Q13 phrase ranking | 269.22 | 451.13 | 258.70 | 1.06× | 1.68× | 14/20 | 20/20 |
| Q6 distinct phrases | 249.51 | 421.25 | 244.43 | 1.00× | 1.65× | 10/20 | 20/20 |

[marker48-b](marker48-b.csv)

