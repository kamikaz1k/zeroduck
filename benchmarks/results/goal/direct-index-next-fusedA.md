### direct-index-next versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 256.54 | 428.54 | 248.63 | 1.07× | 1.62× | 11/20 | 18/20 |
| Q13 phrase ranking | 294.35 | 479.41 | 263.59 | 1.06× | 1.76× | 12/20 | 19/20 |
| report-Q15-100 | 367.78 | 585.21 | 343.47 | 1.06× | 1.69× | 14/20 | 20/20 |
| Q5 distinct users | 117.46 | 339.45 | 115.27 | 1.01× | 2.98× | 10/20 | 20/20 |
| phrases8 | 28.40 | 35.63 | 29.03 | 0.97× | 1.24× | 4/20 | 19/20 |
| top8 | 32.98 | 41.60 | 32.77 | 1.00× | 1.26× | 10/20 | 19/20 |
| exact-Title-8 | 132.77 | 202.49 | 138.10 | 0.92× | 1.48× | 6/20 | 19/20 |
| exact-URL-8 | 117.82 | 147.20 | 110.61 | 1.02× | 1.33× | 10/20 | 19/20 |
| exact-Referer-8 | 119.30 | 170.35 | 118.48 | 0.99× | 1.43× | 9/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.47 | 6.13 | 1.51 | 1.01× | 4.04× | 10/20 | 20/20 |
| self-hot-exact | 9.03 | 19.64 | 10.12 | 0.94× | 1.92× | 3/20 | 20/20 |
| self-many-exact | 31.63 | 42.27 | 31.02 | 0.94× | 1.28× | 6/20 | 17/20 |
| self-dict-exact | 3.01 | 7.00 | 3.02 | 1.01× | 2.22× | 10/20 | 20/20 |
| self-spread-exact | 8.79 | 18.52 | 9.96 | 0.92× | 1.87× | 5/20 | 20/20 |
| short-variable-exact | 3.83 | 4.60 | 3.87 | 0.99× | 1.19× | 10/20 | 19/20 |
| short-be2-exact | 1.60 | 3.77 | 1.65 | 0.97× | 2.25× | 9/20 | 20/20 |
| short-le3-exact | 2.68 | 6.28 | 2.74 | 0.94× | 2.20× | 7/20 | 19/20 |
| short-be16-exact | 5.93 | 5.33 | 5.65 | 0.99× | 0.85× | 8/20 | 4/20 |
| short-digits-exact | 2.59 | 3.72 | 2.54 | 1.00× | 1.41× | 10/20 | 20/20 |
| short-collisions-exact | 2.59 | 3.25 | 2.58 | 1.00× | 1.23× | 10/20 | 16/20 |
| equal-none-small-exact | 4.04 | 4.34 | 4.04 | 0.96× | 1.05× | 9/20 | 14/20 |
| equal-none-border-exact | 3.85 | 4.46 | 3.80 | 1.01× | 1.16× | 11/20 | 18/20 |
| equal-none-medium-exact | 4.61 | 5.74 | 4.42 | 1.05× | 1.22× | 13/20 | 19/20 |
| equal-none-longer-exact | 6.92 | 11.05 | 7.21 | 0.96× | 1.53× | 6/20 | 20/20 |
| equal-snappy-small-exact | 3.83 | 4.13 | 3.77 | 1.03× | 1.11× | 13/20 | 18/20 |
| equal-snappy-medium-exact | 5.54 | 6.87 | 5.32 | 1.01× | 1.21× | 10/20 | 18/20 |
| equal-snappy-longer-exact | 7.47 | 10.80 | 7.70 | 1.01× | 1.39× | 11/20 | 20/20 |
| large-4-exact | 60.99 | 49.78 | 65.09 | 0.95× | 0.77× | 8/20 | 4/20 |
| large-12-exact | 212.72 | 116.28 | 178.72 | 1.21× | 0.63× | 20/20 | 0/20 |
| large-17-exact | 373.11 | 189.80 | 318.79 | 1.17× | 0.59× | 15/20 | 1/20 |
| Q37 URL ranking | 26.11 | 55.45 | 26.13 | 1.02× | 2.11× | 13/20 | 20/20 |
| report-Q9-100 | 223.57 | 445.69 | 206.16 | 1.08× | 2.18× | 14/20 | 20/20 |
| report-Q11-100 | 53.27 | 124.70 | 52.76 | 1.00× | 2.31× | 11/20 | 20/20 |
| report-Q14-100 | 448.55 | 1055.88 | 361.24 | 1.15× | 2.82× | 16/20 | 20/20 |
| Q38 Title ranking | 14.07 | 35.86 | 14.34 | 0.98× | 2.58× | 8/20 | 20/20 |
| pairs-runs | 9.98 | 21.09 | 8.61 | 1.08× | 2.34× | 13/20 | 20/20 |
| pairs-shuffled | 25.01 | 32.35 | 23.88 | 1.08× | 1.46× | 13/20 | 18/20 |
| self-many-group | 45.38 | 42.85 | 47.86 | 0.98× | 0.90× | 7/20 | 2/20 |

[fused48-a](fused48-a.csv)

