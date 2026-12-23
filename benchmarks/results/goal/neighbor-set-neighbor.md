### neighbor-set versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 298.17 | 528.34 | 320.54 | 0.98× | 1.66× | 18/40 | 37/40 |
| Q13 phrase ranking | 311.58 | 513.17 | 335.23 | 0.93× | 1.51× | 14/40 | 35/40 |
| phrases8 | 30.89 | 42.75 | 31.11 | 1.03× | 1.36× | 23/40 | 37/40 |
| top8 | 36.66 | 44.86 | 35.90 | 1.00× | 1.28× | 20/40 | 39/40 |
| exact-Title-8 | 152.59 | 211.34 | 140.94 | 1.02× | 1.46× | 21/40 | 32/40 |
| exact-URL-8 | 131.37 | 170.11 | 117.72 | 1.04× | 1.43× | 23/40 | 37/40 |
| exact-Referer-8 | 136.27 | 181.21 | 126.86 | 1.03× | 1.41× | 24/40 | 37/40 |
| exact-MobilePhoneModel-8 | 1.65 | 6.91 | 1.74 | 0.99× | 4.08× | 19/40 | 40/40 |
| self-hot-exact | 10.17 | 21.78 | 7.91 | 1.32× | 2.66× | 40/40 | 39/40 |
| self-hot-group | 14.65 | 21.45 | 15.01 | 0.99× | 1.40× | 14/40 | 40/40 |
| self-many-exact | 34.78 | 47.09 | 39.83 | 0.87× | 1.16× | 13/40 | 32/40 |
| self-many-group | 54.18 | 55.06 | 56.86 | 0.98× | 0.96× | 18/40 | 17/40 |
| self-spread-exact | 9.70 | 19.83 | 12.81 | 0.74× | 1.49× | 3/40 | 39/40 |
| self-spread-group | 13.88 | 22.46 | 14.62 | 0.95× | 1.46× | 10/40 | 39/40 |
| self-dict-exact | 2.84 | 5.80 | 2.72 | 1.02× | 2.12× | 22/40 | 39/40 |
| self-dict-group | 4.28 | 6.48 | 4.36 | 0.97× | 1.52× | 14/40 | 37/40 |
| short-collisions-exact | 4.13 | 3.95 | 4.12 | 1.02× | 1.00× | 22/40 | 18/40 |
| short-variable-exact | 4.89 | 5.76 | 4.94 | 1.03× | 1.19× | 23/40 | 27/40 |
| short-be3-exact | 2.09 | 4.27 | 2.02 | 1.03× | 2.10× | 25/40 | 40/40 |
| short-digits-exact | 3.31 | 4.69 | 3.20 | 0.98× | 1.44× | 19/40 | 38/40 |
| large-4-exact | 62.89 | 45.79 | 62.47 | 0.97× | 0.72× | 14/40 | 5/40 |
| large-17-group | 478.25 | 281.54 | 470.09 | 0.96× | 0.56× | 17/40 | 3/40 |
| large-27-exact | 1047.66 | 436.01 | 1010.54 | 0.99× | 0.42× | 18/40 | 2/40 |
| report-Q14-8 | 49.73 | 83.50 | 49.24 | 1.01× | 1.72× | 23/40 | 40/40 |
| report-Q15-8 | 50.23 | 61.99 | 51.56 | 0.96× | 1.20× | 16/40 | 35/40 |
| Q37 URL ranking | 30.26 | 61.82 | 29.76 | 1.01× | 2.11× | 22/40 | 39/40 |
| Q38 Title ranking | 13.58 | 35.33 | 13.58 | 1.00× | 2.67× | 20/40 | 40/40 |
| equal-none-small-exact | 3.95 | 4.10 | 4.06 | 0.99× | 1.02× | 18/40 | 24/40 |
| equal-none-small-group | 5.51 | 4.80 | 5.69 | 0.99× | 0.85× | 18/40 | 3/40 |
| equal-none-border-exact | 4.26 | 5.15 | 4.44 | 0.95× | 1.13× | 12/40 | 32/40 |
| equal-none-border-group | 6.79 | 5.51 | 6.71 | 1.02× | 0.84× | 23/40 | 7/40 |
| equal-none-medium-exact | 5.01 | 6.30 | 5.12 | 0.98× | 1.24× | 18/40 | 37/40 |
| equal-none-medium-group | 7.34 | 6.68 | 7.33 | 0.99× | 0.92× | 17/40 | 5/40 |
| equal-none-longer-exact | 8.12 | 11.83 | 8.35 | 0.98× | 1.41× | 18/40 | 39/40 |
| equal-none-longer-group | 9.39 | 11.72 | 9.47 | 1.00× | 1.23× | 20/40 | 37/40 |
| equal-snappy-small-exact | 4.32 | 4.47 | 4.32 | 0.99× | 1.05× | 18/40 | 24/40 |
| equal-snappy-small-group | 5.57 | 4.72 | 5.51 | 1.01× | 0.86× | 23/40 | 4/40 |
| equal-snappy-border-exact | 4.72 | 5.41 | 4.81 | 1.01× | 1.11× | 20/40 | 31/40 |
| equal-snappy-border-group | 6.64 | 5.24 | 6.50 | 1.00× | 0.79× | 19/40 | 0/40 |
| equal-snappy-medium-exact | 5.39 | 6.02 | 5.28 | 1.02× | 1.12× | 22/40 | 33/40 |
| equal-snappy-medium-group | 7.29 | 6.58 | 7.28 | 1.01× | 0.90× | 24/40 | 13/40 |
| equal-snappy-longer-exact | 8.59 | 11.86 | 8.44 | 0.99× | 1.39× | 18/40 | 39/40 |
| equal-snappy-longer-group | 10.28 | 11.89 | 10.09 | 1.00× | 1.15× | 19/40 | 33/40 |

[neighbor48-a](neighbor48-a.csv) · [neighbor48-b](neighbor48-b.csv)

