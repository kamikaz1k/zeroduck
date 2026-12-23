### page-match versus page-order and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | page-order | DuckDB | Candidate | vs page-order | vs DuckDB | Wins vs page-order | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q6 distinct phrases | 283.82 | 427.35 | 253.61 | 1.05× | 1.63× | 4/6 | 6/6 |
| Q13 phrase ranking | 271.03 | 381.07 | 256.54 | 0.99× | 1.46× | 3/6 | 6/6 |
| report-Q14-100 | 415.83 | 862.14 | 419.35 | 0.95× | 1.93× | 2/6 | 6/6 |
| report-Q15-100 | 437.24 | 745.64 | 431.58 | 0.98× | 1.75× | 3/6 | 6/6 |
| Q37 URL ranking | 26.35 | 54.52 | 27.21 | 0.97× | 1.95× | 2/6 | 6/6 |
| Q38 Title ranking | 13.11 | 33.83 | 12.80 | 1.02× | 2.58× | 4/6 | 6/6 |
| exact-URL-8 | 109.14 | 133.09 | 105.79 | 1.01× | 1.25× | 3/6 | 6/6 |
| exact-Title-8 | 156.11 | 227.13 | 135.44 | 1.13× | 1.63× | 4/6 | 5/6 |
| exact-Referer-8 | 113.80 | 157.47 | 110.58 | 1.00× | 1.38× | 2/6 | 6/6 |
| self-hot-group | 13.20 | 19.04 | 13.13 | 0.98× | 1.45× | 2/6 | 6/6 |
| self-many-group | 46.91 | 55.22 | 45.46 | 1.06× | 1.22× | 4/6 | 5/6 |
| self-spread-group | 20.68 | 27.81 | 15.34 | 1.08× | 1.52× | 5/6 | 6/6 |
| short-variable-group | 5.89 | 6.64 | 5.64 | 0.95× | 1.16× | 2/6 | 4/6 |
| short-collisions-exact | 3.04 | 3.39 | 3.68 | 0.95× | 0.90× | 2/6 | 2/6 |
| mix-long | 19.18 | 18.64 | 18.66 | 1.09× | 1.03× | 4/6 | 3/6 |

[equal47-a](equal47-a.csv)

