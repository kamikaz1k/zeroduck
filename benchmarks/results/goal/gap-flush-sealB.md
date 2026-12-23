### gap-flush versus gap-fast and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | gap-fast | DuckDB | Candidate | vs gap-fast | vs DuckDB | Wins vs gap-fast | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| large-17-group | 596.91 | 253.06 | 415.07 | 1.19× | 0.64× | 6/6 | 1/6 |
| large-8-exact | 123.28 | 76.72 | 121.22 | 1.02× | 0.64× | 3/6 | 0/6 |
| short-collisions-exact | 2.64 | 2.99 | 2.65 | 1.02× | 1.10× | 4/6 | 4/6 |
| self-many-exact | 27.52 | 35.85 | 27.64 | 1.01× | 1.30× | 4/6 | 6/6 |
| self-spread-group | 14.43 | 22.31 | 15.08 | 0.97× | 1.50× | 2/6 | 6/6 |
| self-many-group | 48.34 | 40.18 | 48.50 | 0.99× | 0.88× | 3/6 | 0/6 |
| self-hot-group | 14.29 | 21.09 | 14.64 | 0.98× | 1.42× | 2/6 | 6/6 |
| short-be7-group | 3.68 | 6.04 | 3.79 | 0.97× | 1.67× | 2/6 | 6/6 |
| short-be3-group | 3.33 | 5.02 | 3.31 | 1.03× | 1.43× | 5/6 | 6/6 |
| exact-Referer-8 | 106.76 | 147.40 | 111.29 | 0.98× | 1.32× | 1/6 | 6/6 |
| exact-Title-8 | 122.40 | 173.40 | 124.47 | 0.96× | 1.35× | 2/6 | 5/6 |
| exact-URL-8 | 135.34 | 157.73 | 166.22 | 1.04× | 1.03× | 4/6 | 4/6 |
| top8 | 33.33 | 40.84 | 32.86 | 1.02× | 1.26× | 6/6 | 6/6 |
| phrases8 | 29.00 | 38.63 | 29.92 | 0.99× | 1.28× | 3/6 | 6/6 |
| Q38 Title ranking | 14.86 | 38.23 | 15.11 | 0.95× | 2.51× | 2/6 | 6/6 |
| Q37 URL ranking | 26.82 | 55.45 | 27.08 | 1.03× | 2.04× | 4/6 | 6/6 |
| report-Q15-100 | 688.98 | 820.37 | 498.24 | 1.43× | 1.60× | 5/6 | 6/6 |
| report-Q14-100 | 498.45 | 1047.13 | 429.81 | 1.10× | 2.31× | 5/6 | 6/6 |
| Q13 phrase ranking | 263.02 | 401.02 | 281.60 | 0.93× | 1.45× | 2/6 | 5/6 |
| Q6 distinct phrases | 262.58 | 421.19 | 286.55 | 0.87× | 1.56× | 2/6 | 6/6 |

[seal47-b](seal47-b.csv)

