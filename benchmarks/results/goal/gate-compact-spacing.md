### gate-compact versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 17.28 | 25.04 | 24.01 | 0.78× | 1.25× | 5/30 | 23/30 |
| self-hot-group | 15.59 | 24.87 | 15.79 | 0.96× | 1.55× | 13/30 | 30/30 |
| self-dict-group | 4.75 | 7.74 | 4.80 | 0.95× | 1.57× | 12/30 | 30/30 |
| self-many-group | 57.67 | 52.22 | 56.60 | 1.01× | 0.88× | 17/30 | 6/30 |
| spread-dense-NONE-group | 19.38 | 23.35 | 24.42 | 0.82× | 1.04× | 9/30 | 17/30 |
| spread-sparse-SNAPPY-group | 9.56 | 13.82 | 9.19 | 1.03× | 1.48× | 18/30 | 29/30 |
| many-dense-NONE-group | 102.14 | 58.13 | 102.46 | 1.02× | 0.58× | 17/30 | 0/30 |
| top8 | 35.20 | 51.50 | 35.79 | 1.01× | 1.35× | 16/30 | 29/30 |
| phrases8 | 34.38 | 49.05 | 37.60 | 0.88× | 1.28× | 10/30 | 25/30 |

[slot46-check-a](slot46-check-a.csv) · [slot46-check-b](slot46-check-b.csv)

