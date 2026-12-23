### gap-flush versus gap-fast and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | gap-fast | DuckDB | Candidate | vs gap-fast | vs DuckDB | Wins vs gap-fast | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 260.15 | 438.98 | 265.77 | 1.03× | 1.69× | 3/6 | 6/6 |
| Q13 phrase ranking | 249.53 | 472.39 | 331.83 | 0.75× | 1.34× | 2/6 | 4/6 |
| report-Q14-100 | 469.25 | 967.20 | 545.69 | 0.98× | 2.13× | 3/6 | 6/6 |
| report-Q15-100 | 390.87 | 555.41 | 414.71 | 0.99× | 1.34× | 3/6 | 6/6 |
| Q37 URL ranking | 27.98 | 59.11 | 27.67 | 0.99× | 2.09× | 3/6 | 6/6 |
| Q38 Title ranking | 12.82 | 33.75 | 13.20 | 0.99× | 2.61× | 3/6 | 6/6 |
| phrases8 | 28.07 | 37.17 | 28.57 | 0.98× | 1.25× | 2/6 | 6/6 |
| top8 | 32.53 | 39.62 | 32.50 | 1.01× | 1.21× | 4/6 | 6/6 |
| exact-URL-8 | 113.67 | 152.29 | 122.10 | 1.01× | 1.33× | 3/6 | 6/6 |
| exact-Title-8 | 122.56 | 178.49 | 127.90 | 0.93× | 1.34× | 2/6 | 6/6 |
| exact-Referer-8 | 142.48 | 208.31 | 165.00 | 0.81× | 1.16× | 3/6 | 3/6 |
| short-be3-group | 2.75 | 4.24 | 2.89 | 0.99× | 1.46× | 2/6 | 6/6 |
| short-be7-group | 2.62 | 3.75 | 2.60 | 1.04× | 1.42× | 4/6 | 6/6 |
| self-hot-group | 12.86 | 18.22 | 13.48 | 0.97× | 1.36× | 1/6 | 6/6 |
| self-many-group | 54.31 | 49.70 | 56.00 | 0.99× | 0.89× | 2/6 | 2/6 |
| self-spread-group | 13.34 | 21.50 | 12.83 | 1.01× | 1.57× | 3/6 | 6/6 |
| self-many-exact | 42.79 | 42.85 | 32.60 | 1.16× | 1.39× | 5/6 | 5/6 |
| short-collisions-exact | 2.61 | 3.15 | 2.64 | 0.98× | 1.19× | 3/6 | 6/6 |
| large-8-exact | 169.53 | 84.83 | 135.29 | 1.08× | 0.61× | 3/6 | 0/6 |
| large-17-group | 392.34 | 243.34 | 450.59 | 0.90× | 0.55× | 1/6 | 0/6 |

[seal47-a](seal47-a.csv)

