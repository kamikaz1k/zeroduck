### fused-once versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 249.31 | 427.47 | 236.03 | 1.08× | 1.76× | 26/40 | 39/40 |
| Q13 phrase ranking | 283.36 | 487.66 | 264.01 | 1.08× | 1.78× | 24/40 | 36/40 |
| report-Q15-100 | 373.46 | 615.88 | 362.51 | 1.03× | 1.65× | 21/40 | 39/40 |
| Q5 distinct users | 117.46 | 346.89 | 111.17 | 1.03× | 3.02× | 25/40 | 39/40 |
| phrases8 | 28.56 | 37.25 | 27.67 | 1.04× | 1.33× | 31/40 | 39/40 |
| top8 | 32.88 | 41.60 | 33.41 | 0.99× | 1.24× | 15/40 | 39/40 |
| exact-Title-8 | 126.65 | 196.43 | 134.95 | 0.94× | 1.53× | 14/40 | 37/40 |
| exact-URL-8 | 116.92 | 155.76 | 110.37 | 1.08× | 1.40× | 27/40 | 34/40 |
| exact-Referer-8 | 118.07 | 166.74 | 116.13 | 1.02× | 1.42× | 23/40 | 39/40 |
| exact-MobilePhoneModel-8 | 1.43 | 6.03 | 1.46 | 1.00× | 4.10× | 21/40 | 40/40 |
| self-hot-exact | 9.25 | 20.31 | 10.02 | 0.93× | 1.90× | 6/40 | 40/40 |
| self-many-exact | 32.40 | 41.34 | 31.42 | 0.99× | 1.28× | 19/40 | 36/40 |
| self-dict-exact | 2.48 | 5.44 | 2.55 | 0.99× | 2.29× | 19/40 | 39/40 |
| self-spread-exact | 8.75 | 18.83 | 9.96 | 0.93× | 1.91× | 7/40 | 40/40 |
| short-variable-exact | 3.98 | 4.67 | 3.79 | 1.02× | 1.20× | 23/40 | 37/40 |
| short-be2-exact | 1.56 | 3.76 | 1.55 | 1.00× | 2.34× | 20/40 | 40/40 |
| short-le3-exact | 1.83 | 4.26 | 1.92 | 0.99× | 2.30× | 18/40 | 39/40 |
| short-be16-exact | 5.59 | 4.83 | 5.28 | 1.00× | 0.85× | 20/40 | 8/40 |
| short-digits-exact | 2.68 | 3.74 | 2.62 | 1.00× | 1.42× | 20/40 | 39/40 |
| short-collisions-exact | 2.59 | 3.20 | 2.58 | 1.00× | 1.19× | 21/40 | 35/40 |
| equal-none-small-exact | 3.97 | 4.34 | 4.09 | 0.97× | 1.05× | 15/40 | 26/40 |
| equal-none-border-exact | 3.81 | 4.46 | 3.78 | 0.98× | 1.18× | 18/40 | 39/40 |
| equal-none-medium-exact | 4.64 | 5.74 | 4.67 | 0.98× | 1.20× | 15/40 | 39/40 |
| equal-none-longer-exact | 6.92 | 10.47 | 7.04 | 0.99× | 1.46× | 15/40 | 40/40 |
| equal-snappy-small-exact | 3.81 | 4.16 | 3.88 | 1.00× | 1.08× | 21/40 | 27/40 |
| equal-snappy-medium-exact | 4.87 | 5.95 | 5.25 | 0.95× | 1.17× | 17/40 | 29/40 |
| equal-snappy-longer-exact | 7.47 | 10.80 | 7.37 | 1.02× | 1.44× | 24/40 | 39/40 |
| large-4-exact | 56.62 | 44.61 | 55.33 | 1.01× | 0.80× | 21/40 | 4/40 |
| large-12-exact | 234.79 | 124.61 | 198.04 | 1.22× | 0.63× | 36/40 | 5/40 |
| large-17-exact | 379.29 | 192.93 | 333.90 | 1.17× | 0.61× | 28/40 | 2/40 |
| Q37 URL ranking | 26.27 | 55.18 | 26.11 | 1.00× | 2.06× | 20/40 | 40/40 |
| report-Q9-100 | 222.90 | 477.86 | 214.73 | 1.10× | 2.21× | 28/40 | 39/40 |
| report-Q11-100 | 54.52 | 123.34 | 50.95 | 1.03× | 2.37× | 26/40 | 40/40 |
| report-Q14-100 | 435.93 | 963.42 | 383.84 | 1.08× | 2.53× | 23/40 | 39/40 |
| Q38 Title ranking | 13.45 | 34.59 | 13.38 | 1.01× | 2.61× | 22/40 | 40/40 |
| pairs-runs | 8.58 | 18.88 | 8.03 | 1.03× | 2.21× | 22/40 | 38/40 |
| pairs-shuffled | 24.14 | 33.20 | 20.97 | 1.12× | 1.54× | 32/40 | 40/40 |
| self-many-group | 46.61 | 44.35 | 48.70 | 0.98× | 0.91× | 15/40 | 9/40 |

[fused48-a](fused48-a.csv) · [fused48-b](fused48-b.csv)

