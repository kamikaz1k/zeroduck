### compact-page versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 17.28 | 25.04 | 20.94 | 0.99× | 1.50× | 14/30 | 26/30 |
| self-hot-group | 15.59 | 24.87 | 13.38 | 1.18× | 1.88× | 25/30 | 30/30 |
| self-dict-group | 4.75 | 7.74 | 5.13 | 0.96× | 1.52× | 8/30 | 30/30 |
| self-many-group | 57.67 | 52.22 | 62.25 | 0.92× | 0.81× | 11/30 | 4/30 |
| spread-dense-NONE-group | 19.38 | 23.35 | 20.81 | 1.00× | 1.23× | 15/30 | 20/30 |
| spread-sparse-SNAPPY-group | 9.56 | 13.82 | 9.37 | 1.05× | 1.47× | 20/30 | 30/30 |
| many-dense-NONE-group | 102.14 | 58.13 | 98.40 | 1.04× | 0.57× | 17/30 | 1/30 |
| top8 | 35.20 | 51.50 | 38.34 | 0.97× | 1.31× | 11/30 | 25/30 |
| phrases8 | 34.38 | 49.05 | 39.56 | 0.92× | 1.29× | 13/30 | 23/30 |

[slot46-check-a](slot46-check-a.csv) · [slot46-check-b](slot46-check-b.csv)

