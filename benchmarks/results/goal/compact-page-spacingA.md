### compact-page versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 16.24 | 24.57 | 19.31 | 1.08× | 1.35× | 8/15 | 13/15 |
| self-hot-group | 15.55 | 24.54 | 13.46 | 1.19× | 1.84× | 13/15 | 15/15 |
| self-dict-group | 4.72 | 8.04 | 5.18 | 0.96× | 1.56× | 4/15 | 15/15 |
| self-many-group | 56.25 | 48.20 | 55.91 | 1.00× | 0.86× | 7/15 | 2/15 |
| spread-dense-NONE-group | 19.02 | 23.40 | 23.33 | 0.82× | 0.99× | 5/15 | 7/15 |
| spread-sparse-SNAPPY-group | 9.60 | 13.83 | 9.95 | 1.05× | 1.46× | 10/15 | 15/15 |
| many-dense-NONE-group | 92.93 | 53.40 | 94.53 | 0.99× | 0.59× | 7/15 | 1/15 |
| top8 | 35.67 | 54.03 | 38.73 | 0.98× | 1.35× | 6/15 | 14/15 |
| phrases8 | 35.64 | 44.22 | 33.92 | 1.07× | 1.33× | 9/15 | 12/15 |

[slot46-check-a](slot46-check-a.csv)

