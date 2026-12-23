### neighbor-wide versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 298.17 | 528.34 | 330.14 | 0.98× | 1.57× | 19/40 | 38/40 |
| Q13 phrase ranking | 311.58 | 513.17 | 313.93 | 1.02× | 1.54× | 23/40 | 35/40 |
| phrases8 | 30.89 | 42.75 | 31.07 | 1.02× | 1.42× | 24/40 | 39/40 |
| top8 | 36.66 | 44.86 | 36.06 | 1.01× | 1.24× | 21/40 | 37/40 |
| exact-Title-8 | 152.59 | 211.34 | 140.48 | 1.05× | 1.45× | 25/40 | 38/40 |
| exact-URL-8 | 131.37 | 170.11 | 127.71 | 0.97× | 1.36× | 17/40 | 34/40 |
| exact-Referer-8 | 136.27 | 181.21 | 134.12 | 1.06× | 1.45× | 25/40 | 33/40 |
| exact-MobilePhoneModel-8 | 1.65 | 6.91 | 1.72 | 0.98× | 3.95× | 17/40 | 40/40 |
| self-hot-exact | 10.17 | 21.78 | 10.43 | 0.95× | 1.95× | 14/40 | 40/40 |
| self-hot-group | 14.65 | 21.45 | 15.33 | 0.96× | 1.39× | 9/40 | 40/40 |
| self-many-exact | 34.78 | 47.09 | 40.14 | 0.97× | 1.20× | 14/40 | 30/40 |
| self-many-group | 54.18 | 55.06 | 56.75 | 0.96× | 0.96× | 16/40 | 17/40 |
| self-spread-exact | 9.70 | 19.83 | 10.16 | 0.94× | 1.89× | 9/40 | 39/40 |
| self-spread-group | 13.88 | 22.46 | 15.02 | 0.93× | 1.45× | 7/40 | 40/40 |
| self-dict-exact | 2.84 | 5.80 | 2.72 | 1.06× | 2.16× | 28/40 | 40/40 |
| self-dict-group | 4.28 | 6.48 | 4.28 | 0.99× | 1.53× | 15/40 | 40/40 |
| short-collisions-exact | 4.13 | 3.95 | 4.13 | 1.00× | 1.00× | 20/40 | 20/40 |
| short-variable-exact | 4.89 | 5.76 | 4.88 | 1.01× | 1.17× | 21/40 | 31/40 |
| short-be3-exact | 2.09 | 4.27 | 2.04 | 1.02× | 2.17× | 23/40 | 40/40 |
| short-digits-exact | 3.31 | 4.69 | 3.40 | 0.98× | 1.40× | 17/40 | 35/40 |
| large-4-exact | 62.89 | 45.79 | 59.69 | 0.99× | 0.74× | 18/40 | 5/40 |
| large-17-group | 478.25 | 281.54 | 457.92 | 0.99× | 0.55× | 16/40 | 6/40 |
| large-27-exact | 1047.66 | 436.01 | 1004.66 | 0.93× | 0.40× | 17/40 | 0/40 |
| report-Q14-8 | 49.73 | 83.50 | 48.00 | 1.01× | 1.70× | 22/40 | 38/40 |
| report-Q15-8 | 50.23 | 61.99 | 51.84 | 0.98× | 1.24× | 18/40 | 34/40 |
| Q37 URL ranking | 30.26 | 61.82 | 28.57 | 1.04× | 2.19× | 27/40 | 40/40 |
| Q38 Title ranking | 13.58 | 35.33 | 13.61 | 0.97× | 2.64× | 15/40 | 40/40 |
| equal-none-small-exact | 3.95 | 4.10 | 4.01 | 0.97× | 1.04× | 15/40 | 24/40 |
| equal-none-small-group | 5.51 | 4.80 | 5.60 | 0.99× | 0.85× | 17/40 | 3/40 |
| equal-none-border-exact | 4.26 | 5.15 | 4.39 | 0.96× | 1.12× | 12/40 | 28/40 |
| equal-none-border-group | 6.79 | 5.51 | 6.77 | 1.02× | 0.81× | 22/40 | 7/40 |
| equal-none-medium-exact | 5.01 | 6.30 | 5.14 | 0.98× | 1.23× | 16/40 | 32/40 |
| equal-none-medium-group | 7.34 | 6.68 | 7.20 | 1.00× | 0.92× | 19/40 | 7/40 |
| equal-none-longer-exact | 8.12 | 11.83 | 7.83 | 1.00× | 1.43× | 19/40 | 38/40 |
| equal-none-longer-group | 9.39 | 11.72 | 9.69 | 0.99× | 1.18× | 16/40 | 37/40 |
| equal-snappy-small-exact | 4.32 | 4.47 | 4.56 | 0.96× | 1.00× | 13/40 | 19/40 |
| equal-snappy-small-group | 5.57 | 4.72 | 5.57 | 0.99× | 0.85× | 19/40 | 6/40 |
| equal-snappy-border-exact | 4.72 | 5.41 | 4.58 | 1.02× | 1.14× | 22/40 | 32/40 |
| equal-snappy-border-group | 6.64 | 5.24 | 6.58 | 1.01× | 0.79× | 22/40 | 1/40 |
| equal-snappy-medium-exact | 5.39 | 6.02 | 5.21 | 1.00× | 1.13× | 20/40 | 35/40 |
| equal-snappy-medium-group | 7.29 | 6.58 | 7.48 | 0.98× | 0.89× | 15/40 | 9/40 |
| equal-snappy-longer-exact | 8.59 | 11.86 | 8.31 | 1.00× | 1.39× | 19/40 | 37/40 |
| equal-snappy-longer-group | 10.28 | 11.89 | 10.36 | 1.00× | 1.14× | 20/40 | 35/40 |

[neighbor48-a](neighbor48-a.csv) · [neighbor48-b](neighbor48-b.csv)

