### rank-head versus v47 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

Each engine occupied each position equally often. Every distinct ordered pair of engines occurred equally often across consecutive calls, including at round boundaries.

| Case | v47 | DuckDB | Candidate | vs v47 | vs DuckDB | Wins vs v47 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| users8 | 9.47 | 23.75 | 9.60 | 1.00× | 2.46× | 6/12 | 12/12 |
| exact-URL-8 | 114.23 | 155.32 | 114.46 | 1.06× | 1.33× | 7/12 | 11/12 |
| report-Q9-8 | 28.22 | 35.86 | 27.96 | 1.02× | 1.22× | 7/12 | 12/12 |
| report-Q15-100 | 353.25 | 599.84 | 357.00 | 1.05× | 1.61× | 8/12 | 11/12 |
| report-Q14-100 | 788.91 | 1451.92 | 733.24 | 0.92× | 1.98× | 5/12 | 10/12 |
| Q6 distinct phrases | 261.34 | 493.60 | 266.70 | 1.00× | 1.65× | 6/12 | 11/12 |
| large-17-group | 493.36 | 295.60 | 467.69 | 0.95× | 0.65× | 5/12 | 1/12 |
| Title-dense-SNAPPY-group | 84.41 | 89.99 | 83.84 | 0.98× | 1.13× | 5/12 | 10/12 |
| URL-sparse-SNAPPY-group | 31.13 | 35.88 | 29.46 | 1.05× | 1.21× | 8/12 | 12/12 |
| many-dense-SNAPPY-group | 83.77 | 59.23 | 88.56 | 0.95× | 0.62× | 4/12 | 1/12 |
| short-collisions-group | 4.18 | 3.30 | 3.92 | 1.03× | 0.82× | 7/12 | 0/12 |
| short-be16-group | 6.47 | 5.51 | 6.80 | 0.92× | 0.79× | 3/12 | 1/12 |
| equal-none-longer-group | 8.94 | 11.52 | 9.00 | 1.01× | 1.26× | 6/12 | 12/12 |
| equal-snappy-medium-group | 6.67 | 5.92 | 6.83 | 0.98× | 0.86× | 4/12 | 1/12 |
| equal-none-border-group | 10.18 | 6.89 | 8.80 | 1.09× | 0.90× | 7/12 | 2/12 |
| self-many-group | 53.11 | 49.34 | 56.90 | 0.92× | 0.85× | 4/12 | 2/12 |
| self-spread-group | 17.01 | 27.57 | 17.51 | 0.93× | 1.51× | 5/12 | 12/12 |
| self-dict-group | 5.61 | 9.11 | 5.12 | 0.98× | 1.68× | 4/12 | 11/12 |
| self-hot-group | 16.00 | 28.10 | 15.24 | 1.03× | 1.68× | 8/12 | 12/12 |
| top8 | 36.35 | 49.53 | 34.33 | 1.04× | 1.31× | 7/12 | 12/12 |
| Q38 Title ranking | 13.71 | 35.02 | 13.58 | 1.01× | 2.52× | 7/12 | 12/12 |
| Q37 URL ranking | 30.55 | 57.14 | 28.70 | 1.03× | 2.01× | 8/12 | 12/12 |
| Q13 phrase ranking | 290.92 | 508.32 | 317.66 | 0.93× | 1.54× | 4/12 | 11/12 |

[head48-b](head48-b.csv)

