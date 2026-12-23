### exact-dense versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q37 URL ranking | 27.36 | 59.81 | 27.43 | 0.99× | 2.20× | 9/20 | 19/20 |
| large-17-exact | 367.81 | 209.31 | 335.75 | 1.13× | 0.60× | 18/20 | 1/20 |
| large-12-exact | 224.64 | 119.35 | 211.97 | 1.11× | 0.59× | 15/20 | 0/20 |
| large-4-exact | 51.42 | 39.52 | 45.48 | 1.13× | 0.88× | 19/20 | 3/20 |
| equal-snappy-longer-exact | 7.39 | 10.89 | 7.31 | 1.02× | 1.45× | 14/20 | 20/20 |
| equal-snappy-medium-exact | 4.80 | 5.90 | 4.60 | 1.02× | 1.26× | 14/20 | 20/20 |
| equal-snappy-small-exact | 4.05 | 4.29 | 4.13 | 1.00× | 1.00× | 10/20 | 10/20 |
| equal-none-longer-exact | 7.20 | 10.58 | 7.04 | 1.03× | 1.45× | 16/20 | 20/20 |
| equal-none-medium-exact | 4.84 | 5.73 | 4.62 | 1.04× | 1.25× | 12/20 | 20/20 |
| equal-none-border-exact | 3.84 | 4.21 | 3.90 | 0.98× | 1.10× | 9/20 | 16/20 |
| equal-none-small-exact | 3.64 | 4.07 | 3.60 | 1.03× | 1.09× | 12/20 | 15/20 |
| short-collisions-exact | 2.54 | 3.10 | 2.59 | 0.99× | 1.13× | 8/20 | 15/20 |
| short-digits-exact | 2.71 | 3.85 | 2.74 | 1.01× | 1.43× | 10/20 | 19/20 |
| short-be16-exact | 4.85 | 4.22 | 4.96 | 1.00× | 0.84× | 10/20 | 2/20 |
| short-le3-exact | 1.60 | 3.60 | 1.51 | 1.06× | 2.29× | 17/20 | 20/20 |
| short-be2-exact | 1.50 | 3.68 | 1.45 | 1.04× | 2.44× | 17/20 | 20/20 |
| short-variable-exact | 4.03 | 4.75 | 3.96 | 1.06× | 1.19× | 12/20 | 17/20 |
| self-spread-exact | 8.75 | 17.42 | 8.69 | 1.01× | 2.00× | 11/20 | 20/20 |
| self-dict-exact | 2.33 | 5.02 | 2.45 | 1.00× | 2.14× | 10/20 | 20/20 |
| self-many-exact | 28.11 | 36.16 | 26.19 | 1.08× | 1.42× | 17/20 | 20/20 |
| self-hot-exact | 8.78 | 17.95 | 8.75 | 1.00× | 2.01× | 10/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.30 | 5.34 | 1.30 | 1.03× | 4.10× | 12/20 | 20/20 |
| exact-Referer-8 | 114.76 | 154.40 | 107.55 | 1.03× | 1.37× | 13/20 | 19/20 |
| exact-URL-8 | 109.00 | 165.19 | 123.60 | 1.00× | 1.38× | 10/20 | 19/20 |
| exact-Title-8 | 122.82 | 175.47 | 126.62 | 0.98× | 1.42× | 7/20 | 18/20 |
| top8 | 33.72 | 45.61 | 34.02 | 1.00× | 1.32× | 10/20 | 18/20 |
| phrases8 | 29.18 | 37.39 | 27.80 | 1.04× | 1.33× | 14/20 | 19/20 |
| Q5 distinct users | 112.16 | 317.90 | 103.30 | 1.04× | 2.95× | 14/20 | 20/20 |
| report-Q15-100 | 392.88 | 655.88 | 398.54 | 0.95× | 1.65× | 5/20 | 16/20 |
| Q13 phrase ranking | 269.22 | 451.13 | 258.33 | 1.02× | 1.60× | 11/20 | 19/20 |
| Q6 distinct phrases | 249.51 | 421.25 | 253.50 | 0.97× | 1.53× | 9/20 | 19/20 |

[marker48-b](marker48-b.csv)

