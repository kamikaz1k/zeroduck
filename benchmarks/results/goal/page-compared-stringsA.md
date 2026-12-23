### page-compared versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 263.64 | 397.10 | 293.49 | 0.91× | 1.40× | 3/12 | 11/12 |
| Q13 phrase ranking | 267.69 | 450.24 | 266.14 | 1.01× | 1.54× | 7/12 | 11/12 |
| report-Q14-100 | 436.21 | 957.78 | 407.89 | 1.06× | 2.22× | 9/12 | 12/12 |
| report-Q15-100 | 392.98 | 639.41 | 369.58 | 1.07× | 1.72× | 9/12 | 11/12 |
| exact-Title-8 | 139.24 | 190.39 | 131.08 | 0.98× | 1.39× | 5/12 | 11/12 |
| exact-URL-8 | 115.90 | 166.72 | 125.08 | 0.86× | 1.38× | 3/12 | 10/12 |
| exact-Referer-8 | 120.45 | 192.43 | 131.81 | 0.92× | 1.37× | 5/12 | 9/12 |
| mix-long | 17.90 | 18.84 | 17.34 | 1.01× | 0.99× | 7/12 | 6/12 |
| exact-MobilePhoneModel-8 | 1.32 | 5.52 | 1.36 | 0.97× | 3.93× | 6/12 | 12/12 |
| many-dense-SNAPPY-group | 87.73 | 58.34 | 88.53 | 1.08× | 0.58× | 7/12 | 1/12 |
| self-hot-group | 14.41 | 22.13 | 13.86 | 1.01× | 1.53× | 6/12 | 12/12 |
| self-dict-group | 5.11 | 9.57 | 4.93 | 1.07× | 1.88× | 8/12 | 12/12 |
| self-spread-group | 14.57 | 21.34 | 14.63 | 1.02× | 1.49× | 7/12 | 12/12 |
| short-variable-exact | 3.91 | 4.77 | 3.92 | 1.02× | 1.16× | 7/12 | 10/12 |
| short-be2-group | 2.65 | 3.94 | 2.57 | 1.06× | 1.56× | 8/12 | 12/12 |
| short-be16-group | 5.89 | 4.75 | 5.82 | 1.01× | 0.82× | 7/12 | 1/12 |
| short-collisions-exact | 2.49 | 2.74 | 2.71 | 0.91× | 1.02× | 1/12 | 7/12 |
| Q37 URL ranking | 27.98 | 62.70 | 27.93 | 0.99× | 2.01× | 6/12 | 12/12 |
| Q38 Title ranking | 12.99 | 34.55 | 13.17 | 0.98× | 2.62× | 3/12 | 12/12 |
| equal-none-small-exact | 3.49 | 3.78 | 3.64 | 0.96× | 1.03× | 5/12 | 7/12 |
| equal-none-border-exact | 3.91 | 4.25 | 3.75 | 1.06× | 1.15× | 9/12 | 10/12 |
| equal-none-medium-exact | 4.82 | 6.12 | 4.83 | 1.09× | 1.28× | 7/12 | 12/12 |
| equal-none-longer-exact | 7.82 | 11.07 | 7.50 | 1.04× | 1.50× | 7/12 | 10/12 |
| equal-snappy-longer-group | 9.10 | 10.87 | 9.15 | 1.00× | 1.15× | 7/12 | 11/12 |
| equal-snappy-medium-group | 7.57 | 7.02 | 7.37 | 0.99× | 0.97× | 6/12 | 3/12 |
| equal-snappy-border-group | 7.31 | 5.89 | 6.53 | 1.02× | 0.81× | 6/12 | 2/12 |
| equal-snappy-small-group | 5.11 | 4.50 | 5.14 | 0.97× | 0.85× | 3/12 | 1/12 |

[strings47-a](strings47-a.csv)

