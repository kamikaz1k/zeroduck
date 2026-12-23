### compare-lines versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 259.43 | 396.72 | 252.32 | 1.02× | 1.58× | 14/24 | 23/24 |
| Q13 phrase ranking | 274.98 | 440.67 | 257.67 | 1.05× | 1.61× | 14/24 | 22/24 |
| report-Q14-100 | 399.23 | 957.57 | 418.72 | 1.01× | 2.21× | 12/24 | 24/24 |
| report-Q15-100 | 386.95 | 626.91 | 362.97 | 1.05× | 1.65× | 18/24 | 24/24 |
| exact-Title-8 | 131.99 | 190.39 | 123.42 | 1.02× | 1.47× | 14/24 | 23/24 |
| exact-URL-8 | 112.66 | 159.17 | 107.56 | 1.03× | 1.44× | 17/24 | 22/24 |
| exact-Referer-8 | 111.22 | 157.70 | 123.98 | 0.93× | 1.32× | 6/24 | 20/24 |
| mix-long | 17.39 | 17.59 | 17.59 | 0.99× | 0.99× | 12/24 | 11/24 |
| exact-MobilePhoneModel-8 | 1.33 | 5.54 | 1.33 | 0.98× | 4.00× | 9/24 | 24/24 |
| many-dense-SNAPPY-group | 85.57 | 50.08 | 86.33 | 1.01× | 0.60× | 12/24 | 1/24 |
| self-hot-group | 13.87 | 20.02 | 13.71 | 1.00× | 1.49× | 12/24 | 24/24 |
| self-dict-group | 4.38 | 6.82 | 4.40 | 1.01× | 1.59× | 13/24 | 24/24 |
| self-spread-group | 13.10 | 20.28 | 14.22 | 0.98× | 1.48× | 10/24 | 24/24 |
| short-variable-exact | 4.14 | 4.72 | 4.08 | 1.03× | 1.15× | 13/24 | 23/24 |
| short-be2-group | 2.92 | 5.07 | 2.97 | 1.03× | 1.71× | 13/24 | 24/24 |
| short-be16-group | 6.06 | 4.78 | 6.22 | 0.99× | 0.80× | 11/24 | 2/24 |
| short-collisions-exact | 3.07 | 3.27 | 3.63 | 0.88× | 0.93× | 1/24 | 4/24 |
| Q37 URL ranking | 28.40 | 61.29 | 28.41 | 1.01× | 2.11× | 14/24 | 24/24 |
| Q38 Title ranking | 13.27 | 34.18 | 13.04 | 1.01× | 2.63× | 13/24 | 24/24 |
| equal-none-small-exact | 3.74 | 4.06 | 3.71 | 0.98× | 1.06× | 11/24 | 21/24 |
| equal-none-border-exact | 4.21 | 4.69 | 4.19 | 1.01× | 1.12× | 13/24 | 17/24 |
| equal-none-medium-exact | 5.19 | 6.58 | 5.02 | 1.00× | 1.21× | 12/24 | 20/24 |
| equal-none-longer-exact | 7.82 | 11.24 | 7.71 | 1.03× | 1.41× | 15/24 | 22/24 |
| equal-snappy-longer-group | 9.27 | 11.58 | 9.40 | 1.01× | 1.18× | 14/24 | 24/24 |
| equal-snappy-medium-group | 6.98 | 6.23 | 6.96 | 1.01× | 0.88× | 14/24 | 1/24 |
| equal-snappy-border-group | 6.46 | 4.98 | 6.04 | 1.04× | 0.83× | 17/24 | 3/24 |
| equal-snappy-small-group | 5.02 | 4.48 | 5.24 | 0.97× | 0.85× | 8/24 | 1/24 |

[strings47-a](strings47-a.csv) · [strings47-b](strings47-b.csv)

