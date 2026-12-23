### compact-page versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 34.36 | 50.00 | 40.35 | 0.87× | 1.28× | 4/15 | 11/15 |
| top8 | 33.85 | 47.87 | 38.11 | 0.92× | 1.28× | 5/15 | 11/15 |
| many-dense-NONE-group | 140.88 | 62.32 | 106.97 | 1.06× | 0.55× | 10/15 | 0/15 |
| spread-sparse-SNAPPY-group | 9.52 | 13.58 | 9.09 | 1.05× | 1.47× | 10/15 | 15/15 |
| spread-dense-NONE-group | 20.42 | 23.09 | 19.73 | 1.03× | 1.23× | 10/15 | 13/15 |
| self-many-group | 59.66 | 53.73 | 68.70 | 0.85× | 0.79× | 4/15 | 2/15 |
| self-dict-group | 4.77 | 7.22 | 4.96 | 0.96× | 1.45× | 4/15 | 15/15 |
| self-hot-group | 15.79 | 25.44 | 13.36 | 1.17× | 1.99× | 12/15 | 15/15 |
| self-spread-group | 25.59 | 30.92 | 25.80 | 0.98× | 1.66× | 6/15 | 13/15 |

[slot46-check-b](slot46-check-b.csv)

