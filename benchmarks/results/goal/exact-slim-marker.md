### exact-slim versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.18 | 418.46 | 243.51 | 1.01× | 1.64× | 21/40 | 39/40 |
| Q13 phrase ranking | 267.60 | 423.75 | 255.19 | 1.03× | 1.62× | 26/40 | 38/40 |
| report-Q15-100 | 378.26 | 626.55 | 372.64 | 0.96× | 1.61× | 14/40 | 37/40 |
| Q5 distinct users | 110.23 | 312.22 | 108.47 | 1.04× | 2.93× | 24/40 | 40/40 |
| phrases8 | 28.98 | 37.18 | 28.16 | 1.02× | 1.31× | 33/40 | 40/40 |
| top8 | 33.16 | 42.32 | 33.78 | 0.99× | 1.24× | 15/40 | 37/40 |
| exact-Title-8 | 122.87 | 175.05 | 126.10 | 0.97× | 1.36× | 15/40 | 39/40 |
| exact-URL-8 | 117.02 | 173.30 | 120.43 | 1.01× | 1.35× | 21/40 | 33/40 |
| exact-Referer-8 | 117.43 | 154.73 | 120.56 | 1.01× | 1.31× | 22/40 | 35/40 |
| exact-MobilePhoneModel-8 | 1.33 | 5.71 | 1.37 | 0.98× | 4.11× | 16/40 | 40/40 |
| self-hot-exact | 8.78 | 18.18 | 9.36 | 1.00× | 2.00× | 20/40 | 40/40 |
| self-many-exact | 28.27 | 36.30 | 29.92 | 0.97× | 1.26× | 16/40 | 36/40 |
| self-dict-exact | 2.46 | 5.16 | 2.45 | 1.01× | 2.16× | 21/40 | 40/40 |
| self-spread-exact | 8.71 | 17.78 | 8.72 | 1.00× | 2.04× | 17/40 | 40/40 |
| short-variable-exact | 4.11 | 4.87 | 4.09 | 1.00× | 1.21× | 21/40 | 35/40 |
| short-be2-exact | 1.53 | 3.78 | 1.67 | 1.00× | 2.30× | 20/40 | 40/40 |
| short-le3-exact | 1.65 | 3.83 | 1.59 | 1.02× | 2.35× | 23/40 | 40/40 |
| short-be16-exact | 4.91 | 4.18 | 4.90 | 1.04× | 0.87× | 25/40 | 5/40 |
| short-digits-exact | 2.60 | 3.85 | 2.67 | 0.97× | 1.43× | 17/40 | 39/40 |
| short-collisions-exact | 2.56 | 3.05 | 2.54 | 1.01× | 1.17× | 23/40 | 35/40 |
| equal-none-small-exact | 3.62 | 3.99 | 3.62 | 0.99× | 1.09× | 19/40 | 34/40 |
| equal-none-border-exact | 3.84 | 4.27 | 3.88 | 1.02× | 1.11× | 25/40 | 33/40 |
| equal-none-medium-exact | 4.83 | 5.75 | 4.78 | 1.01× | 1.23× | 22/40 | 40/40 |
| equal-none-longer-exact | 7.05 | 10.24 | 7.08 | 1.00× | 1.44× | 17/40 | 40/40 |
| equal-snappy-small-exact | 3.99 | 4.37 | 4.08 | 1.00× | 1.04× | 20/40 | 24/40 |
| equal-snappy-medium-exact | 4.94 | 5.94 | 5.04 | 1.00× | 1.20× | 19/40 | 36/40 |
| equal-snappy-longer-exact | 7.35 | 10.78 | 7.38 | 1.01× | 1.41× | 21/40 | 40/40 |
| large-4-exact | 51.53 | 40.02 | 51.44 | 1.02× | 0.79× | 24/40 | 3/40 |
| large-12-exact | 229.98 | 124.97 | 228.15 | 1.02× | 0.54× | 25/40 | 3/40 |
| large-17-exact | 376.56 | 207.19 | 358.23 | 1.07× | 0.57× | 27/40 | 0/40 |
| Q37 URL ranking | 27.57 | 60.52 | 27.07 | 1.01× | 2.17× | 21/40 | 40/40 |

[marker48-a](marker48-a.csv) · [marker48-b](marker48-b.csv)

