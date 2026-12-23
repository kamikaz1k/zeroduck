### fused-once versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-many-group | 48.55 | 45.82 | 50.20 | 0.97× | 0.92× | 8/20 | 5/20 |
| pairs-shuffled | 22.41 | 34.58 | 20.10 | 1.13× | 1.57× | 18/20 | 20/20 |
| pairs-runs | 7.99 | 17.40 | 7.95 | 1.03× | 2.21× | 12/20 | 19/20 |
| Q38 Title ranking | 13.14 | 33.66 | 12.90 | 1.01× | 2.58× | 12/20 | 20/20 |
| report-Q14-100 | 396.64 | 895.76 | 373.57 | 1.07× | 2.36× | 11/20 | 20/20 |
| report-Q11-100 | 55.14 | 123.30 | 50.78 | 1.06× | 2.44× | 14/20 | 20/20 |
| report-Q9-100 | 222.06 | 490.44 | 214.73 | 1.10× | 2.26× | 16/20 | 19/20 |
| Q37 URL ranking | 26.29 | 55.14 | 25.98 | 1.01× | 2.05× | 11/20 | 20/20 |
| large-17-exact | 384.75 | 196.06 | 363.65 | 1.19× | 0.62× | 12/20 | 2/20 |
| large-12-exact | 253.66 | 143.80 | 205.02 | 1.24× | 0.64× | 18/20 | 5/20 |
| large-4-exact | 52.92 | 41.84 | 51.50 | 1.01× | 0.81× | 10/20 | 2/20 |
| equal-snappy-longer-exact | 7.49 | 10.82 | 7.28 | 1.02× | 1.46× | 11/20 | 20/20 |
| equal-snappy-medium-exact | 4.53 | 5.77 | 4.66 | 0.95× | 1.17× | 7/20 | 15/20 |
| equal-snappy-small-exact | 3.81 | 4.25 | 3.81 | 1.00× | 1.09× | 10/20 | 13/20 |
| equal-none-longer-exact | 6.91 | 10.17 | 7.07 | 0.98× | 1.41× | 5/20 | 20/20 |
| equal-none-medium-exact | 4.78 | 5.74 | 4.89 | 0.98× | 1.17× | 6/20 | 19/20 |
| equal-none-border-exact | 3.67 | 4.46 | 3.76 | 0.96× | 1.19× | 8/20 | 19/20 |
| equal-none-small-exact | 3.94 | 4.33 | 3.82 | 0.97× | 1.07× | 8/20 | 15/20 |
| short-collisions-exact | 2.50 | 2.99 | 2.69 | 0.99× | 1.10× | 9/20 | 15/20 |
| short-digits-exact | 3.01 | 3.90 | 2.68 | 1.02× | 1.46× | 12/20 | 19/20 |
| short-be16-exact | 5.04 | 4.50 | 5.00 | 1.00× | 0.85× | 10/20 | 2/20 |
| short-le3-exact | 1.58 | 3.67 | 1.60 | 1.00× | 2.33× | 10/20 | 20/20 |
| short-be2-exact | 1.53 | 3.69 | 1.52 | 1.02× | 2.44× | 12/20 | 20/20 |
| short-variable-exact | 4.13 | 4.97 | 4.12 | 1.03× | 1.20× | 11/20 | 17/20 |
| self-spread-exact | 8.73 | 19.05 | 9.88 | 0.90× | 1.93× | 2/20 | 20/20 |
| self-dict-exact | 2.24 | 4.96 | 2.17 | 1.02× | 2.30× | 12/20 | 20/20 |
| self-many-exact | 33.07 | 40.52 | 32.28 | 0.98× | 1.23× | 8/20 | 17/20 |
| self-hot-exact | 9.35 | 20.56 | 10.69 | 0.92× | 1.85× | 2/20 | 20/20 |
| exact-MobilePhoneModel-8 | 1.37 | 5.73 | 1.36 | 1.03× | 4.30× | 12/20 | 20/20 |
| exact-Referer-8 | 117.63 | 162.79 | 114.61 | 1.02× | 1.40× | 12/20 | 20/20 |
| exact-URL-8 | 116.75 | 158.50 | 109.60 | 1.08× | 1.41× | 12/20 | 15/20 |
| exact-Title-8 | 124.08 | 190.63 | 131.97 | 0.96× | 1.56× | 7/20 | 19/20 |
| top8 | 32.33 | 41.29 | 33.13 | 0.98× | 1.21× | 6/20 | 19/20 |
| phrases8 | 29.75 | 41.58 | 27.72 | 1.05× | 1.38× | 14/20 | 19/20 |
| Q5 distinct users | 115.69 | 356.80 | 110.95 | 1.02× | 3.06× | 11/20 | 19/20 |
| report-Q15-100 | 381.50 | 705.62 | 387.92 | 0.99× | 1.61× | 9/20 | 20/20 |
| Q13 phrase ranking | 277.78 | 504.66 | 294.06 | 1.08× | 1.92× | 12/20 | 18/20 |
| Q6 distinct phrases | 247.57 | 427.47 | 229.73 | 1.11× | 1.79× | 14/20 | 20/20 |

[fused48-b](fused48-b.csv)

