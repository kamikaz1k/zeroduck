### rank-head versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q13 phrase ranking | 296.09 | 426.20 | 285.22 | 1.05× | 1.47× | 8/12 | 12/12 |
| Q37 URL ranking | 27.33 | 59.36 | 28.16 | 0.99× | 2.01× | 5/12 | 11/12 |
| Q38 Title ranking | 16.39 | 38.01 | 15.81 | 0.96× | 2.20× | 5/12 | 12/12 |
| top8 | 34.12 | 40.52 | 33.34 | 1.02× | 1.24× | 9/12 | 12/12 |
| self-hot-group | 13.35 | 19.14 | 14.29 | 0.96× | 1.34× | 4/12 | 12/12 |
| self-dict-group | 4.28 | 6.32 | 4.22 | 1.01× | 1.57× | 7/12 | 12/12 |
| self-spread-group | 13.80 | 19.85 | 13.01 | 0.96× | 1.53× | 4/12 | 12/12 |
| self-many-group | 61.17 | 51.25 | 56.33 | 1.06× | 0.87× | 8/12 | 3/12 |
| equal-none-border-group | 6.12 | 5.35 | 5.93 | 1.01× | 0.88× | 6/12 | 1/12 |
| equal-snappy-medium-group | 6.80 | 6.45 | 6.64 | 1.02× | 0.86× | 8/12 | 4/12 |
| equal-none-longer-group | 10.22 | 13.96 | 9.36 | 0.98× | 1.21× | 3/12 | 12/12 |
| short-be16-group | 5.88 | 4.37 | 5.65 | 1.04× | 0.79× | 7/12 | 0/12 |
| short-collisions-group | 3.73 | 3.25 | 3.78 | 0.99× | 0.86× | 4/12 | 1/12 |
| many-dense-SNAPPY-group | 87.24 | 47.67 | 86.50 | 0.96× | 0.57× | 6/12 | 0/12 |
| URL-sparse-SNAPPY-group | 30.06 | 39.76 | 32.06 | 1.00× | 1.23× | 6/12 | 10/12 |
| Title-dense-SNAPPY-group | 84.44 | 109.53 | 94.38 | 0.90× | 1.03× | 4/12 | 7/12 |
| large-17-group | 406.88 | 226.58 | 379.66 | 1.05× | 0.57× | 8/12 | 0/12 |
| Q6 distinct phrases | 248.72 | 372.11 | 247.61 | 1.00× | 1.54× | 5/12 | 11/12 |
| report-Q14-100 | 420.89 | 837.50 | 380.08 | 1.07× | 2.18× | 9/12 | 12/12 |
| report-Q15-100 | 380.44 | 645.29 | 398.04 | 1.04× | 1.58× | 7/12 | 12/12 |
| report-Q9-8 | 26.26 | 32.48 | 26.12 | 1.00× | 1.19× | 6/12 | 12/12 |
| exact-URL-8 | 112.63 | 154.28 | 112.12 | 0.98× | 1.30× | 5/12 | 11/12 |
| users8 | 9.64 | 22.38 | 8.87 | 1.09× | 2.60× | 12/12 | 12/12 |

[head48-a](head48-a.csv)

