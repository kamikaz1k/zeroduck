### page-match versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| mix-long | 17.33 | 16.32 | 19.45 | 0.86× | 0.85× | 0/6 | 0/6 |
| short-collisions-exact | 2.95 | 3.28 | 2.98 | 1.07× | 1.17× | 3/6 | 4/6 |
| short-variable-group | 8.37 | 8.20 | 8.42 | 1.12× | 1.05× | 4/6 | 4/6 |
| self-spread-group | 12.27 | 19.19 | 12.99 | 0.98× | 1.46× | 3/6 | 6/6 |
| self-many-group | 52.34 | 46.98 | 53.87 | 0.97× | 0.91× | 2/6 | 2/6 |
| self-hot-group | 19.37 | 32.63 | 17.87 | 1.01× | 1.84× | 3/6 | 6/6 |
| exact-Referer-8 | 115.31 | 148.73 | 118.76 | 1.00× | 1.35× | 3/6 | 5/6 |
| exact-Title-8 | 117.05 | 164.07 | 111.87 | 1.05× | 1.43× | 6/6 | 6/6 |
| exact-URL-8 | 105.65 | 137.61 | 109.18 | 0.98× | 1.29× | 3/6 | 6/6 |
| Q38 Title ranking | 12.73 | 32.16 | 12.62 | 1.04× | 2.60× | 5/6 | 6/6 |
| Q37 URL ranking | 26.05 | 58.39 | 26.37 | 0.98× | 2.21× | 2/6 | 6/6 |
| report-Q15-100 | 401.60 | 589.96 | 381.15 | 1.04× | 1.49× | 5/6 | 6/6 |
| report-Q14-100 | 571.70 | 916.39 | 455.26 | 1.24× | 1.90× | 4/6 | 6/6 |
| Q13 phrase ranking | 280.17 | 510.19 | 311.45 | 0.90× | 1.66× | 2/6 | 6/6 |
| Q6 distinct phrases | 246.64 | 367.56 | 240.29 | 0.99× | 1.56× | 3/6 | 6/6 |

[equal47-b](equal47-b.csv)

