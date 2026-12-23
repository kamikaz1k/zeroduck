### compact-rot versus gate-ready and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | gate-ready | DuckDB | Candidate | vs gate-ready | vs DuckDB | Wins vs gate-ready | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| self-spread-group | 17.28 | 25.04 | 16.91 | 1.03× | 1.54× | 17/30 | 29/30 |
| self-hot-group | 15.59 | 24.87 | 14.99 | 1.00× | 1.65× | 15/30 | 29/30 |
| self-dict-group | 4.75 | 7.74 | 4.93 | 1.00× | 1.59× | 16/30 | 30/30 |
| self-many-group | 57.67 | 52.22 | 56.35 | 1.01× | 0.91× | 16/30 | 5/30 |
| spread-dense-NONE-group | 19.38 | 23.35 | 18.67 | 1.02× | 1.25× | 18/30 | 28/30 |
| spread-sparse-SNAPPY-group | 9.56 | 13.82 | 9.28 | 1.06× | 1.45× | 19/30 | 30/30 |
| many-dense-NONE-group | 102.14 | 58.13 | 93.98 | 1.08× | 0.60× | 18/30 | 2/30 |
| top8 | 35.20 | 51.50 | 36.51 | 0.98× | 1.34× | 12/30 | 28/30 |
| phrases8 | 34.38 | 49.05 | 36.27 | 0.97× | 1.41× | 13/30 | 25/30 |

[slot46-check-a](slot46-check-a.csv) · [slot46-check-b](slot46-check-b.csv)

