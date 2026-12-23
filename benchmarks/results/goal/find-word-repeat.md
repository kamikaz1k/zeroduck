### find-word versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 488.92 | 1382.09 | 398.91 | 1.10× | 3.24× | 8/10 | 10/10 |
| find-utf8 | 61.50 | 601.23 | 57.08 | 1.09× | 10.17× | 9/10 | 10/10 |
| find-title | 63.06 | 292.35 | 57.81 | 1.07× | 4.93× | 8/10 | 10/10 |
| find-encoded | 38.00 | 116.79 | 34.16 | 1.11× | 3.35× | 9/10 | 10/10 |
| find-rare | 37.63 | 132.12 | 36.02 | 1.09× | 3.53× | 8/10 | 10/10 |
| find-common | 29.58 | 85.50 | 30.95 | 0.96× | 2.71× | 3/10 | 10/10 |
| find-pair | 35.84 | 160.63 | 33.16 | 1.08× | 4.76× | 8/10 | 10/10 |
| find-byte | 28.60 | 90.72 | 28.52 | 1.00× | 3.18× | 7/10 | 10/10 |
| find-url | 39.18 | 117.08 | 36.81 | 1.07× | 3.16× | 8/10 | 10/10 |

[ends46](ends46.csv)

