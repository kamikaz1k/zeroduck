### keys-mix versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 30.97 | 18.08 | 27.15 | 1.22× | 0.70× | 13/16 | 0/16 |
| composite-hot | 5.47 | 6.87 | 5.84 | 0.95× | 1.17× | 3/16 | 16/16 |
| composite-one | 19.87 | 17.36 | 19.18 | 1.04× | 0.91× | 14/16 | 1/16 |
| composite-sparse | 6.31 | 6.11 | 6.15 | 1.02× | 0.99× | 11/16 | 8/16 |
| report-Q15-8 | 55.12 | 57.48 | 55.06 | 1.01× | 1.03× | 9/16 | 12/16 |
| distinct-wide | 16.41 | 21.58 | 16.86 | 0.93× | 1.31× | 4/16 | 15/16 |
| pairs-shuffled | 21.30 | 29.60 | 21.42 | 0.98× | 1.36× | 6/16 | 16/16 |

[mix46](mix46.csv)

