### neighbor-all versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 298.17 | 528.34 | 303.72 | 0.99× | 1.64× | 19/40 | 38/40 |
| Q13 phrase ranking | 311.58 | 513.17 | 333.04 | 0.97× | 1.60× | 18/40 | 35/40 |
| phrases8 | 30.89 | 42.75 | 31.03 | 1.01× | 1.37× | 21/40 | 37/40 |
| top8 | 36.66 | 44.86 | 35.22 | 1.06× | 1.31× | 29/40 | 40/40 |
| exact-Title-8 | 152.59 | 211.34 | 146.64 | 1.06× | 1.43× | 26/40 | 36/40 |
| exact-URL-8 | 131.37 | 170.11 | 126.21 | 1.00× | 1.38× | 20/40 | 35/40 |
| exact-Referer-8 | 136.27 | 181.21 | 127.11 | 1.04× | 1.40× | 23/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.65 | 6.91 | 1.68 | 1.00× | 4.15× | 22/40 | 40/40 |
| self-hot-exact | 10.17 | 21.78 | 7.74 | 1.30× | 2.72× | 39/40 | 40/40 |
| self-hot-group | 14.65 | 21.45 | 9.64 | 1.52× | 2.21× | 38/40 | 40/40 |
| self-many-exact | 34.78 | 47.09 | 38.08 | 0.89× | 1.19× | 8/40 | 28/40 |
| self-many-group | 54.18 | 55.06 | 62.58 | 0.92× | 0.87× | 10/40 | 10/40 |
| self-spread-exact | 9.70 | 19.83 | 13.57 | 0.70× | 1.42× | 1/40 | 40/40 |
| self-spread-group | 13.88 | 22.46 | 17.95 | 0.77× | 1.23× | 1/40 | 38/40 |
| self-dict-exact | 2.84 | 5.80 | 2.73 | 1.01× | 2.09× | 22/40 | 40/40 |
| self-dict-group | 4.28 | 6.48 | 4.22 | 0.99× | 1.52× | 18/40 | 40/40 |
| short-collisions-exact | 4.13 | 3.95 | 4.09 | 1.01× | 0.99× | 22/40 | 19/40 |
| short-variable-exact | 4.89 | 5.76 | 5.16 | 0.96× | 1.10× | 14/40 | 25/40 |
| short-be3-exact | 2.09 | 4.27 | 2.03 | 1.03× | 2.09× | 22/40 | 40/40 |
| short-digits-exact | 3.31 | 4.69 | 3.21 | 1.00× | 1.39× | 18/40 | 35/40 |
| large-4-exact | 62.89 | 45.79 | 64.68 | 0.97× | 0.72× | 17/40 | 4/40 |
| large-17-group | 478.25 | 281.54 | 489.60 | 0.95× | 0.55× | 15/40 | 5/40 |
| large-27-exact | 1047.66 | 436.01 | 1110.63 | 0.89× | 0.37× | 15/40 | 1/40 |
| report-Q14-8 | 49.73 | 83.50 | 48.15 | 1.01× | 1.74× | 23/40 | 39/40 |
| report-Q15-8 | 50.23 | 61.99 | 52.72 | 0.98× | 1.18× | 15/40 | 34/40 |
| Q37 URL ranking | 30.26 | 61.82 | 28.90 | 1.02× | 2.10× | 24/40 | 40/40 |
| Q38 Title ranking | 13.58 | 35.33 | 13.77 | 0.97× | 2.62× | 17/40 | 40/40 |
| equal-none-small-exact | 3.95 | 4.10 | 4.07 | 0.96× | 1.02× | 16/40 | 23/40 |
| equal-none-small-group | 5.51 | 4.80 | 5.54 | 0.98× | 0.85× | 19/40 | 4/40 |
| equal-none-border-exact | 4.26 | 5.15 | 4.38 | 0.98× | 1.14× | 17/40 | 34/40 |
| equal-none-border-group | 6.79 | 5.51 | 6.70 | 1.00× | 0.83× | 20/40 | 7/40 |
| equal-none-medium-exact | 5.01 | 6.30 | 5.05 | 0.99× | 1.25× | 19/40 | 35/40 |
| equal-none-medium-group | 7.34 | 6.68 | 7.19 | 1.02× | 0.94× | 21/40 | 8/40 |
| equal-none-longer-exact | 8.12 | 11.83 | 8.05 | 0.97× | 1.40× | 18/40 | 34/40 |
| equal-none-longer-group | 9.39 | 11.72 | 9.49 | 1.00× | 1.21× | 20/40 | 39/40 |
| equal-snappy-small-exact | 4.32 | 4.47 | 4.45 | 0.98× | 0.99× | 15/40 | 17/40 |
| equal-snappy-small-group | 5.57 | 4.72 | 5.56 | 0.99× | 0.84× | 19/40 | 6/40 |
| equal-snappy-border-exact | 4.72 | 5.41 | 4.82 | 1.02× | 1.17× | 22/40 | 33/40 |
| equal-snappy-border-group | 6.64 | 5.24 | 6.68 | 0.99× | 0.75× | 19/40 | 1/40 |
| equal-snappy-medium-exact | 5.39 | 6.02 | 5.31 | 1.02× | 1.14× | 22/40 | 33/40 |
| equal-snappy-medium-group | 7.29 | 6.58 | 7.36 | 1.01× | 0.88× | 21/40 | 7/40 |
| equal-snappy-longer-exact | 8.59 | 11.86 | 8.68 | 0.93× | 1.36× | 17/40 | 37/40 |
| equal-snappy-longer-group | 10.28 | 11.89 | 10.32 | 1.00× | 1.15× | 19/40 | 37/40 |

[neighbor48-a](neighbor48-a.csv) · [neighbor48-b](neighbor48-b.csv)

