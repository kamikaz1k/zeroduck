### compact-rot versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| phrases8 | 34.36 | 50.00 | 36.00 | 0.94× | 1.47× | 5/15 | 13/15 |
| top8 | 33.85 | 47.87 | 35.66 | 0.94× | 1.34× | 6/15 | 13/15 |
| many-dense-NONE-group | 140.88 | 62.32 | 102.06 | 1.26× | 0.61× | 10/15 | 0/15 |
| spread-sparse-SNAPPY-group | 9.52 | 13.58 | 8.98 | 1.06× | 1.48× | 11/15 | 15/15 |
| spread-dense-NONE-group | 20.42 | 23.09 | 19.14 | 1.05× | 1.25× | 10/15 | 14/15 |
| self-many-group | 59.66 | 53.73 | 58.60 | 1.02× | 0.91× | 8/15 | 3/15 |
| self-dict-group | 4.77 | 7.22 | 4.93 | 0.98× | 1.50× | 7/15 | 15/15 |
| self-hot-group | 15.79 | 25.44 | 15.05 | 1.05× | 1.70× | 9/15 | 14/15 |
| self-spread-group | 25.59 | 30.92 | 28.79 | 1.07× | 1.56× | 9/15 | 14/15 |

[slot46-check-b](slot46-check-b.csv)

