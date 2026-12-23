### gap-fast versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 292.68 | 475.81 | 293.85 | 0.99× | 1.55× | 6/12 | 10/12 |
| Q13 phrase ranking | 299.07 | 459.28 | 336.64 | 1.00× | 1.35× | 6/12 | 9/12 |
| report-Q14-100 | 481.50 | 1071.45 | 503.05 | 0.92× | 2.04× | 4/12 | 11/12 |
| report-Q15-100 | 472.90 | 754.04 | 468.18 | 0.98× | 1.43× | 5/12 | 10/12 |
| Q37 URL ranking | 30.82 | 62.11 | 30.04 | 1.00× | 2.04× | 6/12 | 12/12 |
| Q38 Title ranking | 13.45 | 35.99 | 13.17 | 1.06× | 2.52× | 10/12 | 12/12 |
| phrases8 | 29.33 | 38.47 | 29.48 | 0.98× | 1.34× | 5/12 | 12/12 |
| top8 | 36.01 | 46.33 | 34.44 | 1.09× | 1.31× | 10/12 | 12/12 |
| exact-URL-8 | 124.99 | 164.82 | 142.71 | 0.93× | 1.29× | 3/12 | 8/12 |
| exact-Title-8 | 138.58 | 202.83 | 146.00 | 0.93× | 1.36× | 4/12 | 10/12 |
| exact-Referer-8 | 121.56 | 175.45 | 142.21 | 0.99× | 1.39× | 5/12 | 10/12 |
| short-be3-group | 5.83 | 11.91 | 5.64 | 1.03× | 1.82× | 6/12 | 12/12 |
| short-be7-group | 4.97 | 6.53 | 4.48 | 1.11× | 1.42× | 8/12 | 12/12 |
| self-hot-group | 14.40 | 27.55 | 14.92 | 0.97× | 1.79× | 4/12 | 12/12 |
| self-many-group | 50.10 | 50.65 | 51.15 | 0.96× | 0.96× | 4/12 | 4/12 |
| self-spread-group | 17.29 | 25.31 | 15.91 | 0.98× | 1.60× | 6/12 | 12/12 |
| self-many-exact | 31.39 | 43.78 | 33.12 | 0.92× | 1.26× | 3/12 | 12/12 |
| short-collisions-exact | 3.18 | 3.37 | 3.22 | 1.04× | 0.99× | 7/12 | 6/12 |
| large-8-exact | 146.90 | 91.58 | 150.08 | 0.95× | 0.60× | 4/12 | 1/12 |
| large-17-group | 504.56 | 303.36 | 420.76 | 1.07× | 0.61× | 8/12 | 2/12 |

[gap47-a](gap47-a.csv)

