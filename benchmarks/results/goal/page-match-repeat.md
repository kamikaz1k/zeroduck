### page-match versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 263.96 | 421.11 | 240.29 | 1.01× | 1.57× | 7/12 | 12/12 |
| Q13 phrase ranking | 280.17 | 434.10 | 277.75 | 0.95× | 1.49× | 5/12 | 12/12 |
| report-Q14-100 | 502.31 | 886.59 | 436.50 | 1.09× | 1.93× | 6/12 | 12/12 |
| report-Q15-100 | 423.30 | 628.93 | 400.82 | 1.03× | 1.59× | 8/12 | 12/12 |
| Q37 URL ranking | 26.21 | 56.76 | 26.98 | 0.97× | 2.02× | 4/12 | 12/12 |
| Q38 Title ranking | 12.90 | 32.50 | 12.77 | 1.03× | 2.60× | 9/12 | 12/12 |
| exact-URL-8 | 106.46 | 134.99 | 105.79 | 1.01× | 1.27× | 6/12 | 12/12 |
| exact-Title-8 | 130.52 | 212.59 | 121.57 | 1.05× | 1.53× | 10/12 | 11/12 |
| exact-Referer-8 | 113.80 | 149.29 | 112.56 | 1.00× | 1.38× | 5/12 | 11/12 |
| self-hot-group | 14.82 | 22.60 | 13.82 | 0.99× | 1.47× | 5/12 | 12/12 |
| self-many-group | 50.15 | 51.59 | 50.12 | 0.99× | 1.06× | 6/12 | 7/12 |
| self-spread-group | 13.56 | 19.90 | 13.47 | 1.00× | 1.46× | 8/12 | 12/12 |
| short-variable-group | 6.66 | 7.23 | 6.88 | 0.99× | 1.06× | 6/12 | 8/12 |
| short-collisions-exact | 2.96 | 3.28 | 3.37 | 0.98× | 1.05× | 5/12 | 6/12 |
| mix-long | 18.40 | 16.32 | 18.71 | 0.96× | 0.90× | 4/12 | 3/12 |

[equal47-a](equal47-a.csv) · [equal47-b](equal47-b.csv)

