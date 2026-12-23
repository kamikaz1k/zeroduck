### publish-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 284.06 | 431.27 | 259.32 | 1.10× | 1.70× | 31/40 | 39/40 |
| Q13 phrase ranking | 302.11 | 490.85 | 294.00 | 1.01× | 1.55× | 21/40 | 39/40 |
| report-Q15-100 | 403.87 | 628.52 | 394.53 | 1.02× | 1.61× | 21/40 | 37/40 |
| Q5 distinct users | 106.51 | 319.31 | 104.99 | 0.99× | 2.97× | 18/40 | 40/40 |
| phrases8 | 29.04 | 37.33 | 27.77 | 1.04× | 1.33× | 34/40 | 38/40 |
| top8 | 33.45 | 42.51 | 33.58 | 0.99× | 1.26× | 15/40 | 36/40 |
| exact-Title-8 | 123.27 | 170.38 | 119.84 | 1.04× | 1.41× | 27/40 | 35/40 |
| exact-URL-8 | 117.10 | 154.21 | 108.10 | 1.05× | 1.41× | 28/40 | 38/40 |
| exact-Referer-8 | 116.24 | 156.49 | 112.97 | 1.03× | 1.35× | 26/40 | 34/40 |
| exact-MobilePhoneModel-8 | 1.31 | 5.75 | 1.39 | 0.96× | 4.14× | 17/40 | 40/40 |
| self-hot-exact | 8.73 | 18.41 | 8.77 | 1.00× | 2.05× | 19/40 | 40/40 |
| self-many-exact | 32.06 | 42.22 | 30.08 | 1.04× | 1.40× | 26/40 | 36/40 |
| self-dict-exact | 2.19 | 4.88 | 2.17 | 1.01× | 2.28× | 22/40 | 40/40 |
| self-spread-exact | 8.77 | 19.38 | 9.15 | 0.99× | 2.04× | 17/40 | 40/40 |
| short-variable-exact | 4.14 | 4.82 | 4.26 | 0.99× | 1.12× | 19/40 | 28/40 |
| short-be2-exact | 1.53 | 3.55 | 1.53 | 0.99× | 2.37× | 20/40 | 40/40 |
| short-le3-exact | 1.70 | 3.82 | 1.71 | 1.01× | 2.30× | 23/40 | 40/40 |
| short-be16-exact | 5.44 | 4.83 | 5.70 | 1.01× | 0.81× | 21/40 | 8/40 |
| short-digits-exact | 3.07 | 4.35 | 3.12 | 0.98× | 1.41× | 16/40 | 38/40 |
| short-collisions-exact | 3.30 | 3.37 | 3.34 | 1.02× | 1.07× | 23/40 | 25/40 |
| equal-none-small-exact | 3.78 | 4.23 | 3.84 | 1.01× | 1.04× | 20/40 | 26/40 |
| equal-none-border-exact | 4.25 | 4.74 | 4.19 | 0.97× | 1.14× | 16/40 | 35/40 |
| equal-none-medium-exact | 5.00 | 6.24 | 5.12 | 0.97× | 1.20× | 17/40 | 36/40 |
| equal-none-longer-exact | 7.07 | 10.49 | 7.10 | 1.00× | 1.48× | 20/40 | 40/40 |
| equal-snappy-small-exact | 3.82 | 4.05 | 3.80 | 0.99× | 1.03× | 19/40 | 24/40 |
| equal-snappy-medium-exact | 4.50 | 5.63 | 4.60 | 1.00× | 1.21× | 20/40 | 38/40 |
| equal-snappy-longer-exact | 7.34 | 10.43 | 7.22 | 1.03× | 1.43× | 25/40 | 40/40 |
| large-4-exact | 53.22 | 40.43 | 55.94 | 0.96× | 0.76× | 17/40 | 2/40 |
| large-12-exact | 227.56 | 120.78 | 222.08 | 1.02× | 0.54× | 23/40 | 1/40 |
| large-17-exact | 366.59 | 191.09 | 361.74 | 1.00× | 0.51× | 21/40 | 0/40 |
| Q37 URL ranking | 27.42 | 60.06 | 28.07 | 0.98× | 2.12× | 17/40 | 40/40 |

[presence48-a](presence48-a.csv) · [presence48-b](presence48-b.csv)

