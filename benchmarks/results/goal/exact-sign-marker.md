### exact-sign versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 250.18 | 418.46 | 249.48 | 1.03× | 1.63× | 24/40 | 40/40 |
| Q13 phrase ranking | 267.60 | 423.75 | 267.36 | 1.00× | 1.57× | 20/40 | 39/40 |
| report-Q15-100 | 378.26 | 626.55 | 374.24 | 0.97× | 1.66× | 17/40 | 38/40 |
| Q5 distinct users | 110.23 | 312.22 | 108.39 | 1.02× | 2.89× | 22/40 | 40/40 |
| phrases8 | 28.98 | 37.18 | 27.82 | 1.03× | 1.33× | 29/40 | 40/40 |
| top8 | 33.16 | 42.32 | 33.18 | 1.00× | 1.25× | 18/40 | 40/40 |
| exact-Title-8 | 122.87 | 175.05 | 124.92 | 0.99× | 1.42× | 16/40 | 38/40 |
| exact-URL-8 | 117.02 | 173.30 | 113.04 | 1.02× | 1.43× | 25/40 | 39/40 |
| exact-Referer-8 | 117.43 | 154.73 | 112.21 | 1.03× | 1.35× | 26/40 | 36/40 |
| exact-MobilePhoneModel-8 | 1.33 | 5.71 | 1.39 | 1.00× | 4.12× | 19/40 | 40/40 |
| self-hot-exact | 8.78 | 18.18 | 8.97 | 1.00× | 1.98× | 22/40 | 40/40 |
| self-many-exact | 28.27 | 36.30 | 28.82 | 0.99× | 1.25× | 15/40 | 37/40 |
| self-dict-exact | 2.46 | 5.16 | 2.48 | 0.98× | 2.09× | 18/40 | 40/40 |
| self-spread-exact | 8.71 | 17.78 | 8.68 | 1.00× | 2.03× | 19/40 | 40/40 |
| short-variable-exact | 4.11 | 4.87 | 4.02 | 1.02× | 1.25× | 22/40 | 36/40 |
| short-be2-exact | 1.53 | 3.78 | 1.65 | 1.03× | 2.37× | 23/40 | 40/40 |
| short-le3-exact | 1.65 | 3.83 | 1.61 | 1.03× | 2.32× | 24/40 | 40/40 |
| short-be16-exact | 4.91 | 4.18 | 4.81 | 1.05× | 0.88× | 25/40 | 6/40 |
| short-digits-exact | 2.60 | 3.85 | 2.71 | 0.97× | 1.42× | 15/40 | 39/40 |
| short-collisions-exact | 2.56 | 3.05 | 2.62 | 1.00× | 1.14× | 20/40 | 34/40 |
| equal-none-small-exact | 3.62 | 3.99 | 3.72 | 0.98× | 1.08× | 18/40 | 33/40 |
| equal-none-border-exact | 3.84 | 4.27 | 3.84 | 0.99× | 1.09× | 20/40 | 32/40 |
| equal-none-medium-exact | 4.83 | 5.75 | 4.63 | 1.03× | 1.24× | 23/40 | 38/40 |
| equal-none-longer-exact | 7.05 | 10.24 | 7.06 | 1.00× | 1.43× | 19/40 | 39/40 |
| equal-snappy-small-exact | 3.99 | 4.37 | 4.00 | 1.00× | 1.07× | 20/40 | 25/40 |
| equal-snappy-medium-exact | 4.94 | 5.94 | 4.93 | 1.02× | 1.22× | 23/40 | 33/40 |
| equal-snappy-longer-exact | 7.35 | 10.78 | 7.48 | 0.99× | 1.38× | 20/40 | 39/40 |
| large-4-exact | 51.53 | 40.02 | 51.31 | 1.04× | 0.78× | 26/40 | 4/40 |
| large-12-exact | 229.98 | 124.97 | 228.62 | 0.99× | 0.54× | 20/40 | 1/40 |
| large-17-exact | 376.56 | 207.19 | 373.30 | 1.02× | 0.51× | 23/40 | 0/40 |
| Q37 URL ranking | 27.57 | 60.52 | 26.84 | 1.00× | 2.21× | 20/40 | 39/40 |

[marker48-a](marker48-a.csv) · [marker48-b](marker48-b.csv)

