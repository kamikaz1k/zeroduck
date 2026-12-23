### compact-rot versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 16.24 | 24.57 | 16.68 | 1.01× | 1.50× | 8/15 | 15/15 |
| self-hot-group | 15.55 | 24.54 | 14.93 | 0.98× | 1.62× | 6/15 | 15/15 |
| self-dict-group | 4.72 | 8.04 | 4.94 | 1.01× | 1.61× | 9/15 | 15/15 |
| self-many-group | 56.25 | 48.20 | 55.55 | 1.00× | 0.91× | 8/15 | 2/15 |
| spread-dense-NONE-group | 19.02 | 23.40 | 18.45 | 1.01× | 1.27× | 8/15 | 14/15 |
| spread-sparse-SNAPPY-group | 9.60 | 13.83 | 9.74 | 1.04× | 1.44× | 8/15 | 15/15 |
| many-dense-NONE-group | 92.93 | 53.40 | 88.58 | 1.00× | 0.60× | 8/15 | 2/15 |
| top8 | 35.67 | 54.03 | 38.91 | 0.98× | 1.34× | 6/15 | 15/15 |
| phrases8 | 35.64 | 44.22 | 36.30 | 1.02× | 1.36× | 8/15 | 12/15 |

[slot46-check-a](slot46-check-a.csv)

