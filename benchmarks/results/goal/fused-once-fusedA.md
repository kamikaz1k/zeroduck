### fused-once versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 256.54 | 428.54 | 238.67 | 1.02× | 1.67× | 12/20 | 19/20 |
| Q13 phrase ranking | 294.35 | 479.41 | 255.85 | 1.08× | 1.68× | 12/20 | 18/20 |
| report-Q15-100 | 367.78 | 585.21 | 339.65 | 1.10× | 1.70× | 12/20 | 19/20 |
| Q5 distinct users | 117.46 | 339.45 | 111.17 | 1.11× | 2.95× | 14/20 | 20/20 |
| phrases8 | 28.40 | 35.63 | 27.66 | 1.03× | 1.29× | 17/20 | 20/20 |
| top8 | 32.98 | 41.60 | 33.54 | 1.00× | 1.24× | 9/20 | 20/20 |
| exact-Title-8 | 132.77 | 202.49 | 140.55 | 0.93× | 1.48× | 7/20 | 18/20 |
| exact-URL-8 | 117.82 | 147.20 | 110.37 | 1.10× | 1.39× | 15/20 | 19/20 |
| exact-Referer-8 | 119.30 | 170.35 | 116.65 | 1.02× | 1.43× | 11/20 | 19/20 |
| exact-MobilePhoneModel-8 | 1.47 | 6.13 | 1.60 | 0.98× | 3.80× | 9/20 | 20/20 |
| self-hot-exact | 9.03 | 19.64 | 9.86 | 0.93× | 1.91× | 4/20 | 20/20 |
| self-many-exact | 31.63 | 42.27 | 29.87 | 1.00× | 1.39× | 11/20 | 19/20 |
| self-dict-exact | 3.01 | 7.00 | 3.25 | 0.98× | 2.20× | 7/20 | 19/20 |
| self-spread-exact | 8.79 | 18.52 | 9.97 | 0.94× | 1.90× | 5/20 | 20/20 |
| short-variable-exact | 3.83 | 4.60 | 3.73 | 1.01× | 1.19× | 12/20 | 20/20 |
| short-be2-exact | 1.60 | 3.77 | 1.59 | 0.99× | 2.31× | 8/20 | 20/20 |
| short-le3-exact | 2.68 | 6.28 | 2.84 | 0.94× | 2.21× | 8/20 | 19/20 |
| short-be16-exact | 5.93 | 5.33 | 5.47 | 0.98× | 0.91× | 10/20 | 6/20 |
| short-digits-exact | 2.59 | 3.72 | 2.59 | 0.98× | 1.40× | 8/20 | 20/20 |
| short-collisions-exact | 2.59 | 3.25 | 2.56 | 1.05× | 1.25× | 12/20 | 20/20 |
| equal-none-small-exact | 4.04 | 4.34 | 4.32 | 0.97× | 1.03× | 7/20 | 11/20 |
| equal-none-border-exact | 3.85 | 4.46 | 3.90 | 1.00× | 1.16× | 10/20 | 20/20 |
| equal-none-medium-exact | 4.61 | 5.74 | 4.66 | 0.98× | 1.21× | 9/20 | 20/20 |
| equal-none-longer-exact | 6.92 | 11.05 | 6.98 | 1.00× | 1.53× | 10/20 | 20/20 |
| equal-snappy-small-exact | 3.83 | 4.13 | 3.92 | 1.00× | 1.07× | 11/20 | 14/20 |
| equal-snappy-medium-exact | 5.54 | 6.87 | 5.95 | 0.98× | 1.16× | 10/20 | 14/20 |
| equal-snappy-longer-exact | 7.47 | 10.80 | 7.51 | 1.02× | 1.42× | 13/20 | 19/20 |
| large-4-exact | 60.99 | 49.78 | 59.35 | 1.01× | 0.78× | 11/20 | 2/20 |
| large-12-exact | 212.72 | 116.28 | 191.92 | 1.21× | 0.63× | 18/20 | 0/20 |
| large-17-exact | 373.11 | 189.80 | 331.19 | 1.15× | 0.60× | 16/20 | 0/20 |
| Q37 URL ranking | 26.11 | 55.45 | 26.27 | 1.00× | 2.10× | 9/20 | 20/20 |
| report-Q9-100 | 223.57 | 445.69 | 215.11 | 1.08× | 2.10× | 12/20 | 20/20 |
| report-Q11-100 | 53.27 | 124.70 | 51.62 | 1.03× | 2.36× | 12/20 | 20/20 |
| report-Q14-100 | 448.55 | 1055.88 | 396.17 | 1.12× | 2.70× | 12/20 | 19/20 |
| Q38 Title ranking | 14.07 | 35.86 | 13.70 | 1.00× | 2.68× | 10/20 | 20/20 |
| pairs-runs | 9.98 | 21.09 | 8.80 | 1.01× | 2.23× | 10/20 | 19/20 |
| pairs-shuffled | 25.01 | 32.35 | 21.78 | 1.10× | 1.52× | 14/20 | 20/20 |
| self-many-group | 45.38 | 42.85 | 46.64 | 0.98× | 0.91× | 7/20 | 4/20 |

[fused48-a](fused48-a.csv)

