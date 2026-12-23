### keys-cache versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| composite-wide | 30.97 | 18.08 | 36.11 | 0.83× | 0.50× | 3/16 | 0/16 |
| composite-hot | 5.47 | 6.87 | 5.73 | 0.96× | 1.16× | 5/16 | 14/16 |
| composite-one | 19.87 | 17.36 | 19.47 | 1.01× | 0.90× | 11/16 | 0/16 |
| composite-sparse | 6.31 | 6.11 | 6.18 | 1.01× | 0.98× | 9/16 | 7/16 |
| report-Q15-8 | 55.12 | 57.48 | 54.42 | 1.01× | 1.02× | 10/16 | 10/16 |
| distinct-wide | 16.41 | 21.58 | 16.04 | 1.08× | 1.35× | 9/16 | 14/16 |
| pairs-shuffled | 21.30 | 29.60 | 21.62 | 1.00× | 1.36× | 8/16 | 15/16 |

[mix46](mix46.csv)

