### fused-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 256.54 | 428.54 | 235.20 | 1.12× | 1.85× | 13/20 | 18/20 |
| Q13 phrase ranking | 294.35 | 479.41 | 288.25 | 1.00× | 1.57× | 10/20 | 18/20 |
| report-Q15-100 | 367.78 | 585.21 | 373.71 | 1.03× | 1.65× | 13/20 | 20/20 |
| Q5 distinct users | 117.46 | 339.45 | 110.56 | 1.02× | 2.89× | 11/20 | 20/20 |
| phrases8 | 28.40 | 35.63 | 27.50 | 1.02× | 1.30× | 16/20 | 19/20 |
| top8 | 32.98 | 41.60 | 33.24 | 0.99× | 1.23× | 7/20 | 20/20 |
| exact-Title-8 | 132.77 | 202.49 | 129.64 | 1.00× | 1.45× | 9/20 | 19/20 |
| exact-URL-8 | 117.82 | 147.20 | 103.98 | 1.07× | 1.39× | 13/20 | 20/20 |
| exact-Referer-8 | 119.30 | 170.35 | 121.61 | 1.00× | 1.43× | 10/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.47 | 6.13 | 1.54 | 0.97× | 3.99× | 7/20 | 20/20 |
| self-hot-exact | 9.03 | 19.64 | 10.21 | 0.91× | 1.89× | 3/20 | 20/20 |
| self-many-exact | 31.63 | 42.27 | 33.31 | 0.96× | 1.28× | 7/20 | 18/20 |
| self-dict-exact | 3.01 | 7.00 | 3.16 | 0.96× | 2.05× | 8/20 | 20/20 |
| self-spread-exact | 8.79 | 18.52 | 10.11 | 0.94× | 1.86× | 2/20 | 20/20 |
| short-variable-exact | 3.83 | 4.60 | 3.95 | 1.00× | 1.22× | 10/20 | 18/20 |
| short-be2-exact | 1.60 | 3.77 | 1.59 | 1.00× | 2.27× | 10/20 | 20/20 |
| short-le3-exact | 2.68 | 6.28 | 2.89 | 0.93× | 2.16× | 8/20 | 18/20 |
| short-be16-exact | 5.93 | 5.33 | 5.80 | 1.00× | 0.88× | 10/20 | 6/20 |
| short-digits-exact | 2.59 | 3.72 | 2.66 | 0.97× | 1.39× | 8/20 | 20/20 |
| short-collisions-exact | 2.59 | 3.25 | 2.50 | 1.06× | 1.30× | 13/20 | 17/20 |
| equal-none-small-exact | 4.04 | 4.34 | 3.85 | 1.03× | 1.10× | 14/20 | 18/20 |
| equal-none-border-exact | 3.85 | 4.46 | 3.94 | 0.98× | 1.20× | 8/20 | 16/20 |
| equal-none-medium-exact | 4.61 | 5.74 | 4.52 | 1.01× | 1.20× | 11/20 | 19/20 |
| equal-none-longer-exact | 6.92 | 11.05 | 7.24 | 0.95× | 1.47× | 2/20 | 20/20 |
| equal-snappy-small-exact | 3.83 | 4.13 | 3.90 | 1.01× | 1.04× | 12/20 | 14/20 |
| equal-snappy-medium-exact | 5.54 | 6.87 | 5.57 | 1.12× | 1.18× | 14/20 | 16/20 |
| equal-snappy-longer-exact | 7.47 | 10.80 | 7.48 | 1.00× | 1.43× | 9/20 | 19/20 |
| large-4-exact | 60.99 | 49.78 | 55.92 | 1.04× | 0.83× | 12/20 | 3/20 |
| large-12-exact | 212.72 | 116.28 | 187.30 | 1.15× | 0.60× | 15/20 | 0/20 |
| large-17-exact | 373.11 | 189.80 | 321.85 | 1.19× | 0.60× | 14/20 | 1/20 |
| Q37 URL ranking | 26.11 | 55.45 | 26.22 | 1.00× | 2.08× | 10/20 | 20/20 |
| report-Q9-100 | 223.57 | 445.69 | 225.00 | 1.01× | 1.97× | 11/20 | 20/20 |
| report-Q11-100 | 53.27 | 124.70 | 52.28 | 1.00× | 2.29× | 10/20 | 20/20 |
| report-Q14-100 | 448.55 | 1055.88 | 430.97 | 1.06× | 2.24× | 12/20 | 19/20 |
| Q38 Title ranking | 14.07 | 35.86 | 14.15 | 1.02× | 2.68× | 11/20 | 20/20 |
| pairs-runs | 9.98 | 21.09 | 8.86 | 1.06× | 2.41× | 15/20 | 19/20 |
| pairs-shuffled | 25.01 | 32.35 | 23.05 | 1.10× | 1.55× | 14/20 | 19/20 |
| self-many-group | 45.38 | 42.85 | 47.52 | 0.96× | 0.89× | 6/20 | 2/20 |

[fused48-a](fused48-a.csv)

