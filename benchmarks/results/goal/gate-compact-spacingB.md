### gate-compact versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 34.36 | 50.00 | 38.40 | 0.79× | 1.37× | 3/15 | 13/15 |
| top8 | 33.85 | 47.87 | 35.66 | 1.03× | 1.35× | 9/15 | 15/15 |
| many-dense-NONE-group | 140.88 | 62.32 | 107.80 | 1.03× | 0.58× | 10/15 | 0/15 |
| spread-sparse-SNAPPY-group | 9.52 | 13.58 | 9.23 | 1.05× | 1.46× | 10/15 | 15/15 |
| spread-dense-NONE-group | 20.42 | 23.09 | 21.18 | 0.98× | 1.21× | 6/15 | 12/15 |
| self-many-group | 59.66 | 53.73 | 55.82 | 1.03× | 0.95× | 11/15 | 5/15 |
| self-dict-group | 4.77 | 7.22 | 4.80 | 0.97× | 1.52× | 6/15 | 15/15 |
| self-hot-group | 15.79 | 25.44 | 15.61 | 1.01× | 1.62× | 9/15 | 15/15 |
| self-spread-group | 25.59 | 30.92 | 28.25 | 0.91× | 1.28× | 3/15 | 13/15 |

[slot46-check-b](slot46-check-b.csv)

