### compare-lines versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 263.64 | 397.10 | 263.11 | 0.99× | 1.52× | 6/12 | 11/12 |
| Q13 phrase ranking | 267.69 | 450.24 | 255.69 | 1.06× | 1.73× | 8/12 | 11/12 |
| report-Q14-100 | 436.21 | 957.78 | 425.29 | 1.05× | 2.33× | 7/12 | 12/12 |
| report-Q15-100 | 392.98 | 639.41 | 362.24 | 1.06× | 1.71× | 11/12 | 12/12 |
| exact-Title-8 | 139.24 | 190.39 | 122.10 | 1.02× | 1.52× | 8/12 | 11/12 |
| exact-URL-8 | 115.90 | 166.72 | 109.47 | 1.03× | 1.45× | 9/12 | 10/12 |
| exact-Referer-8 | 120.45 | 192.43 | 135.49 | 0.88× | 1.35× | 1/12 | 10/12 |
| mix-long | 17.90 | 18.84 | 17.34 | 1.06× | 1.04× | 7/12 | 7/12 |
| exact-MobilePhoneModel-8 | 1.32 | 5.52 | 1.31 | 1.02× | 4.03× | 7/12 | 12/12 |
| many-dense-SNAPPY-group | 87.73 | 58.34 | 90.49 | 0.99× | 0.58× | 6/12 | 1/12 |
| self-hot-group | 14.41 | 22.13 | 14.04 | 1.02× | 1.50× | 7/12 | 12/12 |
| self-dict-group | 5.11 | 9.57 | 5.18 | 1.01× | 1.84× | 6/12 | 12/12 |
| self-spread-group | 14.57 | 21.34 | 16.48 | 0.94× | 1.41× | 5/12 | 12/12 |
| short-variable-exact | 3.91 | 4.77 | 4.13 | 0.99× | 1.21× | 5/12 | 11/12 |
| short-be2-group | 2.65 | 3.94 | 2.47 | 1.05× | 1.53× | 7/12 | 12/12 |
| short-be16-group | 5.89 | 4.75 | 6.11 | 1.01× | 0.80× | 6/12 | 1/12 |
| short-collisions-exact | 2.49 | 2.74 | 2.79 | 0.90× | 0.98× | 0/12 | 4/12 |
| Q37 URL ranking | 27.98 | 62.70 | 30.27 | 1.00× | 2.11× | 6/12 | 12/12 |
| Q38 Title ranking | 12.99 | 34.55 | 13.21 | 1.00× | 2.64× | 6/12 | 12/12 |
| equal-none-small-exact | 3.49 | 3.78 | 3.57 | 0.97× | 1.05× | 5/12 | 9/12 |
| equal-none-border-exact | 3.91 | 4.25 | 3.91 | 1.01× | 1.10× | 6/12 | 9/12 |
| equal-none-medium-exact | 4.82 | 6.12 | 4.78 | 0.97× | 1.28× | 5/12 | 10/12 |
| equal-none-longer-exact | 7.82 | 11.07 | 7.71 | 0.99× | 1.40× | 6/12 | 11/12 |
| equal-snappy-longer-group | 9.10 | 10.87 | 9.22 | 1.00× | 1.17× | 7/12 | 12/12 |
| equal-snappy-medium-group | 7.57 | 7.02 | 7.93 | 0.95× | 0.94× | 5/12 | 1/12 |
| equal-snappy-border-group | 7.31 | 5.89 | 6.41 | 1.05× | 0.85× | 9/12 | 3/12 |
| equal-snappy-small-group | 5.11 | 4.50 | 5.21 | 0.99× | 0.88× | 4/12 | 1/12 |

[strings47-a](strings47-a.csv)

