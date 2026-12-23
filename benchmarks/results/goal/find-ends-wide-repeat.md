### find-ends-wide versus v45 and DuckDB

After warmup, median times in ms. Ratios above 1 favor the candidate. Wins compare each measured round separately.

Both engines use the same monotonic clock. Timing includes the clock request overhead.

| Case | v45 | DuckDB | Candidate | vs v45 | vs DuckDB | Wins vs v45 | Wins vs DuckDB |
|---|---:|---:|---:|---:|---:|---:|---:|
| Q21 URL contains | 488.92 | 1382.09 | 420.75 | 1.13× | 3.16× | 6/10 | 10/10 |
| find-utf8 | 61.50 | 601.23 | 72.22 | 0.90× | 8.48× | 3/10 | 10/10 |
| find-title | 63.06 | 292.35 | 58.83 | 1.04× | 4.82× | 6/10 | 10/10 |
| find-encoded | 38.00 | 116.79 | 37.12 | 1.06× | 3.26× | 6/10 | 10/10 |
| find-rare | 37.63 | 132.12 | 36.18 | 1.05× | 3.63× | 9/10 | 10/10 |
| find-common | 29.58 | 85.50 | 31.74 | 0.97× | 2.75× | 4/10 | 10/10 |
| find-pair | 35.84 | 160.63 | 33.48 | 1.07× | 4.70× | 8/10 | 10/10 |
| find-byte | 28.60 | 90.72 | 28.88 | 0.99× | 3.12× | 1/10 | 10/10 |
| find-url | 39.18 | 117.08 | 34.93 | 1.12× | 3.29× | 8/10 | 10/10 |

[ends46](ends46.csv)

