### gate-compact versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 16.24 | 24.57 | 22.30 | 0.72× | 1.05× | 2/15 | 10/15 |
| self-hot-group | 15.55 | 24.54 | 16.18 | 0.91× | 1.44× | 4/15 | 15/15 |
| self-dict-group | 4.72 | 8.04 | 4.79 | 0.94× | 1.62× | 6/15 | 15/15 |
| self-many-group | 56.25 | 48.20 | 56.92 | 0.98× | 0.84× | 6/15 | 1/15 |
| spread-dense-NONE-group | 19.02 | 23.40 | 26.14 | 0.73× | 0.91× | 3/15 | 5/15 |
| spread-sparse-SNAPPY-group | 9.60 | 13.83 | 9.11 | 1.01× | 1.50× | 8/15 | 14/15 |
| many-dense-NONE-group | 92.93 | 53.40 | 87.80 | 0.99× | 0.60× | 7/15 | 0/15 |
| top8 | 35.67 | 54.03 | 36.34 | 1.00× | 1.40× | 7/15 | 14/15 |
| phrases8 | 35.64 | 44.22 | 35.69 | 0.91× | 1.28× | 7/15 | 12/15 |

[slot46-check-a](slot46-check-a.csv)

