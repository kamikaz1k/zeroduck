### exact-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 284.06 | 431.27 | 273.11 | 1.06× | 1.64× | 25/40 | 38/40 |
| Q13 phrase ranking | 302.11 | 490.85 | 291.95 | 1.01× | 1.68× | 21/40 | 38/40 |
| report-Q15-100 | 403.87 | 628.52 | 402.31 | 0.98× | 1.55× | 19/40 | 36/40 |
| Q5 distinct users | 106.51 | 319.31 | 106.05 | 1.00× | 2.91× | 19/40 | 40/40 |
| phrases8 | 29.04 | 37.33 | 27.87 | 1.06× | 1.33× | 34/40 | 39/40 |
| top8 | 33.45 | 42.51 | 33.14 | 0.99× | 1.26× | 15/40 | 37/40 |
| exact-Title-8 | 123.27 | 170.38 | 116.28 | 1.04× | 1.46× | 27/40 | 37/40 |
| exact-URL-8 | 117.10 | 154.21 | 109.45 | 1.05× | 1.41× | 27/40 | 34/40 |
| exact-Referer-8 | 116.24 | 156.49 | 116.53 | 1.03× | 1.40× | 24/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.31 | 5.75 | 1.40 | 0.97× | 4.07× | 16/40 | 40/40 |
| self-hot-exact | 8.73 | 18.41 | 8.92 | 1.00× | 2.07× | 22/40 | 40/40 |
| self-many-exact | 32.06 | 42.22 | 31.04 | 1.03× | 1.32× | 24/40 | 36/40 |
| self-dict-exact | 2.19 | 4.88 | 2.21 | 0.98× | 2.19× | 15/40 | 40/40 |
| self-spread-exact | 8.77 | 19.38 | 9.13 | 1.00× | 2.11× | 18/40 | 40/40 |
| short-variable-exact | 4.14 | 4.82 | 4.44 | 0.97× | 1.10× | 16/40 | 28/40 |
| short-be2-exact | 1.53 | 3.55 | 1.49 | 1.03× | 2.38× | 26/40 | 40/40 |
| short-le3-exact | 1.70 | 3.82 | 1.81 | 0.97× | 2.19× | 18/40 | 40/40 |
| short-be16-exact | 5.44 | 4.83 | 5.29 | 1.01× | 0.87× | 21/40 | 10/40 |
| short-digits-exact | 3.07 | 4.35 | 3.06 | 0.98× | 1.44× | 17/40 | 38/40 |
| short-collisions-exact | 3.30 | 3.37 | 3.50 | 0.97× | 1.01× | 16/40 | 23/40 |
| equal-none-small-exact | 3.78 | 4.23 | 3.81 | 1.04× | 1.10× | 25/40 | 30/40 |
| equal-none-border-exact | 4.25 | 4.74 | 4.08 | 1.02× | 1.17× | 22/40 | 35/40 |
| equal-none-medium-exact | 5.00 | 6.24 | 4.88 | 1.01× | 1.25× | 21/40 | 38/40 |
| equal-none-longer-exact | 7.07 | 10.49 | 7.04 | 1.00× | 1.46× | 19/40 | 40/40 |
| equal-snappy-small-exact | 3.82 | 4.05 | 3.81 | 1.03× | 1.05× | 23/40 | 27/40 |
| equal-snappy-medium-exact | 4.50 | 5.63 | 4.77 | 0.97× | 1.19× | 15/40 | 35/40 |
| equal-snappy-longer-exact | 7.34 | 10.43 | 7.35 | 0.99× | 1.39× | 18/40 | 40/40 |
| large-4-exact | 53.22 | 40.43 | 54.29 | 1.02× | 0.77× | 21/40 | 4/40 |
| large-12-exact | 227.56 | 120.78 | 226.16 | 1.01× | 0.53× | 22/40 | 2/40 |
| large-17-exact | 366.59 | 191.09 | 369.68 | 1.02× | 0.53× | 24/40 | 1/40 |
| Q37 URL ranking | 27.42 | 60.06 | 28.37 | 1.00× | 2.15× | 21/40 | 39/40 |

[presence48-a](presence48-a.csv) · [presence48-b](presence48-b.csv)

