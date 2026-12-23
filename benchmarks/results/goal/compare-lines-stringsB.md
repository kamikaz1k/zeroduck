### compare-lines versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| equal-snappy-small-group | 5.00 | 4.46 | 5.32 | 0.92× | 0.83× | 4/12 | 0/12 |
| equal-snappy-border-group | 6.13 | 4.73 | 5.86 | 1.03× | 0.79× | 8/12 | 0/12 |
| equal-snappy-medium-group | 6.72 | 5.64 | 6.55 | 1.02× | 0.86× | 9/12 | 0/12 |
| equal-snappy-longer-group | 9.37 | 11.88 | 9.66 | 1.04× | 1.21× | 7/12 | 12/12 |
| equal-none-longer-exact | 7.82 | 11.32 | 7.77 | 1.04× | 1.45× | 9/12 | 11/12 |
| equal-none-medium-exact | 6.00 | 8.00 | 6.69 | 1.02× | 1.20× | 7/12 | 10/12 |
| equal-none-border-exact | 4.62 | 6.79 | 4.99 | 1.01× | 1.33× | 7/12 | 8/12 |
| equal-none-small-exact | 4.03 | 4.33 | 3.97 | 1.00× | 1.09× | 6/12 | 12/12 |
| Q38 Title ranking | 13.34 | 34.18 | 12.89 | 1.01× | 2.57× | 7/12 | 12/12 |
| Q37 URL ranking | 28.69 | 58.73 | 27.66 | 1.02× | 2.09× | 8/12 | 12/12 |
| short-collisions-exact | 4.14 | 3.79 | 4.65 | 0.85× | 0.80× | 1/12 | 0/12 |
| short-be16-group | 6.17 | 4.81 | 6.47 | 0.97× | 0.77× | 5/12 | 1/12 |
| short-be2-group | 3.31 | 6.05 | 3.14 | 1.01× | 1.84× | 6/12 | 12/12 |
| short-variable-exact | 4.27 | 4.64 | 3.96 | 1.07× | 1.14× | 8/12 | 12/12 |
| self-spread-group | 12.00 | 18.78 | 12.11 | 0.99× | 1.54× | 5/12 | 12/12 |
| self-dict-group | 4.17 | 6.28 | 4.01 | 1.01× | 1.56× | 7/12 | 12/12 |
| self-hot-group | 13.19 | 19.15 | 13.57 | 1.00× | 1.40× | 5/12 | 12/12 |
| many-dense-SNAPPY-group | 77.70 | 45.44 | 80.26 | 1.01× | 0.60× | 6/12 | 0/12 |
| exact-MobilePhoneModel-8 | 1.38 | 5.58 | 1.37 | 0.96× | 4.00× | 2/12 | 12/12 |
| mix-long | 16.90 | 16.88 | 18.00 | 0.98× | 0.96× | 5/12 | 4/12 |
| exact-Referer-8 | 109.10 | 149.62 | 113.81 | 0.99× | 1.30× | 5/12 | 10/12 |
| exact-URL-8 | 111.77 | 149.64 | 107.56 | 1.04× | 1.31× | 8/12 | 12/12 |
| exact-Title-8 | 129.90 | 192.02 | 126.27 | 1.02× | 1.43× | 6/12 | 12/12 |
| report-Q15-100 | 382.77 | 616.45 | 364.05 | 1.03× | 1.65× | 7/12 | 12/12 |
| report-Q14-100 | 376.31 | 933.47 | 395.73 | 0.97× | 2.15× | 5/12 | 12/12 |
| Q13 phrase ranking | 286.24 | 427.53 | 279.73 | 0.99× | 1.51× | 6/12 | 11/12 |
| Q6 distinct phrases | 257.05 | 396.72 | 244.81 | 1.05× | 1.63× | 8/12 | 12/12 |

[strings47-b](strings47-b.csv)

