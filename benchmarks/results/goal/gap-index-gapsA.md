### gap-index versus v46 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v46 | DuckDB | Candidate | vs v46 | vs DuckDB | Wins vs v46 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 292.68 | 475.81 | 294.69 | 0.99× | 1.57× | 6/12 | 12/12 |
| Q13 phrase ranking | 299.07 | 459.28 | 323.58 | 0.98× | 1.43× | 5/12 | 9/12 |
| report-Q14-100 | 481.50 | 1071.45 | 570.91 | 0.90× | 1.83× | 3/12 | 12/12 |
| report-Q15-100 | 472.90 | 754.04 | 475.80 | 1.01× | 1.42× | 7/12 | 11/12 |
| Q37 URL ranking | 30.82 | 62.11 | 29.47 | 0.98× | 2.03× | 6/12 | 11/12 |
| Q38 Title ranking | 13.45 | 35.99 | 13.28 | 1.03× | 2.61× | 9/12 | 12/12 |
| phrases8 | 29.33 | 38.47 | 30.29 | 1.00× | 1.29× | 6/12 | 12/12 |
| top8 | 36.01 | 46.33 | 33.25 | 1.06× | 1.35× | 9/12 | 11/12 |
| exact-URL-8 | 124.99 | 164.82 | 130.18 | 0.98× | 1.31× | 6/12 | 10/12 |
| exact-Title-8 | 138.58 | 202.83 | 144.31 | 1.06× | 1.54× | 9/12 | 12/12 |
| exact-Referer-8 | 121.56 | 175.45 | 120.08 | 0.99× | 1.40× | 5/12 | 10/12 |
| short-be3-group | 5.83 | 11.91 | 7.12 | 0.72× | 1.21× | 4/12 | 9/12 |
| short-be7-group | 4.97 | 6.53 | 4.32 | 1.25× | 1.57× | 9/12 | 12/12 |
| self-hot-group | 14.40 | 27.55 | 15.76 | 0.99× | 1.95× | 6/12 | 12/12 |
| self-many-group | 50.10 | 50.65 | 52.16 | 1.00× | 0.95× | 6/12 | 4/12 |
| self-spread-group | 17.29 | 25.31 | 16.83 | 1.09× | 1.68× | 8/12 | 12/12 |
| self-many-exact | 31.39 | 43.78 | 32.17 | 0.97× | 1.30× | 3/12 | 11/12 |
| short-collisions-exact | 3.18 | 3.37 | 3.70 | 0.93× | 0.95× | 4/12 | 5/12 |
| large-8-exact | 146.90 | 91.58 | 153.86 | 0.91× | 0.64× | 4/12 | 1/12 |
| large-17-group | 504.56 | 303.36 | 524.63 | 0.95× | 0.56× | 5/12 | 0/12 |

[gap47-a](gap47-a.csv)

