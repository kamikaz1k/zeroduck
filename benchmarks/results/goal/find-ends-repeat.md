### find-ends versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 488.92 | 1382.09 | 432.68 | 1.10× | 2.88× | 7/10 | 10/10 |
| find-utf8 | 61.50 | 601.23 | 75.55 | 0.95× | 8.49× | 4/10 | 10/10 |
| find-title | 63.06 | 292.35 | 60.77 | 0.99× | 4.58× | 4/10 | 10/10 |
| find-encoded | 38.00 | 116.79 | 38.81 | 1.01× | 3.00× | 6/10 | 10/10 |
| find-rare | 37.63 | 132.12 | 39.10 | 0.99× | 3.27× | 4/10 | 10/10 |
| find-common | 29.58 | 85.50 | 29.96 | 1.01× | 2.84× | 6/10 | 10/10 |
| find-pair | 35.84 | 160.63 | 37.62 | 0.99× | 4.19× | 2/10 | 10/10 |
| find-byte | 28.60 | 90.72 | 28.94 | 0.99× | 3.12× | 1/10 | 10/10 |
| find-url | 39.18 | 117.08 | 39.17 | 1.05× | 2.96× | 7/10 | 10/10 |

[ends46](ends46.csv)

